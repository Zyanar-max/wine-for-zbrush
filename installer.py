#!/usr/bin/env python3
"""Wine for ZBrush - fixes for ZBrush running in a Bottles bottle.

  1. Pen pressure that dies after touching the mouse (winex11.so)
  2. Pen pressure that dies after a modal dialog (wintab32.dll)
  3. Tearing at the top of the canvas while rotating (winex11.so)
  4. Native GNOME/KDE file dialogs for Open/Import/Save/Export (zbfiledlg)
  5. All processor cores + Decimation Master: the right Microsoft vcomp140
  6. Optional: GNOME "not responding" warning after 20 s instead of 5 s
  7. ZBrush file icons (.ztl, .zpr, .zbp, .zmt...) and double-click to open in ZBrush
  8. GNOME message boxes ("Save changes before closing?" ...) instead of Wine's
  9. Menu entry with ZBrush's icon, never a second ZBrush, ZBrush's own icon in the dock (not Bottles')
 10. ~/Applications/ZBrush: a link to ZBrush's program folder (ZBrushes, ZProjects, ZStartup...)
 11. SELinux: checks the setting Wine needs (changes nothing)
 12. fsync instead of Wine's slower default synchronization, if the kernel has it

Usage: sh install.sh [--bottle NAME] [--uninstall] [--yes]
"""
import argparse, base64, configparser, ctypes, errno, glob, hashlib, json, os, re, shutil, struct, subprocess, sys, time, zlib

BASE_RUNNER = 'soda-11.0-10'
FIX_RUNNER = 'soda-11.0-10-zbrush'
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = '.wine-for-zbrush.json'
TAG = 'wine-for-zbrush'
MAXON_MARK = '.maxon-setup.json'            # a bottle made by the Maxon App setup (maxon/), it has its own fixes

# (file in runner, offset, original bytes, patched bytes)
PATCHES = [
    ('lib/wine/x86_64-unix/winex11.so', 0x2faca,
     'ff2588730400', 'c39090909090'),                       # 1: no XCloseDevice in update_device_mapping
    ('lib/wine/x86_64-unix/winex11.so', 0x189db,
     'e83035ffff4881c458040000b801000000',
     '31f6e8ce35ffff4881c4580400006a0158'),                 # 3: XSync instead of XFlush after XShmPutImage
    ('lib/wine/x86_64-windows/wintab32.dll', 0x4d24,
     '31ffeb8d0f1f840000000000', '83a3f40000000031ffeb8690'),  # 2: flush overflowed packet queue
]
ORIGINAL_SHA256 = {
    'lib/wine/x86_64-unix/winex11.so': '8e52ca306af5b2a7de6567dd5258b8c9a1890565d5a4f30f80e9ecdf1351c4ff',
    'lib/wine/x86_64-windows/wintab32.dll': 'df6acb6fd0e852743c72ba80eba354b827d4536ed7cf161a277980de898b0da4',
}
CLSIDS = ('DC1C5A9C-E88A-4DDE-A5A1-60F82A20AEF7',   # FileOpenDialog
          'C0B4E2F3-BA21-4773-8DBA-335EC946EB8B')   # FileSaveDialog
VC_OVERRIDES = ('vcomp140', 'vcomp120', 'vcomp110', 'vcomp100')

ASSUME_YES = False
KEEP_TIMEOUT = False
INCOMPLETE = []             # skipped steps: exit code 2


def say(msg=''):
    print(msg, flush=True)


def ok(msg):
    say('  [ok] ' + msg)


def skip(msg):
    say('  [-]  ' + msg)


def warn(msg):
    say('  [!]  ' + msg)


def die(msg):
    say('\nERROR: ' + msg)
    sys.exit(1)


def ask(question, default=False):
    if ASSUME_YES:
        return True
    hint = '[Y/n]' if default else '[y/N]'
    ans = input(f'{question} {hint} ').strip().lower()
    return default if not ans else ans in ('y', 'yes', 'i', 'igen')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def find_bottles_root():
    for p in ('~/.var/app/com.usebottles.bottles/data/bottles', '~/.local/share/bottles'):
        p = os.path.expanduser(p)
        if os.path.isdir(os.path.join(p, 'bottles')):
            return p
    die('Bottles was not found (neither Flatpak nor native).')


def find_zbrush_bottles(root):
    found = []
    bdir = os.path.join(root, 'bottles')
    for name in sorted(os.listdir(bdir)):
        pf = os.path.join(bdir, name, 'drive_c', 'Program Files')
        if not os.path.isdir(pf) or os.path.exists(os.path.join(bdir, name, MAXON_MARK)):
            continue
        for d in os.listdir(pf):
            if os.path.isfile(os.path.join(pf, d, 'ZBrush.exe')):
                found.append(name)
                break
    return found


def bottle_processes(bdir):
    """Wine processes of this bottle that would rewrite its registry: its wineserver or ZBrush itself.
    Wine in other bottles, Steam/Proton, Lutris, ... doesn't matter, and neither do leftover
    services (explorer.exe, winedevice.exe, ...) without a wineserver."""
    want = ('WINEPREFIX=' + os.path.realpath(bdir)).encode()
    found = []
    for pid in os.listdir('/proc'):
        if not pid.isdigit():
            continue
        try:
            env = open(f'/proc/{pid}/environ', 'rb').read().split(b'\0')
            comm = open(f'/proc/{pid}/comm').read().strip()
        except OSError:
            continue
        if comm != 'wineserver' and comm.lower() != 'zbrush.exe':
            continue
        for e in env:
            if e.startswith(b'WINEPREFIX=') and \
                    (b'WINEPREFIX=' + os.path.realpath(e[11:].decode(errors='replace').rstrip('/')).encode()) == want:
                found.append((int(pid), comm))
                break
    return found


def read_yaml_value(path, key):
    with open(path, encoding='utf-8') as f:
        for line in f:
            if line.startswith(key + ':'):
                return line.split(':', 1)[1].strip().strip("'\"")
    return None


def set_yaml_value(path, key, value):
    with open(path, encoding='utf-8') as f:
        text = f.read()
    text, n = re.subn(r'^%s:.*$' % re.escape(key), '%s: %s' % (key, value), text, count=1, flags=re.M)
    if not n:
        die(f'"{key}" not found in {path}')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


# ---- runner ---------------------------------------------------------------

def build_runner(root):
    src = os.path.join(root, 'runners', BASE_RUNNER)
    dst = os.path.join(root, 'runners', FIX_RUNNER)
    if not os.path.isdir(src):
        die(f'Runner {BASE_RUNNER} is not installed. In Bottles: Preferences -> Runners -> install {BASE_RUNNER}.')
    for rel, digest in ORIGINAL_SHA256.items():
        if sha256(os.path.join(src, rel)) != digest:
            die(f'{BASE_RUNNER}/{rel} is not the version these patches were made for. Nothing was changed.')
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    # hard links: the copy costs no disk space; patched files become real copies below
    shutil.copytree(src, dst, symlinks=True, copy_function=os.link)
    for rel in ORIGINAL_SHA256:
        p = os.path.join(dst, rel)
        data = open(p, 'rb').read()
        os.unlink(p)
        with open(p, 'wb') as f:
            f.write(data)
        shutil.copymode(os.path.join(src, rel), p)
    for rel, off, old, new in PATCHES:
        p = os.path.join(dst, rel)
        with open(p, 'r+b') as f:
            f.seek(off)
            if f.read(len(old) // 2) != bytes.fromhex(old):
                die(f'unexpected bytes in {rel} at {off:#x}')
            f.seek(off)
            f.write(bytes.fromhex(new))
    ok(f'runner {FIX_RUNNER} created (patched copy of {BASE_RUNNER})')
    return dst


# ---- registry -------------------------------------------------------------

def set_inproc_server(system_reg, dll):
    with open(system_reg, encoding='utf-8', errors='surrogateescape') as f:
        text = f.read()
    for clsid in CLSIDS:
        pat = re.compile(r'(\[Software\\\\Classes\\\\CLSID\\\\\{%s\}\\\\InprocServer32\][^\[]*?@=")[^"]*(")' % clsid,
                         re.I)
        text, n = pat.subn(lambda m: m.group(1) + 'C:\\\\windows\\\\system32\\\\' + dll + m.group(2), text)
        if not n:
            die(f'file dialog class {clsid} not found in system.reg')
    with open(system_reg, 'w', encoding='utf-8', errors='surrogateescape') as f:
        f.write(text)


def ensure_dll_overrides(user_reg):
    with open(user_reg, encoding='utf-8', errors='surrogateescape') as f:
        text = f.read()
    m = re.search(r'^\[Software\\\\Wine\\\\DllOverrides\][^\n]*\n(?:#[^\n]*\n)?', text, re.M)
    if not m:
        text += '\n[Software\\\\Wine\\\\DllOverrides]\n'
        m = re.search(r'^\[Software\\\\Wine\\\\DllOverrides\][^\n]*\n', text, re.M)
    end = text.find('\n\n', m.end())
    end = len(text) if end < 0 else end
    section = text[m.end():end]
    changed = []
    for dll in VC_OVERRIDES:
        line = '"%s"="native,builtin"' % dll
        if re.search(r'^"%s"=' % dll, section, re.M | re.I):
            if not re.search(r'^"%s"="native,builtin"' % dll, section, re.M | re.I):
                section = re.sub(r'^"%s"=.*$' % dll, line, section, flags=re.M | re.I)
                changed.append(dll)
        else:
            section += line + '\n' if section.endswith('\n') or not section else '\n' + line
            changed.append(dll)
    if changed:
        text = text[:m.end()] + section + text[end:]
        with open(user_reg, 'w', encoding='utf-8', errors='surrogateescape') as f:
            f.write(text)
    return changed


def is_wine_builtin(path):
    with open(path, 'rb') as f:
        return b'Wine builtin DLL' in f.read(0x100)


# ---- 5: all processor cores ----------------------------------------------------------------

# vcomp140.dll shares ZBrush's work between the processor cores. Measured under Wine: 14.13 uses all of
# them, 14.40 and 14.51 only ONE, and those are what a new Visual C++ installs. ZBrush brings a 14.13
# along for its PolyGroupIt plugin; next to ZBrush.exe it wins over the one in system32.
VCOMP, VCOMP_LAST_GOOD = 'vcomp140.dll', (14, 13)


def dll_version(path):
    """(major, minor, build, revision) of a 64-bit DLL that isn't Wine's own, or None."""
    try:
        with open(path, 'rb') as f:
            d = f.read()
        machine = struct.unpack_from('<H', d, struct.unpack_from('<I', d, 60)[0] + 4)[0]
        i = d.find(b'\xbd\x04\xef\xfe')
        if machine != 0x8664 or i < 0 or b'Wine builtin DLL' in d[:0x100]:
            return None
        hi, lo = struct.unpack_from('<II', d, i + 8)
    except (OSError, struct.error):
        return None
    return hi >> 16, hi & 0xffff, lo >> 16, lo & 0xffff


def good_vcomp(path):
    v = dll_version(path)
    return bool(v) and (14, 0) <= v[:2] <= VCOMP_LAST_GOOD


def find_good_vcomp(zdir):
    """The good copy that ZBrush itself brings along."""
    for d, _dirs, files in sorted(os.walk(zdir)):
        for f in files:
            if f.lower() == VCOMP and d != zdir and good_vcomp(os.path.join(d, f)):
                return os.path.join(d, f)
    return None


def fix_vcomp(zdir, sys32, state):
    """Returns (all cores are used, version text, True if something was changed)."""
    own = os.path.join(zdir, VCOMP)
    now = own if os.path.exists(own) else os.path.join(sys32, VCOMP)
    text = '.'.join(map(str, (dll_version(now) or ('?',))[:2]))
    if good_vcomp(now):
        return True, text, False
    src = find_good_vcomp(zdir)
    if not src:
        return False, text, False
    if os.path.exists(own) and not os.path.exists(own + '.orig'):
        shutil.copy2(own, own + '.orig')
    shutil.copy2(src, own + '.new')
    os.replace(own + '.new', own)
    state['vcomp'] = zdir
    return True, text, True


def uninstall_vcomp(state):
    zdir = state.pop('vcomp', None)
    own = os.path.join(zdir, VCOMP) if zdir else ''
    if not zdir or not os.path.exists(own):
        return
    if os.path.exists(own + '.orig'):
        os.replace(own + '.orig', own)
    else:
        os.unlink(own)
    ok('the bottle\'s own vcomp140.dll is used again')


# ---- desktop integration (icons, double-click) ----------------------------

# (mime type, description, extensions, icon in ZData, opens on double-click) - the same files ZBrush
# registers on Windows.
MIME_TYPES = (('application/x-zbrush-tool', 'ZBrush Tool', ('ztl',), 'ztl_extension_icons.ico', True),
              ('application/x-zbrush-project', 'ZBrush Project', ('zpr',), 'zpr_extension_icons.ico', True),
              ('application/x-zbrush-file', 'ZBrush File',
               ('zbp', 'zmt', 'zsc', 'zam', 'zbr', 'zcv', 'zfp', 'zgr', 'zld', 'zli', 'zmo', 'zmv', 'znm', 'zsl', 'zst'),
               'z_generic_extension_icons.ico', True))
OPENABLE = [m[0] for m in MIME_TYPES if m[4]]
DATA = os.path.expanduser(os.environ.get('XDG_DATA_HOME', '~/.local/share'))


def ico_to_pngs(path):
    """Returns {size: png bytes} for the 32-bit BMP or PNG images in an .ico file."""
    d = open(path, 'rb').read()
    out = {}
    for i in range(struct.unpack_from('<H', d, 4)[0]):
        w, h, _, _, _, bpp, size, off = struct.unpack_from('<BBBBHHII', d, 6 + i * 16)
        w, h = w or 256, h or 256
        if d[off:off + 4] == b'\x89PNG':
            out[w] = d[off:off + size]
            continue
        if bpp != 32:
            continue
        px = d[off + struct.unpack_from('<I', d, off)[0]:]
        rows = []
        for y in range(h):
            src = px[(h - 1 - y) * w * 4:(h - y) * w * 4]
            row = bytearray(src)
            row[0::4], row[2::4] = src[2::4], src[0::4]
            rows.append(b'\0' + bytes(row))
        chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
        out[w] = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
                  chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b''))
    return out


def read_icons(path):
    """ico_to_pngs, or nothing if the icon is missing or broken (icons must never stop the setup)."""
    try:
        return ico_to_pngs(path)
    except (OSError, ValueError, IndexError, KeyError, struct.error, zlib.error):
        return {}


def icon_theme_dirs():
    """mimetypes folders of the active icon theme if it lives in the user's home.
    Themes with a generic file icon (e.g. Papirus) win over hicolor otherwise."""
    try:
        theme = subprocess.run(['gsettings', 'get', 'org.gnome.desktop.interface', 'icon-theme'],
                               capture_output=True, text=True).stdout.strip().strip("'")
    except OSError:
        return None, []
    root = os.path.join(DATA, 'icons', theme)
    if not theme or theme == 'hicolor' or not os.path.isdir(root):
        return None, system_theme_dirs(theme)
    return root, glob.glob(os.path.join(root, '*', 'mimetypes'))


def system_theme_dirs(theme):
    """The same for themes in /usr/share, such as GNOME's own Adwaita: its blank page wins over hicolor too.
    Icon folders in the user's home are added to the theme of the same name, so nothing in /usr changes."""
    out, todo, seen = [], [theme, 'Adwaita'], set()
    while todo:
        name = todo.pop(0)
        if not name or name == 'hicolor' or name in seen:
            continue
        seen.add(name)
        ini = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            ini.read(os.path.join('/usr/share/icons', name, 'index.theme'), encoding='utf-8')
            main = ini['Icon Theme']
        except (KeyError, OSError, ValueError, configparser.Error):
            continue
        todo += [n.strip() for n in main.get('Inherits', '').split(',')]
        for d in main.get('Directories', '').split(','):
            d = d.strip()
            if d and d in ini and ini[d].get('Context', '').lower() == 'mimetypes' and '..' not in d:
                out.append(os.path.join(DATA, 'icons', name, d))
    return out


def find_program(yml):
    """Name of the ZBrush program entry in bottle.yml."""
    text = open(yml, encoding='utf-8').read()
    for block in re.split(r'\n    [0-9a-f-]{36}:\n', text):
        if re.search(r'executable: .*zbrush\.exe', block, re.I):
            m = re.search(r'^        name: (.+)$', block, re.M)
            if m:
                return m.group(1).strip().strip("'\"")
    return None


def ensure_program(root, bottle, bdir):
    """ZBrush's name in bottle.yml; adds ZBrush there if it's missing.

    Bottles also lists programs it finds through Windows shortcuts, but doesn't save those, so on a
    fresh bottle ZBrush can be visible in Bottles and still be missing from bottle.yml."""
    yml = os.path.join(bdir, 'bottle.yml')
    program = find_program(yml)
    folder = zbrush_dir(bdir)
    if program or not folder:
        return program
    cli = (['flatpak', 'run', '--command=bottles-cli', FLATPAK_ID]
           if '/.var/app/%s/' % FLATPAK_ID in root else ['bottles-cli'])
    try:
        subprocess.run(cli + ['add', '-b', bottle, '-n', 'ZBrush', '-p', os.path.join(folder, 'ZBrush.exe')],
                       capture_output=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired):
        pass
    program = find_program(yml)
    if program:
        ok('ZBrush added to the bottle\'s program list')
    return program


def refresh_open_folders():
    """An open Files window keeps the old blank icons until it hears that a file changed. Sets the ZBrush files'
    permissions to what they already are: that sends the signal, and changes neither the contents nor the date.
    Only the usual folders, without subfolders. Runs a bit later, because programs notice new file types after 5 s."""
    exts = tuple('.' + e for m in MIME_TYPES for e in m[2])
    home = os.path.realpath(os.path.expanduser('~'))
    folders = {home}
    for var in ('DESKTOP', 'DOCUMENTS', 'DOWNLOAD', 'PICTURES'):
        if shutil.which('xdg-user-dir'):
            folders.add(subprocess.run(['xdg-user-dir', var], capture_output=True, text=True).stdout.strip())
    files = []
    for folder in filter(None, folders):
        try:
            if os.stat(folder).st_dev == os.stat(home).st_dev:      # no network drives
                files += [e.path for e in os.scandir(folder) if e.name.lower().endswith(exts)
                          and e.is_file(follow_symlinks=False) and e.stat().st_uid == os.getuid()]
        except OSError:
            pass
    if files:
        subprocess.Popen(['sh', '-c', 'sleep 6; for f; do chmod --reference="$f" -- "$f"; done', 'sh', *files[:2000]],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)


def install_file_types(zdata):
    """The file types and ZBrush's own icons for them. zdata: ZBrush's ZData folder."""
    mime_dir = os.path.join(DATA, 'mime', 'packages')
    os.makedirs(mime_dir, exist_ok=True)
    with open(os.path.join(mime_dir, 'wine-for-zbrush.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">\n')
        for mime, comment, exts, _, _ in MIME_TYPES:
            f.write(f'  <mime-type type="{mime}">\n    <comment>{comment}</comment>\n')
            for ext in exts:
                f.write(f'    <glob pattern="*.{ext}" case-sensitive="false"/>\n')
            f.write('  </mime-type>\n')
        f.write('</mime-info>\n')
    subprocess.run(['update-mime-database', os.path.join(DATA, 'mime')], capture_output=True)

    # icons: hicolor PNGs, plus SVG wrappers in a user-installed icon theme
    theme_root, theme_dirs = icon_theme_dirs()
    for mime, _, _, ico, _ in MIME_TYPES:
        name = mime.replace('/', '-')
        pngs = read_icons(os.path.join(zdata, ico))
        if not pngs:
            continue                            # this ZBrush version has no such icon
        for size, png in pngs.items():
            d = os.path.join(DATA, 'icons', 'hicolor', f'{size}x{size}', 'mimetypes')
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, name + '.png'), 'wb').write(png)
        for d in theme_dirs:
            os.makedirs(d, exist_ok=True)
            m = re.search(r'/(\d+)(?:x\d+)?(@2x)?(?=/|$)', d[len(os.path.join(DATA, 'icons')):])
            dim = int(m.group(1)) if m else 256
            want = dim * (2 if m and m.group(2) else 1)
            src = min((s for s in pngs if s >= want), default=max(pngs))
            b64 = base64.b64encode(pngs[src]).decode()
            open(os.path.join(d, name + '.svg'), 'w').write(
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{dim}" height="{dim}" viewBox="0 0 {src} {src}"><image width="{src}" height="{src}" '
                f'xlink:href="data:image/png;base64,{b64}"/></svg>\n')
    app_icon = read_icons(os.path.join(zdata, 'ZLogo.ico'))
    if app_icon:
        size = max(app_icon)
        d = os.path.join(DATA, 'icons', 'hicolor', f'{size}x{size}', 'apps')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'wine-for-zbrush.png'), 'wb').write(app_icon[size])
    for t in filter(None, (os.path.join(DATA, 'icons', 'hicolor'), theme_root)):
        subprocess.run(['gtk-update-icon-cache', '-f', '-t', t], capture_output=True)


def install_desktop(root, bottle, bdir):
    zdata = glob.glob(os.path.join(bdir, 'drive_c', 'Program Files', '*', 'ZData'))
    zdata = [z for z in zdata if os.path.isfile(os.path.join(os.path.dirname(z), 'ZBrush.exe'))]
    program = find_program(os.path.join(bdir, 'bottle.yml'))
    if not zdata or not program:
        if not zdata:
            warn('ZBrush\'s ZData folder not found, skipped. Is ZBrush installed completely?')
        else:
            warn('ZBrush could not be added to the bottle\'s program list, skipped. Add it by hand: open the')
            warn('bottle in Bottles -> Add Shortcuts... -> choose ZBrush.exe, close Bottles, run this script again.')
        return
    install_file_types(zdata[0])

    # double-click: files/wine-for-zbrush-open.sh with this bottle's values filled in
    flatpak = '/.var/app/com.usebottles.bottles/' in root
    cli = 'flatpak run --command=bottles-cli com.usebottles.bottles' if flatpak else 'bottles-cli'
    launcher = os.path.join(os.path.expanduser('~/.local/bin'), 'wine-for-zbrush-open')
    os.makedirs(os.path.dirname(launcher), exist_ok=True)
    script = open(os.path.join(HERE, 'files', 'wine-for-zbrush-open.sh')).read()
    for key, value in (('CLI', cli), ('BOTTLE', bottle), ('PROGRAM', program), ('PREFIX', bdir)):
        script = script.replace('@%s@' % key, value.replace("'", "'\\''"))
    with open(launcher, 'w') as f:
        f.write(script)
    os.chmod(launcher, 0o755)
    apps = os.path.join(DATA, 'applications')
    os.makedirs(apps, exist_ok=True)
    with open(os.path.join(apps, 'wine-for-zbrush-open.desktop'), 'w') as f:
        f.write('[Desktop Entry]\nType=Application\nName=ZBrush\n'
                f'Comment=Open in ZBrush ({bottle} bottle)\nExec={launcher} %f\n'
                'Icon=wine-for-zbrush\nNoDisplay=true\n'
                'MimeType=' + ''.join(m + ';' for m in OPENABLE) + '\n')
    subprocess.run(['update-desktop-database', apps], capture_output=True)
    subprocess.run(['xdg-mime', 'default', 'wine-for-zbrush-open.desktop'] + OPENABLE,
                   capture_output=True)
    ok('ZBrush file icons installed (.ztl, .zpr, .zbp, .zmt, ...), double-click opens them in ZBrush')
    refresh_open_folders()
    say('       (a folder that is already open can need F5)')
    say('       Files must be on a drive the bottle can see (e.g. E:/F:/G: or Z:).')


def uninstall_desktop():
    paths = [os.path.join(DATA, 'mime', 'packages', 'wine-for-zbrush.xml'),
             os.path.join(DATA, 'applications', 'wine-for-zbrush-open.desktop'),
             os.path.expanduser('~/.local/bin/wine-for-zbrush-open')]
    for mime, *_ in MIME_TYPES:
        name = mime.replace('/', '-')
        paths += glob.glob(os.path.join(DATA, 'icons', '*', '*', 'mimetypes', name + '.*'))
        paths += glob.glob(os.path.join(DATA, 'icons', '*', 'mimetypes', '*', name + '.*'))
    paths += glob.glob(os.path.join(DATA, 'icons', 'hicolor', '*', 'apps', 'wine-for-zbrush.png'))
    for p in paths:
        if os.path.exists(p):
            os.unlink(p)
            d = os.path.dirname(p)              # and the theme folders that are empty now
            while d.startswith(os.path.join(DATA, 'icons') + os.sep) and not os.listdir(d):
                os.rmdir(d)
                d = os.path.dirname(d)
    subprocess.run(['update-mime-database', os.path.join(DATA, 'mime')], capture_output=True)
    subprocess.run(['update-desktop-database', os.path.join(DATA, 'applications')], capture_output=True)
    ok('file icons and double-click handler removed')


# ---- own icon in the dock ------------------------------------------------------------
# GNOME shows a window under a menu entry's icon only if the entry's StartupWMClass is the window's
# class and, for a window from the Bottles Flatpak sandbox, only if the entry's file name starts with
# "com.usebottles.bottles." - otherwise the window counts as Bottles itself, with Bottles' icon.
# The class: Proton-based runners (soda, GE, ...) call every window "steam_proton", or
# "steam_app_<SteamAppId>" when that variable is set; plain Wine uses the exe name in lower case.

FLATPAK_ID = 'com.usebottles.bottles'
DOCK_WINEX11 = ('lib/wine/x86_64-unix/winex11.so', 'lib64/wine/x86_64-unix/winex11.so',
           'files/lib/wine/x86_64-unix/winex11.so', 'files/lib64/wine/x86_64-unix/winex11.so')


def proton_style(root, yml):
    runner = os.path.join(root, 'runners', read_yaml_value(yml, 'Runner') or '-')
    for f in DOCK_WINEX11:
        try:
            with open(os.path.join(runner, f), 'rb') as fh:
                return b'steam_app_%s' in fh.read()
        except OSError:
            pass
    return False


def _env_block(text):
    return re.search(r'^Environment_Variables:[ \t]*\n((?:[ \t]+\S.*\n)*)', text, re.M)


def get_env_var(yml, key):
    m = _env_block(open(yml, encoding='utf-8').read())
    k = m and re.search(r'^[ \t]+%s:[ \t]*(.*)$' % re.escape(key), m.group(1), re.M)
    return k.group(1).strip().strip('\'"') if k else None


def set_env_var(yml, key, value):
    """Sets (or with None removes) one of the bottle's environment variables in bottle.yml."""
    text = open(yml, encoding='utf-8').read()
    text = re.sub(r'^Environment_Variables:[ \t]*\{\}[ \t]*$', 'Environment_Variables:', text, count=1,
                  flags=re.M)
    m = _env_block(text)
    if not m:
        return False
    block = re.sub(r'^[ \t]+%s:.*\n' % re.escape(key), '', m.group(1), flags=re.M)
    if value is not None:
        block += f'    {key}: {value}\n'
    text = text[:m.start()] + 'Environment_Variables:' + ('\n' if block else ' {}\n') + block + text[m.end():]
    open(yml, 'w', encoding='utf-8').write(text)
    return True


def window_class(root, yml, exe, app_id, state):
    """Class of the program's windows; on a Proton-based runner it gets its own (SteamAppId)."""
    if not proton_style(root, yml):
        return os.path.basename(exe).lower()
    cur = get_env_var(yml, 'SteamAppId')
    if cur:
        return 'steam_app_' + cur
    if set_env_var(yml, 'SteamAppId', app_id):
        state['steam_app_id'] = app_id
        return 'steam_app_' + app_id
    return 'steam_proton'


def rename_favorite(old, new):
    """Keeps a pinned dock icon when its menu entry gets a new file name."""
    try:
        r = subprocess.run(['gsettings', 'get', 'org.gnome.shell', 'favorite-apps'],
                           capture_output=True, text=True)
    except FileNotFoundError:
        return
    favs = re.findall(r"'([^']*)'", r.stdout) if r.returncode == 0 else []
    if old not in favs:
        return
    out = []
    for f in favs:
        f = new if f == old else f
        if f not in out:
            out.append(f)
    subprocess.run(['gsettings', 'set', 'org.gnome.shell', 'favorite-apps',
                    '[' + ', '.join("'%s'" % f for f in out) + ']'], capture_output=True)


def apply_dock(root, yml, exe, app_id, entries, state):
    """Gives the program its own icon in the dock instead of Bottles'. Returns the window class."""
    wm_class = window_class(root, yml, exe, app_id, state)
    flatpak = '/.var/app/%s/' % FLATPAK_ID in root
    renamed = state.setdefault('renamed', {})
    for p in entries:
        text = open(p, encoding='utf-8').read()
        if re.search(r'^StartupWMClass=', text, re.M):
            text = re.sub(r'^StartupWMClass=.*$', lambda _: 'StartupWMClass=' + wm_class, text, count=1,
                          flags=re.M)
        else:
            text = re.sub(r'^(Exec=.*)$', lambda m: m.group(1) + '\nStartupWMClass=' + wm_class, text,
                          count=1, flags=re.M)
        d, f = os.path.split(p)
        new = os.path.join(d, FLATPAK_ID + '.' + f) if flatpak and not f.startswith(FLATPAK_ID + '.') else p
        open(new, 'w', encoding='utf-8').write(text)
        if new != p:
            os.unlink(p)
            renamed[p] = new
            rename_favorite(f, os.path.basename(new))
    subprocess.run(['update-desktop-database', os.path.join(DATA, 'applications')], capture_output=True)
    return wm_class


def undo_dock_names(state):
    """Gives renamed menu entries their old file names back (before a re-install and on uninstall)."""
    for old, new in state.pop('renamed', {}).items():
        if os.path.exists(new):
            os.replace(new, old)
            rename_favorite(os.path.basename(new), os.path.basename(old))


def remove_dock(yml, state):
    undo_dock_names(state)
    app_id = state.pop('steam_app_id', None)
    if app_id and get_env_var(yml, 'SteamAppId') == app_id:
        set_env_var(yml, 'SteamAppId', None)


# ---- 9: menu entry ---------------------------------------------------------------------

def menu_entries(bottle, program):
    """Existing .desktop files (yours or Bottles') that start ZBrush from this bottle."""
    apps = os.path.join(DATA, 'applications')
    launcher = os.path.expanduser('~/.local/bin/wine-for-zbrush-open')
    found = []
    for f in sorted(os.listdir(apps)) if os.path.isdir(apps) else ():
        p = os.path.join(apps, f)
        if not f.endswith('.desktop') or f.startswith(TAG) or not os.path.isfile(p):
            continue
        m = re.search(r'^Exec=(.*)$', open(p, encoding='utf-8', errors='replace').read(), re.M)
        if not m:
            continue
        ex = m.group(1).strip()
        if (re.search(r'(-b|--bottle)\s+["\']?%s["\']?(\s|$)' % re.escape(bottle), ex) and
                re.search(r'(-p|--program)\s+["\']?%s["\']?(\s|$)' % re.escape(program), ex)) or ex == launcher:
            found.append(p)
    return found


def install_menu(bottle, bdir, state):
    """Routes your menu entries for ZBrush through the launcher, or creates one. Returns the entries."""
    program = find_program(os.path.join(bdir, 'bottle.yml'))
    launcher = os.path.expanduser('~/.local/bin/wine-for-zbrush-open')
    if not program or not os.path.exists(launcher):
        warn('skipped (needs the launcher from step 7)')
        return []
    apps = os.path.join(DATA, 'applications')
    own = os.path.join(apps, TAG + '.desktop')
    existing = menu_entries(bottle, program)
    for p in existing:
        if not os.path.exists(p + '.bak-' + TAG):
            shutil.copy2(p, p + '.bak-' + TAG)
        state.setdefault('menu', [])
        if p not in state['menu']:
            state['menu'].append(p)
        text = open(p, encoding='utf-8').read()
        text = re.sub(r'^Exec=.*$', lambda _: 'Exec=' + launcher, text, count=1, flags=re.M)
        open(p, 'w', encoding='utf-8').write(text)
        ok('menu entry %s now starts ZBrush through the launcher' % os.path.basename(p))
    if existing:
        if os.path.exists(own):
            os.unlink(own)
        return existing
    icon = 'wine-for-zbrush' if glob.glob(os.path.join(DATA, 'icons', 'hicolor', '*', 'apps',
                                                        'wine-for-zbrush.png')) else 'applications-graphics'
    with open(own, 'w') as f:
        f.write('[Desktop Entry]\nType=Application\nName=ZBrush\n'
                f'Comment=ZBrush ({bottle} bottle)\nExec={launcher}\n'
                f'Icon={icon}\nCategories=Graphics;3DGraphics;\nStartupNotify=true\n')
    ok('menu entry "ZBrush" created (with ZBrush\'s own icon)')
    return [own]


def uninstall_menu(state):
    for p in state.get('menu', []):
        if os.path.exists(p + '.bak-' + TAG):
            shutil.move(p + '.bak-' + TAG, p)
            ok('menu entry %s restored' % os.path.basename(p))
    own = os.path.join(DATA, 'applications', TAG + '.desktop')
    if os.path.exists(own):
        os.unlink(own)


# ---- 10: link to the program folder ------------------------------------------------------

APP_LINK = os.path.expanduser('~/Applications/ZBrush')


def install_app_link(bdir, state):
    folder = zbrush_dir(bdir)
    if not folder:
        return warn('ZBrush.exe not found, skipped')
    if os.path.islink(APP_LINK) and os.readlink(APP_LINK) == state.get('app_link'):
        os.unlink(APP_LINK)                     # ours: make it again, the folder may have changed
    elif os.path.islink(APP_LINK) and os.path.realpath(APP_LINK) == os.path.realpath(folder):
        return ok('~/Applications/ZBrush already opens ZBrush\'s folder')
    elif os.path.lexists(APP_LINK):
        return warn('~/Applications/ZBrush already exists and is something else, left alone')
    os.makedirs(os.path.dirname(APP_LINK), exist_ok=True)
    os.symlink(folder, APP_LINK)
    state['app_link'] = folder
    ok('~/Applications/ZBrush opens ZBrush\'s folder (ZBrushes, ZProjects, ZStartup ...)')


def uninstall_app_link(state):
    if state.get('app_link') and os.path.islink(APP_LINK) and os.readlink(APP_LINK) == state['app_link']:
        os.unlink(APP_LINK)                     # only the link, never the folder behind it
        ok('~/Applications/ZBrush link removed')


# ---- 11: SELinux ---------------------------------------------------------------------------

def selinux_check():
    if not shutil.which('getenforce') or not shutil.which('getsebool'):
        return ok('no SELinux, nothing to check')
    if subprocess.run(['getenforce'], capture_output=True, text=True).stdout.strip() != 'Enforcing':
        return ok('SELinux is not enforcing, nothing to check')
    out = subprocess.run(['getsebool', 'selinuxuser_execmod'], capture_output=True, text=True).stdout.strip()
    if not out or out.endswith('on'):
        return ok('SELinux allows what Wine needs' if out else 'this SELinux policy has no such setting')
    warn('SELinux can block Wine ("failed to set protection" when a program starts). Run this once in a terminal:')
    warn('    sudo setsebool -P selinuxuser_execmod 1')


# ---- 12: fsync -----------------------------------------------------------------------------

def fsync_supported():
    """Asks the kernel for futex_waitv (Linux 5.16, also in Rocky/RHEL 9): with no arguments it answers EINVAL."""
    if os.uname().machine != 'x86_64':
        return False
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return libc.syscall(449, None, 0, 0, None, 0) == -1 and ctypes.get_errno() == errno.EINVAL
    except (OSError, AttributeError):
        return False


def sync_line(text):
    return re.search(r'^( +sync: *)([\w-]+) *$', text, re.M)


def install_fsync(yml, state):
    text = open(yml, encoding='utf-8').read()
    m = sync_line(text)
    now = m.group(2) if m else None
    if now != 'wine':
        return (ok if now == 'fsync' else skip)(f'the bottle uses {now}, left as it is') if now else warn('no sync setting in the bottle, skipped')
    if 'sync' in state:
        return skip('you set it back to "wine" in Bottles, left as it is')
    if not fsync_supported():
        return skip('this kernel has no fsync, left as it is')
    open(yml, 'w', encoding='utf-8').write(text[:m.start()] + m.group(1) + 'fsync' + text[m.end():])
    state['sync'] = now
    ok('fsync turned on (change it in Bottles: the bottle -> Settings -> Synchronization)')


def uninstall_fsync(yml, state):
    text = open(yml, encoding='utf-8').read()
    m = sync_line(text)
    if m and m.group(2) == 'fsync' and state.get('sync'):
        open(yml, 'w', encoding='utf-8').write(text[:m.start()] + m.group(1) + state['sync'] + text[m.end():])
        ok('synchronization set back to ' + state['sync'])


# ---- install / uninstall --------------------------------------------------

# ---- 8: GNOME message boxes ----------------------------------------------------------

MSGBOX_FILES = ('comdlg32.dll', 'tbmsgbox.py')       # next to ZBrush.exe
KNOWN_DLLS = 'System\\\\ControlSet001\\\\Control\\\\Session Manager\\\\KnownDLLs'
OVERRIDE_KEY = 'Software\\\\Wine\\\\AppDefaults\\\\ZBrush.exe\\\\DllOverrides'


def reg_section(text, key):
    m = re.search(r'^\[' + re.escape(key) + r'\][^\n]*\n', text, re.M | re.I)
    if not m:
        return None
    end = text.find('\n\n', m.end())
    return m.end(), (len(text) if end < 0 else end + 1)


def reg_get(text, key, name):
    s = reg_section(text, key)
    if not s:
        return None
    m = re.search('^' + re.escape('"%s"' % name) + '=(.*)$', text[s[0]:s[1]], re.M | re.I)
    return m.group(1) if m else None


def reg_set(text, key, name, value):
    """value: raw text like '"native,builtin"'; None deletes the value."""
    lhs = '"%s"' % name
    s = reg_section(text, key)
    if not s:
        return text if value is None else text.rstrip('\n') + f'\n\n[{key}] {int(time.time())}\n{lhs}={value}\n'
    a, b = s
    body = text[a:b]
    pat = re.compile('^' + re.escape(lhs) + '=.*\n', re.M | re.I)
    if value is None:
        body = pat.sub('', body, 1)
    elif pat.search(body):
        body = pat.sub(lambda _: f'{lhs}={value}\n', body, 1)
    else:
        body += f'{lhs}={value}\n'
    return text[:a] + body + text[b:]


def zbrush_dir(bdir):
    pf = os.path.join(bdir, 'drive_c', 'Program Files')
    for d in sorted(os.listdir(pf)) if os.path.isdir(pf) else ():
        if os.path.isfile(os.path.join(pf, d, 'ZBrush.exe')):
            return os.path.join(pf, d)
    return None


def edit_reg(path, changes, state):
    """changes: [(key, name, raw value or None)]; remembers the old values in state."""
    text = open(path, encoding='utf-8', errors='surrogateescape').read()
    for key, name, value in changes:
        cur = reg_get(text, key, name)
        if cur != value:
            state.setdefault('%s|%s|%s' % (os.path.basename(path), key, name), cur)
            text = reg_set(text, key, name, value)
    open(path, 'w', encoding='utf-8', errors='surrogateescape').write(text)


def install_msgbox(bdir, state):
    zdir = zbrush_dir(bdir)
    if not zdir:
        warn('ZBrush.exe not found, skipped.')
        return
    for f in MSGBOX_FILES:
        dst = os.path.join(zdir, f)
        tmp = dst + '.new'
        shutil.copy2(os.path.join(HERE, 'files', f), tmp)
        os.replace(tmp, dst)
    old = state.setdefault('msgbox', {'dir': zdir, 'old': {}})
    old['dir'] = zdir
    user_reg = os.path.join(bdir, 'user.reg')
    if not os.path.exists(user_reg + '.bak-wine-for-zbrush'):
        shutil.copy2(user_reg, user_reg + '.bak-wine-for-zbrush')
    # comdlg32 is a "known DLL", always loaded from system32; ZBrush's own copy needs it off that list
    edit_reg(os.path.join(bdir, 'system.reg'), [(KNOWN_DLLS, 'comdlg32', None)], old['old'])
    edit_reg(user_reg, [(OVERRIDE_KEY, 'comdlg32', '"native,builtin"')], old['old'])
    ok('ZBrush\'s message boxes are GNOME dialogs now, centered on ZBrush')


def uninstall_msgbox(bdir, state):
    st = state.get('msgbox')
    if not st:
        return
    for f in MSGBOX_FILES:
        p = os.path.join(st.get('dir', ''), f)
        if os.path.exists(p):
            os.unlink(p)
    texts = {}
    for k, v in st.get('old', {}).items():
        fname, key, name = k.split('|', 2)
        path = os.path.join(bdir, fname)
        texts.setdefault(path, open(path, encoding='utf-8', errors='surrogateescape').read())
        texts[path] = reg_set(texts[path], key, name, v)
    for path, t in texts.items():
        open(path, 'w', encoding='utf-8', errors='surrogateescape').write(t)
    ok('Wine message boxes restored')


def install(root, bottle):
    bdir = os.path.join(root, 'bottles', bottle)
    yml = os.path.join(bdir, 'bottle.yml')
    sys32 = os.path.join(bdir, 'drive_c', 'windows', 'system32')
    state_path = os.path.join(bdir, STATE)
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    undo_dock_names(state)              # step 9 renames the menu entries again
    ensure_program(root, bottle, bdir)  # first: Bottles rewrites bottle.yml here

    def save():                         # after every step, so an interrupted setup can be undone
        with open(state_path, 'w') as f:
            json.dump(state, f, indent=1)

    say('\n1-3. Pen pressure + tearing (patched Wine runner)')
    runner = build_runner(root)
    old_runner = read_yaml_value(yml, 'Runner')
    if old_runner != FIX_RUNNER:
        state.setdefault('runner', old_runner)
    save()
    shutil.copy2(yml, yml + '.bak-wine-for-zbrush')
    set_yaml_value(yml, 'Runner', FIX_RUNNER)
    ok(f'bottle "{bottle}" now uses {FIX_RUNNER} (was {old_runner})')
    wt = os.path.join(sys32, 'wintab32.dll')
    if os.path.exists(wt) and not os.path.exists(wt + '.orig'):
        shutil.copy2(wt, wt + '.orig')
    shutil.copy2(os.path.join(runner, 'lib/wine/x86_64-windows/wintab32.dll'), wt)
    ok('patched wintab32.dll copied into the bottle')

    say('\n4. Native file dialogs')
    for f in ('zbfiledlg.dll', 'zbfiledlg.py'):
        shutil.copy2(os.path.join(HERE, 'files', f), os.path.join(sys32, f))
    system_reg = os.path.join(bdir, 'system.reg')
    if not os.path.exists(system_reg + '.bak-wine-for-zbrush'):
        shutil.copy2(system_reg, system_reg + '.bak-wine-for-zbrush')
    set_inproc_server(system_reg, 'zbfiledlg.dll')
    ok('Open/Import/Save/Export now use the desktop file chooser')

    say('\n5. All processor cores + Decimation Master (Microsoft vcomp140)')
    vcomp = os.path.join(sys32, 'vcomp140.dll')
    if os.path.exists(vcomp) and not is_wine_builtin(vcomp):
        ok('Microsoft vcomp140.dll is present')
    else:
        warn('Microsoft vcomp140.dll is missing. In Bottles open the bottle -> Dependencies ->')
        warn('install "vcredist2019" (Visual C++ 2015-2022), then run this script again.')
    zdir = zbrush_dir(bdir)
    if zdir:
        good, version, new = fix_vcomp(zdir, sys32, state)
        save()
        if new:
            ok(f'vcomp140 {version} uses only one processor core under Wine: ZBrush now uses its own good copy')
        elif good:
            ok(f'vcomp140 {version} uses all processor cores')
        else:
            warn(f'vcomp140 {version} may use only one processor core, and ZBrush has no better copy: rotating big models can be slow')
    user_reg = os.path.join(bdir, 'user.reg')
    changed = ensure_dll_overrides(user_reg)
    ok('DLL overrides set to native,builtin: ' + (', '.join(changed) if changed else 'already correct'))

    say('\n6. Optional: "not responding" warning')
    if shutil.which('gsettings') and subprocess.run(
            ['gsettings', 'get', 'org.gnome.mutter', 'check-alive-timeout'],
            capture_output=True).returncode == 0:
        say('  GNOME warns after 5 s that ZBrush is "not responding" while it loads big files.')
        say('  This changes it to 20 s for ALL programs (undo: gsettings reset org.gnome.mutter check-alive-timeout).')
        if not KEEP_TIMEOUT and ask('  Set it to 20 seconds?'):
            subprocess.run(['gsettings', 'set', 'org.gnome.mutter', 'check-alive-timeout', '20000'])
            ok('set to 20 s')
        else:
            skip('left unchanged')
    else:
        skip('not GNOME, skipped')

    say('\n7. File icons and double-click')
    install_desktop(root, bottle, bdir)

    say('\n8. GNOME message boxes')
    install_msgbox(bdir, state)
    save()

    say('\n9. Menu entry, only one ZBrush at a time, own icon in the dock')
    entries = install_menu(bottle, bdir, state)
    save()
    if entries:
        wm_class = apply_dock(root, yml, 'ZBrush.exe', 'zbrush', entries, state)
        ok('a second ZBrush can\'t be started by accident (you get a notification instead)')
        ok(f'a running ZBrush shows its own icon, not Bottles\' (window class {wm_class})')

    say('\n10. ZBrush\'s folder in ~/Applications')
    install_app_link(bdir, state)
    save()

    say('\n11. SELinux')
    selinux_check()

    say('\n12. Faster synchronization (fsync)')
    install_fsync(yml, state)
    save()

    if entries:
        say('\nDone. Start ZBrush from the menu or the dock.')
    else:
        say('\nNOT COMPLETE: there is no menu entry, because steps 7 and 9 were skipped. See the [!] lines above.')
        INCOMPLETE.append(9)
    say('Do not change the bottle\'s runner in Bottles, or fixes 1-3 are lost (run this script again).')


def uninstall(root, bottle):
    bdir = os.path.join(root, 'bottles', bottle)
    yml = os.path.join(bdir, 'bottle.yml')
    sys32 = os.path.join(bdir, 'drive_c', 'windows', 'system32')
    state_path = os.path.join(bdir, STATE)
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}

    if read_yaml_value(yml, 'Runner') == FIX_RUNNER:
        back = state.get('runner') or BASE_RUNNER
        if back == FIX_RUNNER or not os.path.isdir(os.path.join(root, 'runners', back)):
            back = BASE_RUNNER            # the old runner is gone (or was ours): use the plain one
        set_yaml_value(yml, 'Runner', back)
        ok('runner restored to ' + back)
    wt = os.path.join(sys32, 'wintab32.dll')
    if os.path.exists(wt + '.orig'):
        shutil.move(wt + '.orig', wt)
        ok('original wintab32.dll restored')
    set_inproc_server(os.path.join(bdir, 'system.reg'), 'comdlg32.dll')
    for f in ('zbfiledlg.dll', 'zbfiledlg.py'):
        p = os.path.join(sys32, f)
        if os.path.exists(p):
            os.unlink(p)
    ok('Wine file dialogs restored')
    uninstall_msgbox(bdir, state)
    uninstall_vcomp(state)
    remove_dock(yml, state)
    uninstall_fsync(yml, state)
    uninstall_menu(state)
    uninstall_app_link(state)
    uninstall_desktop()
    if os.path.exists(state_path):
        os.unlink(state_path)
    say(f'\nDone. The runner folder {FIX_RUNNER} can be deleted in Bottles if no other bottle uses it.')
    say('DLL overrides (vcomp140) and the GNOME timeout were left as they are.')


def main():
    global ASSUME_YES, KEEP_TIMEOUT
    ap = argparse.ArgumentParser(description='Wine for ZBrush fixes for Bottles')
    ap.add_argument('--bottle', help='bottle name (default: the one with ZBrush.exe)')
    ap.add_argument('--uninstall', action='store_true')
    ap.add_argument('--yes', action='store_true', help='answer yes to questions')
    ap.add_argument('--keep-timeout', action='store_true', help='leave GNOME\'s "not responding" time alone')
    a = ap.parse_args()
    ASSUME_YES = a.yes
    KEEP_TIMEOUT = a.keep_timeout

    say('Wine for ZBrush')
    root = find_bottles_root()
    bottle = a.bottle
    if not bottle:
        found = find_zbrush_bottles(root)
        if not found:
            die('no bottle with ZBrush.exe found. Install ZBrush in a Bottles bottle first, or use --bottle NAME.')
        if len(found) > 1:
            die('several ZBrush bottles found: %s. Choose one with --bottle NAME.' % ', '.join(found))
        bottle = found[0]
    if not os.path.isfile(os.path.join(root, 'bottles', bottle, 'bottle.yml')):
        die(f'bottle "{bottle}" not found in {root}/bottles')
    if os.path.exists(os.path.join(root, 'bottles', bottle, MAXON_MARK)):
        die(f'bottle "{bottle}" belongs to the Maxon App setup. Use "Repair" there (app menu: Maxon App: repair or remove).')
    say(f'Bottle: {bottle}  ({root})')

    running = bottle_processes(os.path.join(root, 'bottles', bottle))
    if running:
        die('ZBrush or Wine is still running in this bottle (%s). Close ZBrush and run this again. '
            'If nothing is open, a Bottles sandbox was left behind: close the Bottles window, or run '
            'flatpak kill com.usebottles.bottles' % ', '.join('%s pid %d' % (c, p) for p, c in running))

    if a.uninstall:
        uninstall(root, bottle)
    else:
        install(root, bottle)
        if INCOMPLETE:
            sys.exit(2)


if __name__ == '__main__':
    main()
