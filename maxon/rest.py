"""While ZBrush runs, the Maxon App's window rests: it is minimised a few seconds after you left it, and a hidden
page draws nothing. A click on it brings it back as usual. Nothing is stopped: the license is handled by a separate
background service ("Red Giant Service"), which is never touched. Nothing happens during a ZBrush installation."""
import ctypes as C, os, time
import maxon as M
AWAY = 8                                # seconds without focus


class X11:
    def __init__(self):
        x = self.x = C.CDLL('libX11.so.6'); P, W, L, I = C.c_void_p, C.c_ulong, C.c_long, C.c_int
        for f, res, *args in (('XOpenDisplay', P, C.c_char_p), ('XDefaultRootWindow', W, P), ('XInternAtom', W, P, C.c_char_p, I),
                              ('XIconifyWindow', I, P, W, I), ('XSync', I, P, I), ('XFree', I, P), ('XSetErrorHandler', P, P),
                              ('XGetWindowProperty', I, P, W, W, L, L, I, W, P, P, P, P, P)):
            getattr(x, f).restype = res; getattr(x, f).argtypes = args
        self.d = x.XOpenDisplay(None)
        if not self.d: raise OSError('no X11 display')
        self.quiet = C.CFUNCTYPE(I, P, P)(lambda *_: 0); x.XSetErrorHandler(self.quiet)     # a window may vanish any time
        self.root = x.XDefaultRootWindow(self.d)

    def prop(self, w, name):
        """A window property: list of numbers, or bytes for text."""
        t, f, n, more, p = C.c_ulong(), C.c_int(), C.c_ulong(), C.c_ulong(), C.c_void_p()
        if self.x.XGetWindowProperty(self.d, w, self.x.XInternAtom(self.d, name, 0), 0, 4096, 0, 0, *map(C.byref, (t, f, n, more, p))) or not p.value:
            return []
        r = C.string_at(p, n.value) if f.value == 8 else list((C.c_ulong * n.value).from_address(p.value)) if f.value == 32 else []
        self.x.XFree(p); return r

    def find(self, title):
        for w in self.prop(self.root, b'_NET_CLIENT_LIST'):
            if bytes(self.prop(w, b'_NET_WM_NAME') or b'').startswith(title): return w

    def active(self): return (self.prop(self.root, b'_NET_ACTIVE_WINDOW') or [0])[0]
    def minimised(self, w): return (self.prop(w, b'WM_STATE') or [0])[0] == 3
    def minimise(self, w): self.x.XIconifyWindow(self.d, w, 0); self.x.XSync(self.d, 0)


class Rest:
    def __init__(self): self.x, self.left = X11(), None

    def tick(self, installing):
        w = not installing and M.running('ZBrush.exe') and self.x.find(b'Maxon App')
        if not w or self.x.minimised(w) or self.x.active() == w: self.left = None; return
        self.left = self.left or time.monotonic()
        if time.monotonic() - self.left >= AWAY:
            self.x.minimise(w); self.left = None; M.log('ZBrush is running: the Maxon App rests until you click on it')
