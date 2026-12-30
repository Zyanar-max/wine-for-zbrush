"""The host side of the window (ui_maxon.py): the package's setup window with the Maxon App's pages."""
import os, queue, subprocess, threading
import maxon as M
import setup as S


LANG = M.STATE + '/language'                     # what the user chose in the setup window
try:
    if 'WFZ_LANG' not in os.environ:             # the first window of the package hands its language over
        with open(LANG) as f: S.HU = f.read().strip() == 'hu'
except OSError: pass


def choose_language(hu):
    S.HU = hu
    with open(LANG, 'w') as f: f.write('hu' if hu else 'en')


class Window(S.Setup):
    def __init__(self, mode):
        with open(M.wfz.HERE + '/files/setup_ui.py', encoding='utf-8') as f: base = f.read().split('\nCHANNEL = sys.stdin')[0]
        with open(M.HERE + '/ui_maxon.py', encoding='utf-8') as f: own = f.read()
        self.ui = subprocess.Popen(['flatpak', 'run', '--env=WFZ_LANG=' + ('hu' if S.HU else 'en'), '--env=WFM_MODE=' + mode,
                                    '--command=python3', S.APP, '-c', base + '\n\n' + own],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8')
        self.lock, self.events, self.bottle = threading.Lock(), queue.Queue(), None
        self.logfile = S.open_log()
        threading.Thread(target=self.read_ui, daemon=True).start()

    def show_logos(self, bottle=None):
        super().show_logos(bottle or (M.BOTTLE if next(M.zbrushes(), None) else None))
