#!/usr/bin/env python3
"""Install Wine for ZBrush: the setup window.

Checks the computer, creates a Bottles bottle, runs ZBrush's own Windows installer in it and applies
the fixes (installer.py). The window itself is files/setup_ui.py, drawn by the Bottles Flatpak.
"""
import base64, fcntl, json, mmap, os, queue, re, shutil, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import folders as F
import installer as I

APP = I.FLATPAK_ID
HU = (os.environ.get('WFZ_LANG') or os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG', '')).lower().startswith('hu')
LOG = os.path.join(os.path.expanduser(os.environ.get('XDG_CACHE_HOME', '~/.cache')), 'wine-for-zbrush-setup.log')
SELINUX_CMD = 'sudo setsebool -P selinuxuser_execmod 1'
FLATHUB = 'https://dl.flathub.org/repo/flathub.flatpakrepo'
MAPS = 1048576                                  # what Fedora and Arch use; older kernels' own value is 65530
MAPS_CHOICES = ((65530, 'Default', 'Alap'), (262144, 'Medium', 'Közepes'), (MAPS, 'High, recommended', 'Magas, ajánlott'),
                (2147483642, 'Highest', 'Legnagyobb'))      # the last one is SteamOS' value
FOLDER_EVENTS = ('folders', 'add_folder', 'save_folders')
MAPS_FILE = '/etc/sysctl.d/90-wine-for-zbrush.conf'
SERVICES = {'services.exe', 'winedevice.exe', 'plugplay.exe', 'svchost.exe', 'rpcss.exe', 'lsass.exe',
            'explorer.exe', 'conhost.exe', 'tabtip.exe', 'rundll32.exe', 'wineserver', 'start.exe', 'winedbg.exe'}


def T(en, hu):
    return hu if HU else en


class Failed(Exception):
    pass


def UNCHECKED():
    return T('I can\'t check if this file is genuine. Only use one you downloaded from maxon.net yourself.',
             'Nem tudom ellenőrizni, hogy eredeti-e. Csak olyat használj, amit te töltöttél le a maxon.net-ről!')


def exe_info(path):
    """ProductName and ProductVersion of a Windows program, or None if it isn't one."""
    with open(path, 'rb') as f:
        if f.read(2) != b'MZ': return None
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as d:
            out = []
            for key in ('ProductName', 'ProductVersion'):
                k = key.encode('utf-16le') + b'\0\0'; i = d.find(k, 0, 64 << 20)
                out.append(d[i + len(k):i + len(k) + 120].decode('utf-16le', 'replace').lstrip('\0').split('\0')[0].strip() if i >= 0 else '')
    return out


def bottles_flatpak():
    return bool(shutil.which('flatpak')) and subprocess.run(
        ['flatpak', 'info', APP], capture_output=True).returncode == 0


def bottles_root():
    return os.path.expanduser(f'~/.var/app/{APP}/data/bottles')


def cli(*args):
    return ['flatpak', 'run', '--command=bottles-cli', APP, *args]


def wine_processes(bdir):
    """Names of all Wine processes of this bottle, services included."""
    want, found = os.path.realpath(bdir), []
    for pid in filter(str.isdigit, os.listdir('/proc')):
        try:
            exe = os.path.basename(os.readlink(f'/proc/{pid}/exe'))
            if not exe.startswith('wine'):
                continue
            env = open(f'/proc/{pid}/environ', 'rb').read().split(b'\0')
            if any(e.startswith(b'WINEPREFIX=') and os.path.realpath(os.fsdecode(e[11:])) == want for e in env):
                found.append(open(f'/proc/{pid}/comm').read().strip())
        except OSError:
            continue
    return found


def folder_size(path):
    total = 0
    for d, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.lstat(os.path.join(d, f)).st_size
            except OSError:
                pass                            # an installer renames and deletes files meanwhile
    return total


def zbrush_size(program_files):
    """Bytes in every "...ZBrush..." folder of Program Files."""
    names = os.listdir(program_files) if os.path.isdir(program_files) else ()
    return sum(folder_size(os.path.join(program_files, n)) for n in names if 'zbrush' in n.lower())


def size_text(size):
    text = f'{size / 1e9:.1f} GB' if size >= 1e9 else f'{size / 1e6:.0f} MB'
    return text.replace('.', ',') if HU else text


def message(text):
    """For the time before there is a window: whatever the desktop has, and the terminal."""
    print(text, flush=True)
    for tool in (['zenity', '--info', '--no-markup', '--width=520', '--title=Wine for ZBrush', '--text=' + text],
                 ['kdialog', '--title', 'Wine for ZBrush', '--msgbox', text],
                 ['notify-send', 'Wine for ZBrush', text]):
        if shutil.which(tool[0]):
            subprocess.run(tool, stderr=subprocess.DEVNULL)
            break


def ask_scope():
    """Who gets Bottles: '--user', '--system', or None if the window was closed."""
    if not shutil.which('zenity'):
        return '--user'                         # needs no password, so it always works
    me, everyone = T('Only me', 'Csak nekem'), T('Everyone', 'Mindenkinek')
    q = subprocess.run(['zenity', '--question', '--no-markup', '--width=520', '--title=Wine for ZBrush',
                        '--ok-label=' + me, '--cancel-label=' + T('Cancel', 'Mégse'), '--extra-button=' + everyone,
                        '--text=' + T('ZBrush needs Bottles, a free program. It will be downloaded now. Who should get it?\n\n'
                                      'Only me: no password needed. If unsure, choose this.\n'
                                      'Everyone: every user of this computer gets Bottles; it may ask for an administrator password. '
                                      'ZBrush itself is still set up only for you.',
                                      'A ZBrushhoz kell a Bottles, egy ingyenes program. Most letöltöm. Kinek települjön?\n\n'
                                      'Csak nekem: nem kell hozzá jelszó. Ha nem vagy biztos benne, ezt válaszd.\n'
                                      'Mindenkinek: a gép minden felhasználója megkapja a Bottlest; rendszergazdai jelszót kérhet. '
                                      'Maga a ZBrush ekkor is csak neked lesz beállítva.')],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    if q.stdout.strip() == everyone:
        return '--system'
    return '--user' if q.returncode == 0 else None


def run_with_bar(commands, text, can_stop=True):
    """Runs the commands one by one behind a progress window. Returns (worked, last output lines)."""
    def progress():
        return subprocess.Popen(['zenity', '--progress', '--pulsate', '--auto-close', '--width=520',
                                 '--title=Wine for ZBrush', '--text=' + text] + ([] if can_stop else ['--no-cancel']),
                                stdin=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL)

    print(text, flush=True)
    bar = None
    if shutil.which('zenity'):
        bar = progress()
    elif shutil.which('notify-send'):
        subprocess.run(['notify-send', 'Wine for ZBrush', text])
    output, worked = [], True
    for cmd in commands:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, errors='replace')
        reader = threading.Thread(target=lambda out=p.stdout: [(output.append(l), print('  ' + l, end='', flush=True))
                                                               for l in out], daemon=True)
        reader.start()
        while p.poll() is None:
            if can_stop and bar and bar.poll() is not None:     # Cancel was pressed
                # the window can pop up while you type, and a space already presses its Cancel button
                if ask(T('Stop installing?', 'Leállítsam a telepítést?'), T('Stop', 'Leállítás'), T('Continue', 'Folytatás'),
                       '--default-cancel'):
                    p.terminate()
                    p.wait()
                    print(T('Cancelled.', 'Megszakítva.'))
                    return False, None
                bar = progress()
            time.sleep(0.2)
        reader.join(5)
        if p.returncode:
            worked = False
            break
    if bar:
        try:
            bar.stdin.write('100\n')
            bar.stdin.close()
        except OSError:
            pass
        bar.wait()
    return worked, output[-5:]


def ask(text, yes, no, *more):
    if shutil.which('zenity'):
        cmd = ['zenity', '--question', '--no-markup', '--width=520', '--title=Wine for ZBrush', '--ok-label=' + yes,
               '--cancel-label=' + no, '--text=' + text, *more]
    elif shutil.which('kdialog'):
        cmd = ['kdialog', '--title', 'Wine for ZBrush', '--yes-label', yes, '--no-label', no, '--yesno', text]
    else:
        return False
    return subprocess.run(cmd, stderr=subprocess.DEVNULL).returncode == 0


def install_flatpak():
    """Installs Flatpak with the system's own package manager, after a click and the password. True if it worked."""
    for tool, args in (('dnf', ['install', '-y']), ('apt-get', ['install', '-y']), ('zypper', ['--non-interactive', 'install']),
                       ('pacman', ['-S', '--noconfirm', '--needed'])):
        if shutil.which(tool):
            break
    else:
        tool = None
    output = []
    if tool and shutil.which('pkexec') and ask(
            T('ZBrush needs Flatpak, a free part of Linux that is missing here. Install it now? It asks for your password.',
              'A ZBrushhoz kell a Flatpak, a Linux egy ingyenes része, ami itt hiányzik. Telepítsem most? A jelszavadat kéri.'),
            T('Install', 'Telepítés'), T('Cancel', 'Mégse')):
        # not stoppable: breaking off a system install halfway does harm
        _ok, output = run_with_bar([['pkexec', shutil.which(tool), *args, 'flatpak']],
                                   T('Installing Flatpak…', 'A Flatpak telepítése…'), can_stop=False)
    if shutil.which('flatpak'):
        return True
    message(T('Flatpak was not installed. ZBrush can\'t be set up without it. Start this again to retry.',
              'A Flatpak nem települt fel. Nélküle nem lehet beállítani a ZBrusht. Indítsd újra, ha megpróbálnád még egyszer.') +
            '\n\n' + ''.join(output))
    return False


def install_bottles():
    """Installs Bottles from Flathub, for this user or for everyone, and Flatpak before it if needed. True if it worked."""
    if not shutil.which('flatpak') and not install_flatpak():
        return False
    if bottles_flatpak():
        return True
    scope = ask_scope()
    if not scope:
        return False
    # --noninteractive would also forbid the system's password window, which --system can need
    quiet = ['--noninteractive'] if scope == '--user' else []
    worked, output = run_with_bar(
        [['flatpak', 'remote-add', scope, '--if-not-exists', 'flathub', FLATHUB],
         ['flatpak', 'install', scope, *quiet, '-y', 'flathub', APP]],
        T('Installing Bottles first. This is a big download, it can take several minutes.',
          'Előbb telepítem a Bottlest. Ez nagy letöltés, több percig is tarthat.'))
    if output is None:                          # stopped by the user
        return False
    if worked and bottles_flatpak():
        return True
    message(T('Bottles could not be installed. Is the internet working?', 'A Bottles telepítése nem sikerült. Működik az internet?') +
            '\n\n' + ''.join(output))
    return False


def open_log():
    """Every start is added to the same log, so opening the window again doesn't lose the last run."""
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    if os.path.exists(LOG) and os.path.getsize(LOG) > 2_000_000:
        os.replace(LOG, LOG + '.old')
    f = open(LOG, 'a', encoding='utf-8')
    f.write(time.strftime('\n===== %Y-%m-%d %H:%M:%S\n'))
    f.flush()
    return f


def only_one():
    """False if a setup is already running. The lock ends with this process, however it ends."""
    global _lock
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    _lock = open(LOG[:-4] + '.lock', 'w')
    try:
        fcntl.flock(_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return True


class Setup:
    def __init__(self, follow=False):
        """follow: only shows work that another program does, so the window may be closed at any time."""
        self.ui = subprocess.Popen(
            ['flatpak', 'run', '--env=WFZ_LANG=' + ('hu' if HU else 'en'), '--env=WFZ_FOLLOW=' + '1' * follow, '--command=python3', APP, '-c',
             open(os.path.join(HERE, 'files', 'setup_ui.py'), encoding='utf-8').read()],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8')
        self.lock = threading.Lock()
        self.events = queue.Queue()
        self.bottle = None
        self.logfile = open_log()
        threading.Thread(target=self.read_ui, daemon=True).start()

    # ---- talking to the window
    def tell(self, cmd, **kw):
        with self.lock:
            try:
                self.ui.stdin.write(json.dumps(dict(kw, cmd=cmd)) + '\n')
                self.ui.stdin.flush()
            except (OSError, ValueError):
                pass

    def read_ui(self):
        for line in self.ui.stdout:
            try:
                self.events.put(json.loads(line))
            except ValueError:
                pass
        self.events.put({'ev': 'close'})

    def log(self, text):
        self.logfile.write(text + '\n')
        self.logfile.flush()
        self.tell('log', text=text)

    def show_logos(self, bottle=None):
        """ZBrush's own icon if it's on this computer (it's Maxon's, so it isn't in this package), and Tux."""
        root, png = bottles_root(), None
        names = [bottle] if bottle else I.find_zbrush_bottles(root) if os.path.isdir(os.path.join(root, 'bottles')) else []
        for name in names:
            icons = I.read_icons(os.path.join(I.zbrush_dir(os.path.join(root, 'bottles', name)), 'ZData', 'ZLogo.ico'))
            if icons:
                png = icons[max(icons)]
                break
        files = os.path.join(HERE, 'files', 'icons')
        if not png:
            with open(os.path.join(files, 'clay.png'), 'rb') as f:
                png = f.read()
        with open(os.path.join(files, 'tux.png'), 'rb') as f:
            tux = f.read()
        self.tell('logos', images=[(n, base64.b64encode(p).decode()) for n, p in (('ZBrush', png), ('Linux', tux))])

    # ---- checks
    def check(self):
        items, ready = [], True
        items.append(dict(title='Bottles', state='ok', detail=T('installed', 'telepítve')))

        blocked = False
        if shutil.which('getenforce') and shutil.which('getsebool'):
            mode = subprocess.run(['getenforce'], capture_output=True, text=True).stdout.strip()
            val = subprocess.run(['getsebool', 'selinuxuser_execmod'], capture_output=True, text=True).stdout.strip()
            blocked = mode == 'Enforcing' and val.endswith('off')
        if blocked:
            ready = False
            items.append(dict(title='SELinux', state='fail', action='selinux' if shutil.which('pkexec') else '',
                              command=SELINUX_CMD, detail=T(
                'This protection blocks Wine. The button allows programs to modify their own loaded code, which Wine '
                'needs; the protection stays on. It asks for your password. The same in a terminal:\n',
                'Ez a védelem letiltja a Wine-t. A gomb megengedi, hogy a programok módosítsák a saját betöltött kódjukat, '
                'mert ez kell a Wine-nak. A védelem bekapcsolva marad. A jelszavadat kéri. Ugyanez terminálban:\n') + SELINUX_CMD))
        else:
            items.append(dict(title='SELinux', state='ok', detail=T('does not block Wine', 'nem akadályozza a Wine-t')))

        try:
            with open('/proc/sys/vm/max_map_count') as f:
                maps = int(f.read())
        except (OSError, ValueError):
            maps = MAPS
        can = shutil.which('pkexec') and shutil.which('sysctl')
        choices = [(v, f'{T(en, hu)} ({v})') for v, en, hu in MAPS_CHOICES]
        if maps not in dict(choices):
            choices = sorted(choices + [(maps, T('Now', 'Most') + f' ({maps})')])
        items.append(dict(
            title=T('Memory limit', 'Memóriakorlát'), state='warn' if maps < MAPS else 'ok',
            action='maps' if can else '', choices=choices if can else [], current=maps, suggested=max(maps, MAPS),
            command=f'echo "vm.max_map_count = {MAPS}" | sudo tee {MAPS_FILE} && sudo sysctl -p {MAPS_FILE}' if maps < MAPS else '',
            detail=(T('Low: ZBrush can crash with big models. ', 'Alacsony: a ZBrush nagy modelleknél összeomolhat. ')
                    if maps < MAPS else '') + T(
                'How many memory areas a program may use (vm.max_map_count), now %d. It uses up no RAM.',
                'Hány memóriaterületet használhat egy program (vm.max_map_count), most %d. RAM-ot nem foglal.') % maps))

        kind = os.environ.get('XDG_SESSION_TYPE', '')
        if kind == 'x11':
            items.append(dict(title='X11', state='ok', detail=T('supported', 'támogatott')))
        elif kind == 'wayland':                 # only a warning: whoever wants to can still install
            items.append(dict(title='Wayland', state='warn', detail=T(
                'Not supported, only X11 is. You can install it, but at your own risk. To switch to X11: log out, click your '
                'name, and choose an X11 session (e.g. "GNOME on Xorg") with the gear at the bottom right.',
                'Nem támogatott, csak az X11. Telepítheted, de saját felelősségre. Váltás X11-re: jelentkezz ki, kattints a '
                'nevedre, és a jobb alsó fogaskeréknél válassz X11 munkamenetet (pl. „GNOME on Xorg”).')))
        else:
            items.append(dict(title=T('Session: ', 'Munkamenet: ') + (kind or '?'), state='warn', detail=T(
                'Could not tell if this is X11. Only X11 is supported.',
                'Nem derült ki, hogy ez X11-e. Csak az X11 támogatott.')))

        root = bottles_root()
        where = root if os.path.isdir(root) else os.path.expanduser('~')
        free = shutil.disk_usage(where).free / 1e9
        need = 15
        items.append(dict(title=T('Free disk space', 'Szabad hely'), state='ok' if free > need else 'warn',
                          detail=T(f'{free:.0f} GB', f'{free:.0f} GB') + ('' if free > need else T(
                              f' (about {need} GB is recommended)', f' (kb. {need} GB ajánlott)'))))

        bottles = []
        if os.path.isdir(os.path.join(root, 'bottles')):
            for name in I.find_zbrush_bottles(root):
                bdir = os.path.join(root, 'bottles', name)
                bottles.append(dict(name=name, program=os.path.basename(I.zbrush_dir(bdir)),
                                    fixed=os.path.exists(os.path.join(bdir, I.STATE))))
        self.tell('checks', items=items, bottles=bottles, ready=ready)
        self.tell_folders()

    # ---- running things
    def run(self, cmd, stdin=None, on_line=None):
        """Runs a command, its output goes to the log. Returns the exit code."""
        self.logfile.write('$ ' + ' '.join(cmd) + '\n')
        p = subprocess.Popen(cmd, stdin=open(stdin) if stdin else subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
        for line in p.stdout:
            line = line.rstrip()
            if on_line and on_line(line):
                continue
            # Bottles' coloured progress bars and Wine's debug lines only go to the log file
            if '\x1b' in line or line.startswith(('wine', '0')) or ':fixme:' in line or ':err:' in line:
                self.logfile.write(line + '\n')
            elif line:
                self.log(line)
        return p.wait()

    def helper(self, step, *args):
        """files/bottles_helper.py inside the Bottles Flatpak."""
        result = {}

        def on_line(line):
            if not line.startswith('@@WFZ '):
                self.logfile.write(line + '\n')
                return True
            try:
                m = json.loads(line[6:])
            except ValueError:
                return False
            if 'frac' in m:
                self.tell('step', id=step, state='run', detail=f'{m["frac"] * 100:.0f}%')
                self.tell('progress', frac=m['frac'])
            else:
                result.update(m)
            return True
        self.run(['flatpak', 'run', '--command=python3', APP, '-', *args],
                 stdin=os.path.join(HERE, 'files', 'bottles_helper.py'), on_line=on_line)
        return result.get('ok', False), result.get('msg', '')

    def programs(self, bottle):
        """Programs (ZBrush, an installer ...; not Wine's own services) running in the bottle."""
        return [c for c in wine_processes(os.path.join(bottles_root(), 'bottles', bottle)) if c not in SERVICES]

    def settle(self, bottle, step):
        """Waits until nothing runs in the bottle, then ends Wine's leftover services."""
        quiet = 0
        while quiet < 3:
            left = self.programs(bottle)
            quiet = 0 if left else quiet + 1
            if left:
                self.tell('step', id=step, state='run', detail=T(
                    'Waiting for these to close: ', 'Ezek bezárására várok: ') + ', '.join(sorted(set(left))[:3]))
            time.sleep(1)
        bdir = os.path.join(bottles_root(), 'bottles', bottle)
        if wine_processes(bdir):
            self.run(cli('stop', '-b', bottle))
            for _ in range(20):
                if not wine_processes(bdir):
                    break
                time.sleep(1)

    # ---- the folders Bottles can use (folders.py)
    def folder_text(self, why):
        return {'network': T('This is on a network drive (NAS). Bottles never gets those.', 'Ez hálózati meghajtón (NAS) van. Olyat a Bottles sosem kap.'),
                'contains': T('There is a network drive (NAS) inside this folder. Choose a smaller folder.', 'Ebben a mappában egy hálózati meghajtó (NAS) is van. Válassz szűkebb mappát.'),
                'whole': T('This is too much: all your files, or all drives. Choose one folder in it.', 'Ez túl sok: az összes fájlod vagy az összes meghajtó. Válassz benne egy mappát.'),
                'hidden': T('Hidden folders hold passwords and settings, so Bottles can\'t get them.', 'A rejtett mappákban jelszavak és beállítások vannak, ezért ezt nem kaphatja meg.'),
                'system': T('This folder belongs to the system.', 'Ez a rendszer mappája.'),
                'name': T('Flatpak can\'t use a folder with : ; or \\ in its name.', 'A Flatpak nem tud olyan mappát használni, aminek a nevében : ; vagy \\ van.'),
                'missing': T('This folder is not there now.', 'Ez a mappa most nincs meg.')}.get(why, '')

    def tell_folders(self, note='', saved=False):
        rows = [dict(r, title=os.path.basename(r['path']) or r['path'], text=self.folder_text(r['why'])) for r in F.listing(APP)]
        self.tell('folders', rows=rows, note=note, saved=saved)

    def folder_event(self, ev, m):
        if ev == 'folders':
            return self.tell_folders()
        if ev == 'add_folder':                  # a window of the desktop itself: Flatpak's own would already give the folder to Bottles
            title = T('A folder ZBrush can use', 'Mappa, amit a ZBrush elérhet')
            cmd = ['zenity', '--file-selection', '--directory', '--title=' + title] if shutil.which('zenity') else \
                ['kdialog', '--title', title, '--getexistingdirectory', os.path.expanduser('~')] if shutil.which('kdialog') else None
            path = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout.rstrip('\n') if cmd else ''
            why = F.refused(path) if path else None
            note = f'{path}\n{self.folder_text(why)}' if why else '' if cmd else T('Zenity is missing. Use Flatseal instead.', 'Hiányzik a Zenity. Használd helyette a Flatsealt.')
            return self.tell('folder_added', path='' if why else path, title=os.path.basename(path), note=note)
        left = F.save(APP, {str(k): bool(v) for k, v in m['want'].items()})
        self.logfile.write(f'folders: {m["want"]}, not done: {left}\n')
        self.tell_folders(T('Not everything could be changed: ', 'Nem mindent sikerült átállítani: ') + ', '.join(left) if left else
                          T('Saved. ZBrush sees it the next time you start it.', 'Elmentve. A ZBrush a következő indításától látja.'), saved=True)

    # ---- the installer the user chose
    def check_exe(self, path):
        """Only looks at the file, then asks. The name inside a file proves nothing, so this says so."""
        name, info = os.path.basename(path), None
        try: info = exe_info(path)
        except (OSError, ValueError) as e: self.log(str(e))
        product = ' '.join(info).strip() if info else ''
        if not info:
            ok, text = False, T('This is not a Windows program (.exe).', 'Ez nem Windows-program (.exe).')
        elif info[0] == 'Maxon Installer' or 'maxon app' in info[0].lower():
            ok, text = False, T('This is the installer of the Maxon App. Choose "With the Maxon App" for it.', 'Ez a Maxon App telepítője. Ahhoz „A Maxon Appal” utat válaszd.')
        else:
            ok, text = True, UNCHECKED()
            if 'zbrush' not in product.lower():
                text = T('This doesn\'t look like the installer of ZBrush. ', 'Ez nem ZBrush-telepítőnek látszik. ') + text
        self.tell('confirm_exe', exe=path, name=name, ok=ok, text=text)

    # ---- jobs
    STEP = {
        'runner': ('Download the Wine version (soda-11.0-10)', 'A Wine letöltése (soda-11.0-10)'),
        'bottle': ('Create the bottle', 'A bottle létrehozása'),
        'vc': ('Visual C++ runtime (Decimation Master needs it)', 'Visual C++ (a Decimation Masternek kell)'),
        'zbrush': ('ZBrush\'s own installer', 'A ZBrush saját telepítője'),
        'fix': ('Apply the fixes', 'A javítások telepítése'),
    }

    # the list under "Apply the fixes": id, the step number in installer.py's output, text
    FIXES = (
        ('f1', '1', 'Pen pressure stays after touching the mouse', 'A tollnyomás megmarad az egér használata után'),
        ('f2', '1', 'Pen pressure stays after a dialog', 'A tollnyomás megmarad egy ablak után'),
        ('f3', '1', 'No tearing while rotating', 'Nem csúszik szét a kép forgatáskor'),
        ('f4', '4', 'Your desktop\'s own file chooser', 'Az asztalod saját fájlválasztója'),
        ('f5', '5', 'All processor cores, Decimation Master', 'Minden processzormag, Decimation Master'),
        ('f6', '6', 'Later "not responding" warning', 'Később jön a „nem válaszol” ablak'),
        ('f7', '7', 'File icons and double-click', 'Fájlikonok és dupla kattintás'),
        ('f8', '8', 'GNOME message boxes', 'GNOME-os üzenetablakok'),
        ('f9', '9', 'Menu entry and dock icon', 'Menüpont és dokk-ikon'),
        ('f10', '10', 'ZBrush\'s folder in Applications', 'A ZBrush mappája az Applications mappában'),
        ('f11', '11', 'SELinux', 'SELinux'),
        ('f12', '12', 'Faster synchronization (fsync)', 'Gyorsabb szinkronizálás (fsync)'),
    )

    def step(self, sid, state, detail=''):
        self.tell('step', id=sid, state=state, detail=detail)

    def start_work(self, title, ids):
        self.tell('work', title=title, steps=[(i, T(*self.STEP[i])) for i in ids],
                  fixes=[(i, T(en, hu)) for i, _n, en, hu in self.FIXES])

    def need_runner(self):
        self.step('runner', 'run')
        rdir = os.path.join(bottles_root(), 'runners', I.BASE_RUNNER)

        def complete():                         # a broken-off download can leave half a folder
            return all(os.path.exists(os.path.join(rdir, *p)) for p in (
                ('bin', 'wine'), ('bin', 'wineserver'), ('lib', 'wine', 'x86_64-windows', 'ntdll.dll')))
        if not complete():
            for more in ((), ('again',)):       # downloads fail now and then: try twice
                ok, msg = self.helper('runner', 'runner', I.BASE_RUNNER, *(more or (['again'] if os.path.isdir(rdir) else [])))
                self.logfile.write(f'runner: ok={ok} complete={complete()} {msg}\n')
                if complete():
                    break
            else:
                self.step('runner', 'fail', msg)
                raise Failed(T('The Wine version could not be downloaded. Is the internet working?',
                               'Nem sikerült letölteni a Wine-t. Működik az internet?'))
        self.step('runner', 'ok')

    def need_vc(self, bottle):
        self.step('vc', 'run')
        dll = os.path.join(bottles_root(), 'bottles', bottle, 'drive_c', 'windows', 'system32', 'vcomp140.dll')
        if not (os.path.exists(dll) and not I.is_wine_builtin(dll)):
            ok, msg = self.helper('vc', 'dependency', bottle, 'vcredist2019')
            self.settle(bottle, 'vc')
            if not ok or not os.path.exists(dll) or I.is_wine_builtin(dll):
                self.log('vcredist2019: ' + (msg or 'vcomp140.dll is still missing'))
                return self.step('vc', 'warn', T(
                    'Failed. ZBrush works, but Decimation Master may not. Install "vcredist2019" in Bottles later.',
                    'Nem sikerült. A ZBrush működik, de a Decimation Master nem biztos. Később telepítsd a Bottlesben: „vcredist2019”.'))
        self.step('vc', 'ok')

    def apply(self, bottle, timeout):
        self.step('fix', 'run')
        now, worst = None, 'ok'
        notes = {'f5': T('Big models can be slow, see the details', 'Nagy modelleknél lassú lehet, lásd a részleteket'),
                 'f11': T('Can block Wine: click Allow on the first page', 'Akadályozhatja a Wine-t: az első oldalon engedélyezd')}

        def show(state):
            for sid, number, _en, _hu in self.FIXES:
                if now and number == now:
                    self.step(sid, state, {'warn': notes.get(sid, T('Not complete, see the details', 'Nem teljes, lásd a részleteket')),
                                           'skip': T('Left as it was', 'Maradt, ahogy volt')}.get(state, ''))

        def on_line(line):                      # "4. Native file dialogs", then "  [ok] ...", "  [-] ..." or "  [!] ..."
            nonlocal now, worst
            m = re.match(r'(\d+)(?:-\d+)?\. ', line)
            if m:
                show(worst)
                now, worst = m.group(1), 'ok'
                show('run')
            elif line.startswith('  [!]'):
                worst = 'warn'
            elif line.startswith('  [-]') and worst == 'ok':
                worst = 'skip'
            return False
        code = self.run([sys.executable, '-u', os.path.join(HERE, 'installer.py'), '--bottle', bottle, '--yes'] +
                        ([] if timeout else ['--keep-timeout']), on_line=on_line)
        show('fail' if code not in (0, 2) else worst)     # 2: finished, but something was skipped
        if code:
            self.step('fix', 'fail')
            raise Failed(T('The fixes could not be applied completely. The details say why.',
                           'A javításokat nem sikerült teljesen telepíteni. A részletekben ott van, miért.'))
        self.step('fix', 'ok')

    def job_install(self, exe, timeout):
        self.start_work(T('Installing ZBrush…', 'A ZBrush telepítése…'), ['runner', 'bottle', 'vc', 'zbrush', 'fix'])
        self.need_runner()
        root = bottles_root()
        self.step('bottle', 'run', T('This takes a minute or two', 'Ez egy-két perc'))
        bottle, n = 'ZBrush', 2
        while os.path.exists(os.path.join(root, 'bottles', bottle)):
            bottle, n = f'ZBrush-{n}', n + 1
        code = self.run(cli('new', '--bottle-name', bottle, '--environment', 'application', '--runner', I.BASE_RUNNER))
        yml = os.path.join(root, 'bottles', bottle, 'bottle.yml')
        if code or not os.path.exists(yml):
            self.step('bottle', 'fail')
            raise Failed(T('Bottles could not create the bottle.', 'A Bottles nem tudta létrehozni a bottle-t.'))
        self.step('bottle', 'ok', bottle)
        self.settle(bottle, 'bottle')
        self.step('bottle', 'ok', bottle)
        self.need_vc(bottle)
        self.step('zbrush', 'run', T('Click through ZBrush\'s installer. Keep the suggested folder, and don\'t start ZBrush at the end.',
                                     'Kattints végig a ZBrush telepítőjén. Hagyd a felajánlott mappát, és a végén ne indítsd el a ZBrusht.'))
        done = threading.Event()
        threading.Thread(target=self.show_copying, args=(bottle, done), daemon=True).start()
        try:
            self.run(cli('run', '-b', bottle, '-e', exe))
        finally:
            done.set()
        self.settle(bottle, 'zbrush')
        if not I.zbrush_dir(os.path.join(root, 'bottles', bottle)):
            self.step('zbrush', 'fail')
            raise Failed(T(f'ZBrush was not installed (no ZBrush.exe in the bottle "{bottle}"). Was the installer cancelled? '
                           f'You can delete this bottle in Bottles and try again.',
                           f'A ZBrush nem települt fel (nincs ZBrush.exe a(z) „{bottle}” bottle-ben). Megszakadt a telepítő? '
                           f'Ezt a bottle-t törölheted a Bottlesben, és próbáld újra.'))
        self.step('zbrush', 'ok')
        self.apply(bottle, timeout)
        self.finish(bottle)

    def show_copying(self, bottle, done):
        """While ZBrush's installer runs: how much it has already put on the disk."""
        pf, last = os.path.join(bottles_root(), 'bottles', bottle, 'drive_c', 'Program Files'), 0
        while not done.wait(1):
            size = zbrush_size(pf)
            if size > last and not done.is_set():
                self.step('zbrush', 'run', T('Copying files: ', 'Fájlok másolása: ') + size_text(size))
            elif size and size == last and not done.is_set():
                self.step('zbrush', 'run', T('Finish ZBrush\'s installer, but don\'t start ZBrush at the end. Copied: ',
                                             'Fejezd be a ZBrush telepítőjét, de a végén ne indítsd el a ZBrusht. Átmásolva: ') + size_text(size))
            last = size

    def job_fix(self, bottle, timeout):
        self.refuse_running(bottle)
        self.start_work(T('Applying the fixes…', 'A javítások telepítése…'), ['runner', 'vc', 'fix'])
        self.need_runner()
        self.need_vc(bottle)
        self.apply(bottle, timeout)
        self.finish(bottle)

    def job_uninstall(self, bottle):
        self.refuse_running(bottle)
        self.tell('work', title=T('Removing the fixes…', 'A javítások eltávolítása…'),
                  steps=[('fix', T('Remove the fixes', 'A javítások eltávolítása'))])
        self.step('fix', 'run')
        if self.run([sys.executable, '-u', os.path.join(HERE, 'installer.py'), '--bottle', bottle, '--uninstall', '--yes']):
            self.step('fix', 'fail')
            raise Failed(T('Removing the fixes failed.', 'Az eltávolítás nem sikerült.'))
        self.tell('end', ok=True, title=T('Removed', 'Eltávolítva'), buttons=['back', 'close'], text=T(
            'ZBrush and your files are still in the bottle.', 'A ZBrush és a fájljaid továbbra is a bottle-ben vannak.'))

    def refuse_running(self, bottle):
        if self.programs(bottle):
            raise Failed(T('ZBrush is running. Save your work, close it, and try again.',
                           'A ZBrush éppen fut. Mentsd el a munkádat, zárd be, és próbáld újra.'))
        self.tell('work', title='…', steps=[])
        if wine_processes(os.path.join(bottles_root(), 'bottles', bottle)):
            self.run(cli('stop', '-b', bottle))
            time.sleep(2)

    def finish(self, bottle):
        self.bottle = bottle
        self.show_logos(bottle)
        self.tell('end', ok=True, title=T('ZBrush is ready', 'Kész a ZBrush'), buttons=['start', 'folder', 'access', 'back', 'close'],
                  text=T('It is in your app menu. Always start it from there, not from the Bottles window.\n'
                         'In ZBrush turn on Preferences → Tablet → Use Tablet.\n'
                         'If your ZBrush files still have blank icons, refresh the file manager: F5.',
                         'Ott van az alkalmazásmenüben. Mindig onnan indítsd, ne a Bottles ablakából.\n'
                         'A ZBrushban kapcsold be: Preferences → Tablet → Use Tablet.\n'
                         'Ha a ZBrush-fájljaid ikonja még üres, frissítsd a fájlkezelőt: F5.'))

    def job(self, fn, **kw):
        try:
            fn(**kw)
        except Failed as e:
            self.tell('end', ok=False, title=T('Not finished', 'Nem fejeződött be'), buttons=['back', 'close'],
                      text=f'{e}\n' + T('Log: ', 'Napló: ') + LOG)
        except Exception as e:
            import traceback
            self.log(traceback.format_exc())
            self.tell('end', ok=False, title=T('Something went wrong', 'Valami hiba történt'), buttons=['back', 'close'],
                      text=f'{type(e).__name__}: {e}\n' + T('Log: ', 'Napló: ') + LOG)

    def main(self):
        detach = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        while True:
            m = self.events.get()
            ev = m.pop('ev')
            if ev == 'close':
                break
            if ev == 'ready':
                self.show_logos()
            if ev == 'language':
                global HU
                HU = bool(m['hu'])
            if ev in ('ready', 'recheck', 'language'):
                self.check()
            elif ev == 'selinux':               # only after a click; the system asks for the password
                subprocess.run(['pkexec', shutil.which('setsebool') or '/usr/sbin/setsebool', '-P',
                                'selinuxuser_execmod', '1'], stdin=subprocess.DEVNULL, capture_output=True)
                self.check()
            elif ev == 'maps':                  # only after a click, too
                value = m.get('value')
                if value in [c[0] for c in MAPS_CHOICES]:
                    keep = f'echo "vm.max_map_count = {value}" > {MAPS_FILE}' if value != MAPS_CHOICES[0][0] else f'rm -f {MAPS_FILE}'
                    subprocess.run(['pkexec', '/bin/sh', '-c', f'{keep} && sysctl -q -w vm.max_map_count={value}'],
                                   stdin=subprocess.DEVNULL, capture_output=True)
                self.check()
            elif ev == 'start':
                subprocess.Popen([os.path.expanduser('~/.local/bin/wine-for-zbrush-open')], **detach)
            elif ev == 'folder' and self.bottle:
                subprocess.Popen(['xdg-open', I.zbrush_dir(os.path.join(bottles_root(), 'bottles', self.bottle))], **detach)
            elif ev == 'maxon':                 # its own window; this one closes
                subprocess.Popen([sys.executable, os.path.join(HERE, 'maxon', 'setup_maxon.py')],
                                 env=dict(os.environ, WFZ_LANG='hu' if HU else 'en'), **detach)
                break
            elif ev in FOLDER_EVENTS:
                self.folder_event(ev, m)
            elif ev == 'check_exe':
                self.check_exe(m['exe'])
            elif ev in ('install', 'fix', 'uninstall'):
                self.job(getattr(self, 'job_' + ev), **m)
        try:
            self.ui.stdin.close()
        except OSError:
            pass
        return 0


if __name__ == '__main__':
    if not only_one():
        message(T('The setup window is already open.', 'A telepítőablak már nyitva van.'))
        sys.exit(1)
    sys.exit(Setup().main() if bottles_flatpak() or install_bottles() else 1)
