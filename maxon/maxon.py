#!/usr/bin/python3
"""Starts the Maxon App in a Bottles bottle and puts the Wine fixes on every ZBrush it installs.
usage: maxon.py [app | menu [FOLDER] | open FILE]     (BOTTLE=.. RUNNER=.. to change the defaults)
The installation itself, with a window, is setup_maxon.py.
The Maxon App itself is not changed: it downloads and installs as usual. This program only watches
"Program Files" of the bottle, and copies the Wine helper files next to each new ZBrush.exe."""
import fcntl, os, shutil, subprocess, sys, time
sys.dont_write_bytecode = True
HOME = os.path.expanduser('~'); HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import installer as wfz                                    # the wine-for-zbrush package's own steps
STATE = wfz.DATA + '/wine-for-zbrush'; PROGRAM = STATE + '/app'       # settings; the installed copy of this package
os.makedirs(STATE, exist_ok=True)
ROOT = HOME + '/.var/app/com.usebottles.bottles/data/bottles'

def use(bottle, runner, pfx=None):
    """All paths below belong to this bottle and this Wine. Nothing outside of them is written."""
    global BOTTLE, RUNNER, PFX, PF, S32, LIB
    BOTTLE, RUNNER = bottle, runner; os.environ.update(BOTTLE=bottle, RUNNER=runner)     # for the .sh helpers
    PFX = pfx or f'{ROOT}/bottles/{bottle}'; PF = PFX + '/drive_c/Program Files'
    S32 = PFX + '/drive_c/windows/system32'; LIB = f'{ROOT}/runners/{runner}/lib/wine/'

use(os.environ.get('BOTTLE', 'Maxon'), os.environ.get('RUNNER', 'soda-11.0-10-maxon'))
FILES = {'winhttp.dll': HERE + '/files/winhttp.dll'}       # next to every ZBrush.exe
FILES.update({f: f'{wfz.HERE}/files/{f}' for f in wfz.MSGBOX_FILES})
NB = '"native,builtin"'; APP = 'Software\\\\Wine\\\\AppDefaults\\\\'
USER = [('Software\\\\Wine\\\\DllOverrides', d, NB) for d in ('d3d11', 'dxgi')] + \
       [(APP + 'msedgewebview2.exe\\\\DllOverrides', d, '"builtin"') for d in ('d3d11', 'dxgi')] + \
       [(APP + 'msedgewebview2.exe\\\\Direct3D', 'renderer', '"vulkan"')] + \
       [(APP + e + '\\\\DllOverrides', 'winhttp', NB) for e in ('Maxon.exe', 'Red Giant Service.exe', 'ZBrush.exe')] + \
       [(wfz.OVERRIDE_KEY, 'comdlg32', NB)]
MX = 'Software\\\\Classes\\\\mxapp'

def log(m):
    print(time.strftime('%H:%M:%S ') + m, flush=True)

NOTE = """import sys, time
from gi.repository import Gio, GLib
name, path = 'org.freedesktop.Notifications', '/org/freedesktop/Notifications'
bus = Gio.bus_get_sync(Gio.BusType.SESSION)
nid = bus.call_sync(name, path, name, 'Notify', GLib.Variant('(susssasa{sv}i)', ('Wine for ZBrush', 0, 'wine-for-zbrush', 'Wine for ZBrush',
    sys.argv[1], [], {'urgency': GLib.Variant('y', 2)}, 4000)), None, 0, 5000, None).unpack()[0]
time.sleep(4)
bus.call_sync(name, path, name, 'CloseNotification', GLib.Variant('(u)', (nid,)), None, 0, 5000, None)"""

def notify(m):
    """Urgent, or GNOME hides it over a fullscreen ZBrush; only the sender can close it, so it does that after 4 s."""
    subprocess.Popen([sys.executable, '-c', NOTE, m], stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

def put(src, dst):
    """Copies only when needed, and never leaves a half-written file behind."""
    if os.path.exists(dst) and open(src, 'rb').read() == open(dst, 'rb').read():
        return False
    shutil.copy2(src, dst + '.new'); os.replace(dst + '.new', dst); return True

def zbrushes():
    for d in sorted(os.listdir(PF)) if os.path.isdir(PF) else ():
        if os.path.isfile(f'{PF}/{d}/ZBrush.exe'):
            yield f'{PF}/{d}'

def patch(folder):
    done = [f for f, src in FILES.items() if put(src, f'{folder}/{f}')]
    if not wfz.good_vcomp(f'{folder}/vcomp140.dll') and wfz.fix_vcomp(folder, S32, {})[2]:   # all processor cores
        done.append('vcomp140.dll')
    if done:
        log(f'patched {os.path.basename(folder)}: ' + ', '.join(done))
    return bool(done)

def zbrush_times():
    """Changes whenever an installer writes a ZBrush.exe."""
    return {f: os.stat(f + '/ZBrush.exe').st_ctime_ns for f in zbrushes()}

def read(name):
    return open(f'{PFX}/{name}', encoding='utf-8', errors='surrogateescape').read()

def same(a, b):
    return os.path.exists(a) and os.path.exists(b) and open(a, 'rb').read() == open(b, 'rb').read()

def pen_ok():
    good = same(S32 + '/wintab32.dll', LIB + 'x86_64-windows/wintab32.dll')
    for f, off, _old, new in wfz.PATCHES:
        with open(f'{ROOT}/runners/{RUNNER}/{f}', 'rb') as h: h.seek(off); good = good and h.read(len(new) // 2).hex() == new.lower()
    return good

def fixed(folder):
    """Are all files next to this ZBrush.exe in place?"""
    return all(same(src, f'{folder}/{f}') for f, src in FILES.items()) and \
        (wfz.good_vcomp(f'{folder}/vcomp140.dll') or not wfz.find_good_vcomp(folder))

def verify(folder):
    """What is really on the disk now. Only reads."""
    u, y = read('user.reg'), read('system.reg')
    on = lambda dll: wfz.reg_get(u, wfz.OVERRIDE_KEY, dll) == NB
    return {'files': same(S32 + '/zbfiledlg.dll', wfz.HERE + '/files/zbfiledlg.dll') and y.count('zbfiledlg.dll') >= 2,
            'boxes': on('comdlg32') and all(same(f'{folder}/{f}', FILES[f]) for f in wfz.MSGBOX_FILES),
            'login': on('winhttp') and same(folder + '/winhttp.dll', FILES['winhttp.dll'])}

def user_reg(*keys):
    wfz.edit_reg(PFX + '/user.reg', [x for x in USER if any(k in x[0] or k == x[1] for k in keys)], {})

def fix_page():
    """The Maxon App is a web page in another process: draw it with Vulkan, and again when something covered it."""
    user_reg('msedgewebview2.exe', 'd3d11', 'dxgi', 'Maxon.exe')
    put(FILES['winhttp.dll'], f'{PF}/Maxon/App Manager/winhttp.dll')
    return same(FILES['winhttp.dll'], f'{PF}/Maxon/App Manager/winhttp.dll') and \
        wfz.reg_get(read('user.reg'), APP + 'msedgewebview2.exe\\\\Direct3D', 'renderer') == '"vulkan"'

def fix_login():
    """Maxon's web requests, and the mxapp:// links of its pages."""
    user_reg('winhttp'); sysreg = PFX + '/system.reg'
    if os.path.isdir(PF + '/Red Giant/Services'): put(FILES['winhttp.dll'], PF + '/Red Giant/Services/winhttp.dll')
    wfz.edit_reg(sysreg, [(MX, 'URL Protocol', '""')], {})
    t = read('system.reg'); k = MX + '\\\\shell\\\\open\\\\command'
    if not wfz.reg_section(t, k):
        t = t.rstrip('\n') + f'\n\n[{k}] {int(time.time())}\n@="\\"C:\\\\Program Files\\\\Maxon\\\\App Manager\\\\Maxon.exe\\" \\"%1\\""\n'
        open(sysreg, 'w', encoding='utf-8', errors='surrogateescape').write(t)
    return same(FILES['winhttp.dll'], PF + '/Red Giant/Services/winhttp.dll')

def fix_pen():
    put(LIB + 'x86_64-windows/wintab32.dll', S32 + '/wintab32.dll'); return pen_ok()

def fix_files():
    for f in ('zbfiledlg.dll', 'zbfiledlg.py'): put(f'{wfz.HERE}/files/{f}', f'{S32}/{f}')
    wfz.set_inproc_server(PFX + '/system.reg', 'zbfiledlg.dll')
    return same(S32 + '/zbfiledlg.dll', wfz.HERE + '/files/zbfiledlg.dll') and read('system.reg').count('zbfiledlg.dll') >= 2

def fix_settings():
    """Read by ZBrush.exe only, so they can wait here until the Maxon App installs one."""
    wfz.ensure_dll_overrides(PFX + '/user.reg'); user_reg('ZBrush.exe', 'comdlg32')
    wfz.edit_reg(PFX + '/system.reg', [(wfz.KNOWN_DLLS, 'comdlg32', None)], {})
    return wfz.reg_get(read('user.reg'), wfz.OVERRIDE_KEY, 'comdlg32') == NB

BOTTLE_FIXES = (('page', fix_page), ('login', fix_login), ('pen', fix_pen), ('files', fix_files), ('settings', fix_settings))

def prepare():
    """Everything that belongs to the bottle, not to one ZBrush version. The registry keys go by the
    name ZBrush.exe, so they are already there when the Maxon App installs one."""
    if wfz.bottle_processes(PFX):
        log('bottle is running, its settings were left as they are'); return False
    for f in (PFX + '/system.reg', PFX + '/user.reg'):
        if not os.path.exists(f + '.bak-maxon'): shutil.copy2(f, f + '.bak-maxon')
    bad = [n for n, fix in BOTTLE_FIXES if not fix()]
    log('bottle is ready' if not bad else 'bottle: not complete: ' + ', '.join(bad)); return True

def watch(alive, every=1.0):
    """While the bottle runs. A new ZBrush.exe gets its fixes as soon as it stopped growing, in a window."""
    seen = {}
    try: import follow; show = follow.Follow()
    except Exception as e: show = None; log(f'no window: {e}')               # the fixes work without it
    try: import rest; calm = rest.Rest()
    except Exception as e: calm = None; log(f'the Maxon App will not rest: {e}')
    while alive():
        if calm:
            try: calm.tick(bool(show and show.phase))
            except Exception as e: log(f'rest: {type(e).__name__}: {e}'); calm = None
        if show:
            try: show.tick()
            except Exception as e: log(f'window: {type(e).__name__}: {e}'); show.phase = None
        for f in zbrushes():
            st = os.stat(f + '/ZBrush.exe'); now = (st.st_size, st.st_mtime_ns, st.st_ino)
            if show and show.phase: seen.pop(f, None); continue              # its installer is still working
            if seen.get(f) == now and not fixed(f): repair(show, f)
            seen[f] = now
        time.sleep(every)
    return show

def repair(show, folder):
    if show:
        try: return show.fix(folder)
        except Exception as e: log(f'window: {type(e).__name__}: {e}')
    if patch(folder): notify(f'{os.path.basename(folder)}: Wine fixes are on.')

def running(name):
    """Is a program whose name begins like this running in the bottle? (Linux keeps only 15 letters.)"""
    for p in os.listdir('/proc'):
        try:
            if p.isdigit() and open(f'/proc/{p}/comm').read().startswith(name) and \
               ('WINEPREFIX=' + PFX).encode() in open(f'/proc/{p}/environ', 'rb').read().split(b'\0'): return True
        except OSError: pass
    return False

def repair_before(folder):
    if patch(folder): notify(f'{os.path.basename(folder)}: missing Wine fixes were put back.')

def in_session(folder, exe, *args):
    return subprocess.call(['bash', HERE + '/in-session.sh', os.path.relpath(folder, PF), exe, *args])

def launch(folder):
    """Starts ZBrush next to a running Maxon App (one bottle = one sandbox), or on its own."""
    if running('ZBrush.exe'): notify('ZBrush is already running.'); log('ZBrush is already running'); return 0
    repair_before(folder)
    return in_session(folder, 'ZBrush.exe') if running('Maxon.exe') else start(folder, 'ZBrush.exe')

def launch_app():
    folder = PF + '/Maxon/App Manager'
    return in_session(folder, 'Maxon.exe') if running('ZBrush.exe') and not running('Maxon.exe') else start(folder, 'Maxon.exe')

def running_folder():
    """The folder of the ZBrush that runs now. A second one of the same version hands its file over to it."""
    for p in filter(str.isdigit, os.listdir('/proc')):
        try:
            if open(f'/proc/{p}/comm').read().strip() != 'ZBrush.exe' or ('WINEPREFIX=' + PFX).encode() not in open(f'/proc/{p}/environ', 'rb').read().split(b'\0'): continue
            line = open(f'/proc/{p}/cmdline', 'rb').read().split(b'\0')[0].decode('utf-8', 'replace').replace('\\', '/')
            for f in zbrushes():
                if f'/{os.path.basename(f)}/' in line or os.readlink(f'/proc/{p}/cwd') == f: return f
        except OSError: pass

def open_file(path):
    """Double-click on a ZBrush file."""
    path = os.path.realpath(path); z = list(zbrushes()); name = os.path.basename(path)
    if not z: notify('There is no ZBrush in the Maxon App yet.'); return 1
    if subprocess.run(['flatpak', 'run', '--command=test', wfz.FLATPAK_ID, '-r', path], stderr=subprocess.DEVNULL).returncode:
        notify(f'{name} is in a folder Bottles has no access to. Move it to another folder, or open it from inside ZBrush.'); return 1
    win = 'Z:' + path.replace('/', '\\'); now = running('ZBrush.exe'); folder = now and running_folder() or z[-1]
    if not now: repair_before(folder)
    if now or running('Maxon.exe'): return in_session(folder, 'ZBrush.exe', win)
    return start(folder, 'ZBrush.exe', win)

def start(folder, exe, *args):
    lock = open(f'{STATE}/.lock-{BOTTLE}', 'w')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: notify('It is already running.'); log('already running'); return 1
    prepare(); r = f'{ROOT}/runners/{RUNNER}'
    job = f'cd "$1"; shift; "{r}/bin/wine" "$@" >/dev/null 2>"{PFX}/maxon.log"; "{r}/bin/wineserver" -w'
    p = subprocess.Popen(['flatpak', 'run', '--command=env', 'com.usebottles.bottles', 'WINEPREFIX=' + PFX, 'WINEFSYNC=1',
        'WINEDEBUG=fixme-all,err+all', 'WINEDLLOVERRIDES=winemenubuilder.exe=d', 'bash', '-c', job, 'job', folder, exe, *args])
    show = watch(lambda: p.poll() is None); lock.close()
    while show and show.win and show.win.open: time.sleep(0.5)           # the user is still reading the window
    return p.returncode

if __name__ == '__main__':
    sys.modules['maxon'] = sys.modules['__main__']        # follow.py uses this very module
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'app'
    if cmd == 'open' and len(sys.argv) > 2: sys.exit(open_file(sys.argv[2]))
    if cmd == 'menu':
        z = list(zbrushes()); z = [f for f in z if len(sys.argv) < 3 or os.path.basename(f) == sys.argv[2]]
        if not z: notify('This ZBrush is not there any more. The Maxon App can install it again.'); sys.exit(1)
        sys.exit(launch(z[-1]))
    if cmd == 'app': sys.exit(launch_app())
    print(__doc__); sys.exit(2)
