#!/usr/bin/python3
"""Installs the Maxon App in its own Bottles bottle, in a window that shows every step.
It has its own bottle and its own copy of Wine: other programs in Bottles are not touched.
usage: setup_maxon.py            (BOTTLE=.. for another bottle name)"""
import fcntl, hashlib, json, os, re, shutil, subprocess, sys, threading, time, urllib.request
sys.dont_write_bytecode = True
WANT = os.environ.get('BOTTLE', 'Maxon'); os.environ.update(BOTTLE=WANT, RUNNER='soda-11.0-10-maxon')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxon as M
import setup as S, menu, window
T, Failed, I = S.T, S.Failed, M.wfz
DXVK = 'dxvk-3.1.1'; MARK = '.maxon-setup.json'
WEBVIEW = 'https://go.microsoft.com/fwlink/?linkid=2124701'       # Microsoft's own link to the newest 64-bit version
SITE = 'https://www.maxon.net/en/downloads'                       # the user downloads the Maxon App there, this program never does
TESTED, TESTED_SHA = '2027.1.1', '921f0be313a8f9bc14222fef340423a6ee1bb6c335ace90e5ea317d6757eabb7'
QUIET = os.environ.get('WFM_UNATTENDED')                          # only for tests: nobody clicks through Maxon's installer


class Installer(window.Window):
    exe = None                                                   # the installer the user chose

    STEP = {'runner': ('A separate copy of Wine', 'Saját Wine-másolat'),
            'bottle': ('A separate bottle', 'Saját bottle'),
            'web': ('Microsoft WebView2', 'Microsoft WebView2'),
            'app': ('The installer you downloaded', 'Az általad letöltött telepítő'),
            'maxon': ('Maxon\'s own installer', 'A Maxon saját telepítője'),
            'program': ('This program\'s own files', 'A program saját fájljai'),
            'fix': ('Apply the Wine fixes', 'A Wine-javítások telepítése'),
            'zbrush': ('The fixes next to ZBrush', 'A javítások a ZBrush mellett')}        # only when repairing
    FIXES = (('page', '', 'The Maxon App\'s window never stays white', 'A Maxon App ablaka nem marad fehér'),
             ('login', '', 'Maxon sign-in and license', 'Maxon bejelentkezés és licenc'),
             ('pen', '', 'Pen pressure and no tearing in ZBrush', 'ZBrush: tollnyomás, és nem csúszik szét a kép'),
             ('files', '', 'Your desktop\'s own file chooser', 'ZBrush: az asztalod saját fájlválasztója'),
             ('settings', '', 'Settings that wait for ZBrush', 'Beállítások, amik a ZBrushra várnak'),
             ('menu', '', 'Menu entry and icon', 'Menüpont és ikon'),
             ('timeout', '', 'Later "not responding" warning', 'Később jön a „nem válaszol” ablak'))

    def plan(self):
        self.tell('plan', rows=[
            (T('A separate copy of Wine', 'Saját Wine-másolat'), T('Your other programs keep the Wine they have.', 'A többi programod Wine-ja marad, ami volt.')),
            (T(f'A separate bottle: {WANT}', f'Saját bottle: {WANT}'), T('Everything goes in here. Other bottles are not touched.', 'Minden ide kerül. A többi bottle-hez nem nyúlok.')),
            ('Microsoft WebView2', T('300 MB from microsoft.com. The Maxon App\'s window is drawn with it.', '300 MB a microsoft.com-ról. Ez rajzolja a Maxon App ablakát.')),
            ('Maxon App', T('From the file you chose above. Maxon\'s own installer opens, you click through it.', 'A fent kiválasztott fájlból. Megnyílik a Maxon saját telepítője, azt te kattintod végig.')),
            (T('Menu entries', 'Menüpontok'), T('They start a copy of this program in your home, so the downloaded folder can be deleted later.', 'Ezek a program egy példányát indítják a saját mappádból, így a letöltött mappa később törölhető.')),
            (T('Wine fixes', 'Wine-javítások'), T('You will see each one, and what it did.', 'Mindegyiket látni fogod, azt is, mit csinált.')),
            ('ZBrush', T('You install it in the Maxon App. A window opens then and puts the fixes on it.', 'Ezt már te telepíted a Maxon Appban. Utána megnyílik egy ablak, és felteszi rá a javításokat.'))])

    # ---- the file the user downloaded
    def pick(self, path):
        """Only looks at the file. Nothing is copied or started before the click on Install."""
        self.exe, state, name = None, 'fail', os.path.basename(path)
        try: info = S.exe_info(path)
        except (OSError, ValueError) as e: info, text = None, str(e)
        else: text = T('This is not a Windows program (.exe).', 'Ez nem Windows-program (.exe).')
        if info:
            product, version = info[0], re.sub(r'(\.0)+$', '', info[1])
            if product == 'Maxon Installer' or 'maxon app' in product.lower():
                self.exe = path; good = version == TESTED and I.sha256(path) == TESTED_SHA
                state = 'ok' if good else 'warn'
                text = T(f'Maxon App {version}, tested', f'Maxon App {version}, kipróbált változat') if good else \
                    T(f'Maxon App {version}, but not the same as the original file. The download may be broken, better download it again.',
                      f'Maxon App {version}, de nem egyezik az eredeti fájllal. Lehet, hogy hibás a letöltés, inkább töltsd le újra.') if version == TESTED else \
                    f'Maxon App {version}. ' + S.UNCHECKED() + T(f' (Tested: {TESTED})', f' (Kipróbálva: {TESTED})')
            elif 'zbrush' in product.lower():
                text = T('This is the installer of ZBrush. Here the Maxon App is needed; it will install ZBrush later.', 'Ez a ZBrush telepítője. Ide a Maxon App kell, a ZBrusht majd az telepíti.')
            else: text = T('This is not the installer of the Maxon App: ', 'Ez nem a Maxon App telepítője: ') + (product or name)
        self.picked = dict(name=name, state=state, text=text); self.tell('picked', **self.picked)

    picked = None

    # ---- small helpers
    def wine(self, script, *args):
        """A few lines of shell inside the Bottles sandbox, with this bottle and this Wine."""
        r = f'{M.ROOT}/runners/{M.RUNNER}/bin'
        return self.run(['flatpak', 'run', '--command=env', S.APP, 'WINEPREFIX=' + M.PFX, 'WINEFSYNC=1', 'WINEDEBUG=fixme-all,err+all',
                         'WINEDLLOVERRIDES=winemenubuilder.exe=d', f'WINE={r}/wine', f'WINESERVER={r}/wineserver', 'bash', '-c', script, 'job', *args])

    def download(self, step, url, dst, sha=None):
        self.log(T('Download: ', 'Letöltés: ') + url); part, h, got, said = dst + '.part', hashlib.sha256(), 0, 0
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r, open(part, 'wb') as f:
                size = int(r.headers.get('Content-Length') or 0)
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b); h.update(b); got += len(b)
                    if time.time() - said > 0.3:
                        said = time.time(); self.step(step, 'run', T('Downloading: ', 'Letöltés: ') + S.size_text(got) + (' / ' + S.size_text(size) if size else ''))
                        self.tell('progress', frac=got / size if size else None)
        except OSError as e:
            self.step(step, 'fail', str(e)); raise Failed(T('The download failed. Is the internet working?', 'A letöltés nem sikerült. Működik az internet?'))
        self.tell('progress', frac=None); self.log(f'  {got} bytes, sha256 {h.hexdigest()}')
        if (size and got != size) or (sha and h.hexdigest() != sha):
            os.unlink(part); self.step(step, 'fail'); raise Failed(T('The downloaded file is not the expected one, so it was deleted.', 'A letöltött fájl nem az, aminek lennie kell, ezért töröltem.'))
        os.replace(part, dst)

    def growing(self, step, text, folder, done):
        while not done.wait(1):
            size = S.folder_size(folder)
            if size > 1e6 and not done.is_set(): self.step(step, 'run', text + S.size_text(size))

    def install_exe(self, step, text, folder, script, *args):
        done = threading.Event(); threading.Thread(target=self.growing, args=(step, text, folder, done), daemon=True).start()
        try: code = self.wine(script, *args)
        finally: done.set()
        self.log(f'{step}: exit code {code}'); return code

    # ---- the steps
    def build_wine(self):
        self.need_runner(); self.step('runner', 'run')
        src, dst = f'{M.ROOT}/runners/{I.BASE_RUNNER}', f'{M.ROOT}/runners/{M.RUNNER}'
        with open(M.HERE + '/files/patches.json') as f: p = json.load(f)
        good = lambda: os.path.isdir(dst) and all(os.path.exists(f'{dst}/{f}') and I.sha256(f'{dst}/{f}') == h for f, h in p['sha256'].items())
        if not good():
            for f, h in I.ORIGINAL_SHA256.items():
                if I.sha256(f'{src}/{f}') != h: raise Failed(T(f'{I.BASE_RUNNER} is not the version these fixes were made for.', f'A {I.BASE_RUNNER} nem az a változat, amihez a javítások készültek.'))
            tmp = dst + '.new'
            if os.path.isdir(tmp): shutil.rmtree(tmp)
            shutil.copytree(src, tmp, symlinks=True, copy_function=os.link)        # hard links: no disk space
            data = {f: bytearray(open(f'{src}/{f}', 'rb').read()) for f in I.ORIGINAL_SHA256}
            for f, off, old, new in list(I.PATCHES) + [(x['file'], int(x['offset'], 16), x['old'], x['new']) for x in p['patches']]:
                old, new = bytes.fromhex(old), bytes.fromhex(new)
                if data[f][off:off + len(old)] != old: raise Failed(f'{f} {off:#x}: unexpected bytes')
                data[f][off:off + len(new)] = new
            for f, d in data.items():                                              # never write through a hard link
                os.unlink(f'{tmp}/{f}')
                with open(f'{tmp}/{f}', 'wb') as h: h.write(d)
                shutil.copymode(f'{src}/{f}', f'{tmp}/{f}')
            if os.path.isdir(dst): shutil.rmtree(dst)
            os.rename(tmp, dst)
            for x in p['patches']: self.log(f'{x["file"]} {x["offset"]}: {x["why"]}')
            if not good(): self.step('runner', 'fail'); raise Failed(T('The Wine copy is not right.', 'A Wine-másolat nem jó.'))
        self.step('runner', 'ok', M.RUNNER)

    def make_bottle(self):
        self.step('bottle', 'run', T('This takes a minute', 'Ez egy percig tart')); mark = f'{M.PFX}/{MARK}'
        if os.path.isdir(M.PFX):
            if not (os.path.exists(mark) and not json.load(open(mark))['done']):
                raise Failed(T(f'There is already a bottle called "{M.BOTTLE}".', f'Már van „{M.BOTTLE}” nevű bottle.'))
            self.log(T('Removing this setup\'s own unfinished bottle: ', 'Ennek a telepítőnek a félbemaradt bottle-jét törlöm: ') + M.PFX)
            self.wine('"$WINESERVER" -k; "$WINESERVER" -w'); shutil.rmtree(M.PFX)
        dxvk = f'{os.path.dirname(M.ROOT)}/bottles/dxvk/{DXVK}'
        for more in ((), ('again',)):                        # a new Bottles comes with another version, or with none
            if not os.path.exists(dxvk + '/x64/d3d11.dll'): self.log(T('Download: ', 'Letöltés: ') + DXVK); self.log(str(self.helper('bottle', 'dxvk', DXVK, *more)))
        self.step('bottle', 'run', T('This takes a minute', 'Ez egy percig tart'))
        code = self.run(S.cli('new', '--bottle-name', M.BOTTLE, '--environment', 'custom', '--arch', 'win64', '--runner', M.RUNNER, '--dxvk', DXVK))
        yml = M.PFX + '/bottle.yml'
        if code or not os.path.exists(yml) or I.read_yaml_value(yml, 'Runner') != M.RUNNER:
            self.step('bottle', 'fail'); raise Failed(T('Bottles could not create the bottle.', 'A Bottles nem tudta létrehozni a bottle-t.'))
        self.mark(False); self.settle(M.BOTTLE, 'bottle')
        for arch, d in (('x64', 'system32'), ('x32', 'syswow64')):
            for f in ('d3d11.dll', 'dxgi.dll'):
                src = f'{dxvk}/{arch}/{f}'
                if not os.path.exists(src): self.step('bottle', 'fail'); raise Failed(T(f'{DXVK} is missing in Bottles.', f'A Bottlesből hiányzik: {DXVK}.'))
                M.put(src, f'{M.PFX}/drive_c/windows/{d}/{f}')
        I.install_fsync(yml, {}); self.step('bottle', 'ok', M.BOTTLE)

    def mark(self, done):
        with open(f'{M.PFX}/{MARK}', 'w') as f: json.dump(dict(done=done, runner=M.RUNNER, time=time.strftime('%Y-%m-%d %H:%M')), f)

    def web(self, tmp):
        exe = tmp + '/webview2.exe'; self.download('web', WEBVIEW, exe); where = M.PFX + '/drive_c/Program Files (x86)/Microsoft/EdgeWebView'
        self.step('web', 'run', T('Installing…', 'Telepítés…'))
        self.install_exe('web', T('Installing, copied: ', 'Telepítés, átmásolva: '), where, '"$WINE" "$1" /silent /install; r=$?; "$WINESERVER" -k; "$WINESERVER" -w; exit $r', 'C:\\setup\\webview2.exe')
        app = where + '/Application'; v = [d for d in (os.listdir(app) if os.path.isdir(app) else ()) if os.path.exists(f'{app}/{d}/msedgewebview2.exe')]
        if not v: self.step('web', 'fail'); raise Failed(T('WebView2 was not installed.', 'A WebView2 nem települt fel.'))
        os.unlink(exe); self.step('web', 'ok', max(v))

    def maxon(self, tmp):
        self.step('app', 'run'); exe = tmp + '/maxon-app.exe'; self.log(T('Copy: ', 'Másolás: ') + self.exe)
        try: shutil.copyfile(self.exe, exe)
        except OSError as e: self.step('app', 'fail', str(e)); raise Failed(T('The installer you chose can\'t be read any more. Choose it again.', 'A kiválasztott telepítő már nem olvasható. Válaszd ki újra.'))
        self.step('app', 'ok', self.picked['name'] + ' · ' + self.picked['text'])
        self.step('maxon', 'run', T('Click through Maxon\'s installer window.', 'Kattints végig a Maxon telepítőablakán.'))
        self.wine('"$WINE" "$1" ' + ('--mode unattended --unattendedmodeui none' if QUIET else '') + '; r=$?; "$WINESERVER" -k; "$WINESERVER" -w; exit $r', 'C:\\setup\\maxon-app.exe')
        if not os.path.exists(M.PF + '/Maxon/App Manager/Maxon.exe'):
            self.step('maxon', 'fail'); raise Failed(T('The Maxon App was not installed. Was its installer cancelled?', 'A Maxon App nem települt fel. Megszakadt a telepítője?'))
        os.unlink(exe); self.step('maxon', 'ok')

    DID = {'page': ('winhttp.dll next to Maxon.exe, two drawing settings', 'winhttp.dll a Maxon.exe mellé, és két rajzolási beállítás'),
           'login': ('winhttp.dll next to Maxon\'s service, mxapp:// links', 'winhttp.dll a Maxon szolgáltatása mellé, mxapp:// linkek'),
           'pen': ('wintab32.dll from this Wine', 'wintab32.dll ebből a Wine-ból'),
           'files': ('zbfiledlg.dll in this bottle', 'zbfiledlg.dll ebbe a bottle-be'),
           'settings': ('Only ZBrush.exe reads them, the rest is done after ZBrush is installed', 'Csak a ZBrush.exe olvassa őket, a többi a ZBrush telepítése után jön'),
           'menu': ('"Maxon App" in the app menu', '„Maxon App” az alkalmazásmenüben'),
           'timeout': ('GNOME waits 20 s, for all programs', 'A GNOME 20 mp-et vár, minden programnál')}

    def copy_program(self):
        """What the menu entries start. The whole folder is replaced at once."""
        self.step('program', 'run'); src, dst = I.HERE, M.PROGRAM
        if os.path.realpath(src) != os.path.realpath(dst):
            for d in (dst + '.new', dst + '.old'): shutil.rmtree(d, ignore_errors=True)
            shutil.copytree(src, dst + '.new', ignore=shutil.ignore_patterns('__pycache__', '*.bak*'))
            if os.path.isdir(dst): os.rename(dst, dst + '.old')
            os.rename(dst + '.new', dst); shutil.rmtree(dst + '.old', ignore_errors=True)
        self.step('program', 'ok', dst.replace(os.path.expanduser('~'), '~', 1))

    def set_timeout(self):
        key = ['org.gnome.mutter', 'check-alive-timeout']; now = lambda: subprocess.run(['gsettings', 'get', *key], capture_output=True, text=True)
        if not shutil.which('gsettings') or now().returncode: return None                    # not GNOME
        subprocess.run(['gsettings', 'set', *key, '20000']); return now().stdout.strip().endswith('20000')

    def fixes(self, timeout):
        self.step('fix', 'run'); bad = []; more = [('menu', lambda: menu.add_app() or True)]
        if timeout: more.append(('timeout', self.set_timeout))
        for f in ('system.reg', 'user.reg'):
            if not os.path.exists(f'{M.PFX}/{f}.bak-maxon'): shutil.copy2(f'{M.PFX}/{f}', f'{M.PFX}/{f}.bak-maxon')
        for k, fix in M.BOTTLE_FIXES + tuple(more):
            self.step(k, 'run')
            try: good, text = fix(), T(*self.DID[k])
            except Exception as e: good, text = False, f'{type(e).__name__}: {e}'
            if good is None: self.step(k, 'skip', T('Not needed here', 'Itt nem kell')); continue
            self.step(k, 'ok' if good else 'warn', text); self.log(f'{k}: {"ok" if good else "MISSING"} ({text})')
            if not good: bad.append(k)
        if not timeout: self.step('timeout', 'skip', T('Left as it was', 'Maradt, ahogy volt'))
        self.step('fix', 'warn' if bad else 'ok'); return not bad

    def job_repair(self, timeout=False):
        """Puts everything back into the same bottle: no new installation, so Maxon sees the same computer."""
        M.use(WANT, M.RUNNER); self.refuse(); window.choose_language(S.HU)
        z = list(M.zbrushes()); self.start_work(T('Repairing…', 'Javítás…'), ['runner', 'program', 'fix'] + ['zbrush'] * bool(z))
        self.build_wine(); yml = M.PFX + '/bottle.yml'
        if I.read_yaml_value(yml, 'Runner') != M.RUNNER: I.set_yaml_value(yml, 'Runner', M.RUNNER); self.log('bottle.yml: Runner = ' + M.RUNNER)
        self.copy_program(); good = self.fixes(timeout)
        for f in z:
            self.step('zbrush', 'run', os.path.basename(f)); M.patch(f); menu.add_zbrush(f); menu.add_types(f)
            ok = M.fixed(f) and all(M.verify(f).values()); good = good and ok; self.log(f'{os.path.basename(f)}: {"ok" if ok else "MISSING"}')
        if z: self.step('zbrush', 'ok' if good else 'warn', ', '.join(os.path.basename(f) for f in z))
        self.tell('end', ok=good, title=T('Repaired', 'Kijavítva') if good else T('A fix is missing', 'Egy javítás hiányzik'), buttons=['start', 'access', 'close'],
                  text=T('Your license and settings were not touched.', 'A licencedhez és a beállításaidhoz nem nyúltam.'))

    def job_remove(self):
        M.use(WANT, M.RUNNER); self.refuse()
        self.tell('work', title=T('Removing…', 'Eltávolítás…'), steps=[('gone', T('Menu entries, icons and this program', 'Menüpontok, ikonok és ez a program'))])
        self.step('gone', 'run'); self.log('\n'.join(menu.remove_all())); shutil.rmtree(M.PROGRAM, ignore_errors=True); self.step('gone', 'ok')
        self.tell('end', ok=True, title=T('Removed', 'Eltávolítva'), buttons=['close'], text=T(
            f'The Maxon App and ZBrush are still in the bottle "{WANT}". To delete them too: first release the license in your Maxon account, then delete the bottle in Bottles.\n'
            'To get the menu entries back, open the setup again and click Repair.',
            f'A Maxon App és a ZBrush még ott van a(z) „{WANT}” bottle-ben. Ha azokat is törölnéd: előbb vedd le a licencet a Maxon-fiókodban, aztán töröld a bottle-t a Bottlesben.\n'
            'Ha vissza akarod kapni a menüpontokat, nyisd meg újra a telepítőt, és kattints a Javításra.'))

    def refuse(self):
        if self.programs(WANT): raise Failed(T('The Maxon App or ZBrush is running. Save your work, close them, and try again.', 'A Maxon App vagy a ZBrush éppen fut. Mentsd el a munkádat, zárd be őket, és próbáld újra.'))
        self.settle(WANT, 'runner')

    def job_install(self, timeout=False):
        if not self.exe or not os.path.exists(self.exe): raise Failed(T('Choose the installer of the Maxon App first.', 'Előbb válaszd ki a Maxon App telepítőjét.'))
        M.use(WANT, M.RUNNER); window.choose_language(S.HU)
        self.start_work(T('Installing the Maxon App…', 'A Maxon App telepítése…'), [s for s in self.STEP if s != 'zbrush'])
        self.build_wine(); self.make_bottle()
        tmp = M.PFX + '/drive_c/setup'; os.makedirs(tmp, exist_ok=True)
        self.step('web', 'run'); self.web(tmp); self.maxon(tmp); shutil.rmtree(tmp, ignore_errors=True)
        self.copy_program(); good = self.fixes(timeout); self.mark(True)
        self.tell('end', ok=good, title=T('The Maxon App is ready', 'Kész a Maxon App') if good else T('Ready, but a fix is missing', 'Kész, de egy javítás hiányzik'),
                  buttons=['start', 'access', 'close'], text=T(
            'What comes now:\n1. Start the Maxon App and sign in.\n2. Install ZBrush in it.\n3. A window opens by itself and puts the fixes on ZBrush.',
            'Most ez jön:\n1. Indítsd el a Maxon Appot, és jelentkezz be.\n2. Telepítsd benne a ZBrusht.\n3. Magától megnyílik egy ablak, és felteszi a javításokat a ZBrushra.'))

    def finished(self):
        try: return json.load(open(f'{M.PFX}/{MARK}'))['done']
        except (OSError, ValueError): return False

    def main(self):
        while True:
            m = self.events.get(); ev = m.pop('ev')
            if ev == 'close': break
            if ev == 'language': window.choose_language(bool(m['hu']))
            if ev == 'ready': self.show_logos()
            if ev in ('ready', 'recheck', 'language'):
                self.plan()
                if self.finished():
                    self.tell('end', ok=True, title=T('The Maxon App is already installed', 'A Maxon App már telepítve van'), buttons=['start', 'access', 'repair', 'remove', 'close'], text=T(
                        'Repair puts back whatever is missing, for example after a Bottles update. Your license stays.',
                        'A Javítás visszateszi, ami hiányzik, például egy Bottles-frissítés után. A licenced megmarad.'))
                else:
                    self.check()
                    if self.exe: self.pick(self.exe)              # the page was drawn again, also in the new language
            elif ev == 'pick': self.pick(m['exe'])
            elif ev in S.FOLDER_EVENTS: self.folder_event(ev, m)
            elif ev == 'site': subprocess.Popen(['xdg-open', SITE], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            elif ev in ('selinux', 'maps'): self.system(ev, m)
            elif ev in ('install', 'repair', 'remove'): self.job(getattr(self, 'job_' + ev), **m)
            elif ev == 'start':
                subprocess.Popen(['/usr/bin/python3', M.PROGRAM + '/maxon/maxon.py', 'app'], stdin=subprocess.DEVNULL, start_new_session=True,
                                 stdout=open(M.PFX + '/watch.log', 'a'), stderr=subprocess.STDOUT); break
        try: self.ui.stdin.close()
        except OSError: pass
        return 0

    def system(self, ev, m):
        """The two settings of the computer itself. Only after a click, and the system asks for the password."""
        if ev == 'selinux':
            subprocess.run(['pkexec', shutil.which('setsebool') or '/usr/sbin/setsebool', '-P', 'selinuxuser_execmod', '1'], stdin=subprocess.DEVNULL, capture_output=True)
        elif m.get('value') in [c[0] for c in S.MAPS_CHOICES]:
            v = m['value']; keep = f'echo "vm.max_map_count = {v}" > {S.MAPS_FILE}' if v != S.MAPS_CHOICES[0][0] else f'rm -f {S.MAPS_FILE}'
            subprocess.run(['pkexec', '/bin/sh', '-c', f'{keep} && sysctl -q -w vm.max_map_count={v}'], stdin=subprocess.DEVNULL, capture_output=True)
        self.check()


if __name__ == '__main__':
    lock = open(M.STATE + '/.setup.lock', 'w')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: S.message(T('The setup window is already open.', 'A telepítőablak már nyitva van.')); sys.exit(1)
    sys.modules['maxon'] = M
    sys.exit(Installer('setup').main() if S.bottles_flatpak() or S.install_bottles() else 1)
