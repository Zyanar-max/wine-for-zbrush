"""Menu entries, icons, file types and links. Only files made by this program are ever replaced or deleted (they carry
the line X-Maxon-Bottle). The entries start the copy of this program in ~/.local/share/wine-for-zbrush, so the
downloaded folder can be deleted after the installation."""
import glob, os, re, shutil, subprocess
import maxon as M
I = M.wfz
APPS, HI, LINKS = I.DATA + '/applications', I.DATA + '/icons/hicolor', os.path.expanduser('~/Applications')
PREFIX = 'com.usebottles.bottles.'                      # GNOME matches a window from the Flatpak only to such names
OPEN = APPS + '/wine-for-zbrush-open.desktop'           # double-click; the same name as the package's other way uses
OPEN_OTHER = os.path.expanduser('~/.local/bin/wine-for-zbrush-open')      # that one belongs to a ZBrush outside this bottle


def mine(path):
    with open(path, encoding='utf-8', errors='replace') as f: return f'X-Maxon-Bottle={M.BOTTLE}\n' in f.read()


def refresh(): subprocess.run(['update-desktop-database', APPS], stderr=subprocess.DEVNULL)


def command(args, script='maxon.py'):
    return f'env "BOTTLE={M.BOTTLE}" "RUNNER={M.RUNNER}" /usr/bin/python3 "{M.PROGRAM}/maxon/{script}" {args}'.rstrip()


def write(path, *lines):
    if os.path.exists(path) and not mine(path):
        t = open(path, encoding='utf-8', errors='replace').read()
        if 'X-Maxon-Bottle=' not in t and '/setup_maxon.py' not in t and '/maxon.py' not in t: raise FileExistsError(path)
        shutil.move(path, path + '.bak')                # an entry of an earlier version of this program
    os.makedirs(APPS, exist_ok=True)
    with open(path + '.new', 'w', encoding='utf-8') as f:
        f.write('\n'.join(('[Desktop Entry]', 'Type=Application') + lines + (f'X-Maxon-Bottle={M.BOTTLE}', '')))
    os.replace(path + '.new', path)


def entry(ident, args, icon, wmclass, *more, script='maxon.py'):
    write(f'{APPS}/{PREFIX}{ident}.desktop', *more, 'Exec=' + command(args, script), 'Icon=' + icon, 'StartupWMClass=' + wmclass, 'StartupNotify=true')


def put_icon(name, icons):
    for size, png in icons.items():
        d = f'{HI}/{size}x{size}/apps'; os.makedirs(d, exist_ok=True)
        with open(f'{d}/{name}.png', 'wb') as f: f.write(png)
    try: os.utime(HI)                                   # the desktop reads the folder again
    except OSError: pass


def maxon_icon():
    """The Maxon App's icon out of the installed Maxon.exe (it is Maxon's, so it isn't in this package)."""
    ico = M.PFX + '/maxon-app.ico'
    subprocess.run(['flatpak', 'run', '--command=python3', I.FLATPAK_ID, '-c', 'import sys; from icoextract import IconExtractor; '
                    'IconExtractor(sys.argv[1]).export_icon(sys.argv[2])', M.PF + '/Maxon/App Manager/Maxon.exe', ico],
                   stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    try: icons = I.ico_to_pngs(ico); os.unlink(ico)
    except Exception: icons = {}
    if icons: put_icon('maxon-app-wine', icons)
    return bool(icons)


def add_app():
    with open(I.HERE + '/files/icons/clay.png', 'rb') as f: clay = f.read()
    put_icon('wine-for-zbrush-setup', {int.from_bytes(clay[16:20], 'big'): clay})
    icon = 'maxon-app-wine' if maxon_icon() else 'wine-for-zbrush-setup'
    entry('maxon-app', 'app', icon, 'steam_app_maxon.exe', 'Name=Maxon App', 'Comment=Install ZBrush, with the Wine fixes', 'Categories=Graphics;3DGraphics;')
    entry('MaxonSetup', '', 'wine-for-zbrush-setup', PREFIX + 'MaxonSetup', 'Name=Maxon App: repair or remove', 'Name[hu]=Maxon App: javítás, eltávolítás',
          'Comment=Repairs or removes the Wine fixes', 'Comment[hu]=A Wine-javítások javítása vagy eltávolítása', 'Categories=Graphics;', script='setup_maxon.py')
    other = f'{APPS}/{PREFIX}WineForZBrush.desktop'     # only the dock icon of the progress window
    if not os.path.exists(other) or mine(other) or '/maxon.py' in open(other, encoding='utf-8').read():
        entry('WineForZBrush', 'app', 'wine-for-zbrush-setup', PREFIX + 'WineForZBrush', 'Name=Wine for ZBrush', 'NoDisplay=true')
    refresh(); return icon == 'maxon-app-wine'


def names(folder):
    base = os.path.basename(folder); name = re.sub(r'^Maxon ', '', base)
    return base, name, 'maxon-' + re.sub(r'[^a-z0-9]+', '-', name.lower())


def add_zbrush(folder):
    """Menu entry, icon and ~/Applications link of one ZBrush version; returns its name."""
    base, name, ident = names(folder)
    icons = I.read_icons(folder + '/ZData/ZLogo.ico')
    if icons: put_icon(ident, icons)
    entry(ident, f'menu "{base}"', ident if icons else 'wine-for-zbrush-setup', 'steam_app_zbrush.exe', f'Name={name}', f'Comment={name} (Maxon App)', 'Categories=Graphics;3DGraphics;')
    refresh(); link = f'{LINKS}/{name}'; os.makedirs(LINKS, exist_ok=True)
    if not os.path.lexists(link): os.symlink(folder, link)
    return name


def add_types(folder):
    """Icons of the ZBrush files, and double-click. False if another ZBrush on this computer already has them."""
    if os.path.exists(OPEN_OTHER) or (os.path.exists(OPEN) and not mine(OPEN)): return False
    I.install_file_types(folder + '/ZData')
    write(OPEN, 'Name=ZBrush', 'Comment=Open in ZBrush (Maxon App)', 'Exec=' + command('open %f'), 'Icon=wine-for-zbrush', 'NoDisplay=true',
          'MimeType=' + ''.join(m + ';' for m in I.OPENABLE))
    refresh(); subprocess.run(['xdg-mime', 'default', os.path.basename(OPEN)] + I.OPENABLE, capture_output=True)
    I.refresh_open_folders(); return True


def remove_all():
    """Everything above. The bottle, ZBrush and the user's files stay."""
    if os.path.exists(OPEN) and mine(OPEN) and not os.path.exists(OPEN_OTHER): I.uninstall_desktop()
    gone = [p for p in glob.glob(f'{APPS}/*.desktop') if mine(p)]
    for p in gone:
        os.unlink(p); ident = os.path.basename(p)[len(PREFIX):-8]
        for icon in glob.glob(f'{HI}/*/apps/{ident}.png') if re.match(r'maxon-zbrush', ident) else (): os.unlink(icon)
    for n in ('maxon-app-wine', 'wine-for-zbrush-setup'):
        for icon in glob.glob(f'{HI}/*/apps/{n}.png'): os.unlink(icon)
    for link in glob.glob(LINKS + '/*'):
        if os.path.islink(link) and os.readlink(link).startswith(M.PF + '/'): os.unlink(link)
    refresh(); return [os.path.basename(p) for p in gone]
