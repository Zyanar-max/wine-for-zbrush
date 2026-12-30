"""The window that shows what the Maxon App does in the background while it installs ZBrush (it only reads the
Maxon App's own logs and looks at the disk), and then puts the Wine fixes on, one by one, where the user sees it.
It only shows, it has no buttons: the installation is controlled in the Maxon App."""
import glob, os, re, sys, threading, time
import maxon as M
import setup as S, menu, window
T = S.T
# the folder is net.maxon.zbrush, or net.maxon-1.zbrush and so on (seen with 2027.1.1 after a cancelled 2026.2.1)
DL = re.compile(r'Downloading payload to: .*?(net\.maxon(?:-\d+)?\.zbrush)\\\S*?([\d.]+\d)_Installer', re.I)
RUN = re.compile(r"Found installer '.*?(net\.maxon(?:-\d+)?\.zbrush)\\\S*?([\d.]+\d)_Installer", re.I)


class Tail:
    """New lines of a log file, from now on."""
    def __init__(self, path, whole=False):
        self.path, self.pos, self.rest = path, 0 if whole or not os.path.exists(path) else os.path.getsize(path), ''

    def lines(self):
        try:
            if os.path.getsize(self.path) < self.pos: self.pos, self.rest = 0, ''          # a new log
            with open(self.path, encoding='utf-8', errors='replace') as f:
                f.seek(self.pos); text = self.rest + f.read(); self.pos = f.tell()
        except OSError:
            return []
        *full, self.rest = text.split('\n')
        return full


class Window(window.Window):
    STEP = {'download': ('The Maxon App downloads ZBrush', 'A Maxon App letölti a ZBrusht'),
            'zbrush': ('ZBrush is being installed', 'A ZBrush telepítése'),
            'fix': ('Apply the Wine fixes', 'A Wine-javítások telepítése')}
    FIXES = (('pen', '', 'Pen pressure and no tearing', 'Tollnyomás, és nem csúszik szét a kép'),
             ('cores', '', 'All processor cores, Decimation Master', 'Minden processzormag, Decimation Master'),
             ('files', '', 'Your desktop\'s own file chooser', 'Az asztalod saját fájlválasztója'),
             ('boxes', '', 'GNOME message boxes', 'GNOME-os üzenetablakok'),
             ('login', '', 'Maxon sign-in and license', 'Maxon bejelentkezés és licenc'),
             ('menu', '', 'Menu entry, icon and folder link', 'Menüpont, ikon és mappa'),
             ('types', '', 'File icons and double-click', 'Fájlikonok és dupla kattintás'))

    def __init__(self, mode):
        super().__init__(mode)
        self.open = True
        threading.Thread(target=self.wait_events, daemon=True).start()

    def wait_events(self):
        while True:
            ev = self.events.get()['ev']
            if ev == 'close': break
            if ev == 'ready': self.show_logos()
        self.open = False

    def shut(self):
        try: self.ui.stdin.close()
        except OSError: pass


class Follow:
    """Call tick() about once a second."""
    def __init__(self):
        self.log = Tail(M.PFX + '/drive_c/ProgramData/Maxon/Logs/maxon-service.log')
        self.win = self.phase = self.setuplog = None; self.size = 0; self.version = ''; self.source = 'net.maxon.zbrush'

    def tell(self, *a):
        if self.win and self.win.open: self.win.step(*a)

    def show(self, title, steps, mode):
        if self.win and self.win.open: self.win.shut()
        self.win = Window(mode); self.win.start_work(title, steps)

    def enter(self, phase, version):
        M.log(f'ZBrush {version}: {phase}')
        if self.phase is None or version != self.version: self.version = version; self.show(T(f'Installing ZBrush {version}…', f'A ZBrush {version} telepítése…'), list(Window.STEP), 'follow')
        self.phase, self.since, self.moved, self.size, self.seen = phase, time.time(), time.time(), 0, 0
        if phase == 'zbrush': self.tell('download', 'ok'); self.before = M.zbrush_times(); self.base = S.zbrush_size(M.PF)
        self.tell(phase, 'run'); self.note(T('Download started', 'Elindult a letöltés') if phase == 'download' else T('Installer started', 'Elindult a telepítő'))

    def note(self, text):
        if self.win and self.win.open: self.win.log(time.strftime('%H:%M:%S ') + text)

    def tick(self):
        for l in self.log.lines():
            d, r = DL.search(l), RUN.search(l)
            if d: self.source = d[1]; self.enter('download', d[2])
            elif r and self.phase != 'zbrush': self.enter('zbrush', r[2])
        if self.phase == 'download': self.download()
        elif self.phase == 'zbrush': self.install()

    def grown(self, size):
        if size != self.size: self.size, self.moved = size, time.time()
        return time.time() - self.moved

    def download(self):
        size = S.folder_size(M.PFX + '/drive_c/ProgramData/Maxon/Service/Downloads/' + self.source)
        still = self.grown(size)
        self.tell('download', 'run', S.size_text(size) + ('' if still < 30 else T(' (waiting, look at the Maxon App)', ' (vár, nézd meg a Maxon Appot)')))
        if still > 1800: self.end(False, T('The download has not moved for half an hour.', 'A letöltés fél órája nem halad.'))

    def exit_code(self):
        """BitRock's own log ends with it. Only a ZBrush installer's log that began after this phase counts."""
        for p in glob.glob(M.PFX + '/drive_c/users/*/AppData/Local/Temp/installbuilder_installer*.log'):
            try:
                if os.path.getmtime(p) < self.since - 5: continue
                with open(p, encoding='utf-8', errors='replace') as f: t = f.read()
            except OSError: continue
            if re.search(r'Installer: ZBrush', t[:3000]) and 'Installing files' in t[:6000]:
                m = re.search(r'Exiting with code (-?\d+)\s*$', t)
                if m: return int(m[1])
        return None

    def install(self):
        size = S.zbrush_size(M.PF); still = self.grown(size); code = self.exit_code()
        if code is None:
            new = max(0, size - self.base)
            self.tell('zbrush', 'run', T('Copied: ', 'Átmásolva: ') + S.size_text(new) if new else T('Unpacking…', 'Kicsomagolás…'))
            if M.running('Maxon_ZBrush'): self.seen = time.time()
            if time.time() - max(self.seen, self.since + 20) > 8:        # it ended without writing the end of its log
                return self.end(False, T('ZBrush\'s installer stopped before it was finished.', 'A ZBrush telepítője leállt, mielőtt végzett volna.'))
            if still > 900: self.end(False, T('The installer has not moved for 15 minutes.', 'A telepítő 15 perce nem halad.'))
            return
        if code: return self.end(False, T(f'ZBrush\'s installer stopped with code {code}.', f'A ZBrush telepítője leállt, kódja: {code}.'))
        now = M.zbrush_times(); new = [f for f in now if now[f] != self.before.get(f)] or list(now)
        if not new: return self.end(False, T('There is no ZBrush.exe after the installation.', 'A telepítés után nincs ZBrush.exe.'))
        folder = max(new, key=now.get); self.tell('zbrush', 'ok', os.path.basename(folder)); self.fix(folder)

    def fix(self, folder):
        """The visible part of the work: every fix gets its own line, and says what it did."""
        name = os.path.basename(folder)
        if not (self.win and self.win.open and self.phase):          # closed meanwhile, or another program installed this ZBrush
            self.show(T(f'Wine fixes for {name}', f'Wine-javítások: {name}'), ['fix'], 'fix')
        self.note(T('Folder: ', 'Mappa: ') + folder); self.tell('fix', 'run'); good = {}
        for k, fix in (('pen', self.do_pen), ('cores', self.do_cores), ('files', self.do_files), ('boxes', self.do_boxes),
                       ('login', self.do_login), ('menu', self.do_menu), ('types', self.do_types)):
            self.tell(k, 'run')
            try: good[k], text = fix(folder)
            except Exception as e: good[k], text = False, f'{type(e).__name__}: {e}'
            self.tell(k, 'ok' if good[k] else 'warn', text)
            M.log(f'{name}: {k} ' + ('ok' if good[k] else 'MISSING') + f' ({text})')
        self.tell('fix', 'ok' if all(good.values()) else 'warn'); self.end(True, '', folder, all(good.values()))

    # each returns (works now, what was done); the check reads the files again from the disk
    def copied(self, folder, files):
        new = [f for f in files if M.put(M.FILES[f], f'{folder}/{f}')]
        for f in new: self.note(T('copied: ', 'bemásolva: ') + f'{folder}/{f}')
        return T('Copied next to ZBrush.exe: ', 'Bemásolva a ZBrush.exe mellé: ') + ', '.join(new) if new else T('Was already there', 'Már ott volt')

    def do_pen(self, folder):
        return M.pen_ok(), T('In the Maxon App\'s own Wine, checked', 'A Maxon App saját Wine-jában van, ellenőrizve')

    def do_cores(self, folder):
        good, old, new = M.wfz.fix_vcomp(folder, M.S32, {}); good = M.wfz.fix_vcomp(folder, M.S32, {})[0]
        if new: self.note(T('copied: ', 'bemásolva: ') + folder + '/vcomp140.dll')
        if not good: return False, T(f'vcomp140.dll {old} uses only one core', f'A vcomp140.dll {old} csak egy magot használ')
        return True, (T(f'vcomp140.dll {old} used one core; replaced by ZBrush\'s own older copy', f'A vcomp140.dll {old} csak egy magot használt; helyette a ZBrush saját, régebbi példánya')
                      if new else T('Was already right', 'Már jó volt'))

    def do_files(self, folder):
        return M.verify(folder)['files'], T('Set together with the Maxon App, checked', 'A Maxon Appal együtt be lett állítva, ellenőrizve')

    def do_boxes(self, folder):
        text = self.copied(folder, M.wfz.MSGBOX_FILES); return M.verify(folder)['boxes'], text

    def do_login(self, folder):
        text = self.copied(folder, ['winhttp.dll']); return M.verify(folder)['login'], text

    def do_menu(self, folder):
        name = menu.add_zbrush(folder); return True, T(f'"{name}" in the app menu and in Applications', f'„{name}” az alkalmazásmenüben és az Applications mappában')

    def do_types(self, folder):
        return True, T('.ztl, .zpr and the others open in this ZBrush', 'A .ztl, .zpr és a többi ebben a ZBrushban nyílik meg') if menu.add_types(folder) else \
            T('Left as it was: they belong to your other ZBrush', 'Maradt, ahogy volt: a másik ZBrushodhoz tartoznak')

    def end(self, ok, text, folder=None, complete=True):
        self.phase = None; w = self.win; name = os.path.basename(folder or 'ZBrush')
        M.log(f'{name}: ' + (('ready' if complete else 'ready, but a fix is missing') if ok else 'not finished: ' + text))
        self.note(text or T('Finished', 'Kész'))
        if w and w.open:
            w.show_logos()
            w.tell('end', ok=ok and complete, title=(T('ZBrush is ready', 'Kész a ZBrush') if complete else T('ZBrush is ready, but a fix is missing', 'Kész a ZBrush, de egy javítás hiányzik')) if ok else T('Not finished', 'Nem fejeződött be'),
                   buttons=[], text=T('Below you can see what was done. Start ZBrush in the Maxon App or from the app menu.',
                   'Lent látod, mi történt. A ZBrusht a Maxon Appból vagy az alkalmazásmenüből indítsd.') if ok else text + T('\nControl the installation in the Maxon App: try it again there.', '\nA telepítést a Maxon Appon keresztül vezéreld: ott próbáld újra.'))
        else: M.notify(f'{name}: ' + (T('ready, the Wine fixes are on.', 'kész, a Wine-javítások bekapcsolva.') if ok else text))
