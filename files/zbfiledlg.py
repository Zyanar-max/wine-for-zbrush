#!/usr/bin/python3
# Native (xdg-desktop-portal) file dialog helper for the zbfiledlg Wine shim.
# Result file: "OK\n<filter index>\n<path>\n..." or "CANCEL\n", written atomically.
import argparse, ctypes, os, re, sys, urllib.parse

OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv[:-1] else None

def finish(lines):
    if OUT:
        tmp = OUT + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        os.replace(tmp, OUT)
    sys.exit(0)

try:
    from gi.repository import Gio, GLib
except Exception as e:
    finish(['ERROR', repr(e)])

ap = argparse.ArgumentParser()
ap.add_argument('--mode', default='open')          # open | open-multi | save | folder
ap.add_argument('--title', default='')
ap.add_argument('--parent', default='')            # X11 window id (hex)
ap.add_argument('--folder', default='')
ap.add_argument('--name', default='')
ap.add_argument('--filter', action='append', default=[])   # "Name|*.a;*.b"
ap.add_argument('--filter-index', type=int, default=0)
ap.add_argument('--out', required=True)
try:
    a = ap.parse_args()
except SystemExit:
    finish(['ERROR', 'bad arguments'])

def focus_dialog(parent):
    """Gives the dialog the focus, like Alt+Tab does. ZBrush can still hold the mouse when the dialog opens (it
    opens on a button press); the dialog then stays grey and clicks don't reach it. When ZBrush loses the focus,
    Wine lets go of the mouse. Returns a function for GLib.timeout_add."""
    X, W, P = ctypes.CDLL('libX11.so.6'), ctypes.c_ulong, ctypes.c_void_p
    X.XOpenDisplay.restype, X.XOpenDisplay.argtypes = P, [ctypes.c_char_p]
    X.XDefaultRootWindow.restype, X.XDefaultRootWindow.argtypes = W, [P]
    X.XInternAtom.restype, X.XInternAtom.argtypes = W, [P, ctypes.c_char_p, ctypes.c_int]
    X.XGetTransientForHint.argtypes = [P, W, ctypes.POINTER(W)]
    X.XGetWindowProperty.argtypes = [P, W, W, ctypes.c_long, ctypes.c_long, ctypes.c_int, W, ctypes.POINTER(W),
                                     ctypes.POINTER(ctypes.c_int), ctypes.POINTER(W), ctypes.POINTER(W), ctypes.POINTER(P)]
    X.XSendEvent.argtypes = [P, W, ctypes.c_int, ctypes.c_long, P]
    X.XSync.argtypes, X.XFree.argtypes = [P, ctypes.c_int], [P]
    handler = ctypes.CFUNCTYPE(ctypes.c_int, P, P)(lambda _d, _e: 0)    # a window can vanish while we look at it
    X.XSetErrorHandler.argtypes = [P]
    X.XSetErrorHandler(ctypes.cast(handler, P))
    dpy = X.XOpenDisplay(None)
    if not dpy:
        return lambda: False
    root = X.XDefaultRootWindow(dpy)
    active, clients = (X.XInternAtom(dpy, n, 0) for n in (b'_NET_ACTIVE_WINDOW', b'_NET_CLIENT_LIST'))

    class Message(ctypes.Structure):
        _fields_ = [('type', ctypes.c_int), ('serial', W), ('send_event', ctypes.c_int), ('display', P), ('window', W),
                    ('message_type', W), ('format', ctypes.c_int), ('data', ctypes.c_long * 5), ('pad', ctypes.c_long * 24)]

    def windows(prop):
        kind, fmt, n, left, data = W(), ctypes.c_int(), W(), W(), P()
        if X.XGetWindowProperty(dpy, root, prop, 0, 4096, 0, 33, kind, fmt, n, left, data) or not data:    # 33 = XA_WINDOW
            return []
        out = list(ctypes.cast(data, ctypes.POINTER(W))[:n.value]) if fmt.value == 32 else []
        X.XFree(data)
        return out

    count = {'polls': 0, 'sent': 0, 'good': 0}

    def tick(_keep=handler):
        count['polls'] += 1
        for w in windows(clients):
            owner = W()
            if X.XGetTransientForHint(dpy, w, owner) and owner.value == parent:
                now = windows(active)
                if w in now:                    # keep looking for 2 s: ZBrush can take the focus back
                    count['good'] += 1
                    return count['good'] < 14
                if count['sent'] >= 8 or (count['good'] and now and now[0] not in (0, parent)):
                    return False                # don't fight with the user, who may have gone to another program
                m = Message(type=33, window=w, message_type=active, format=32)      # 33 = ClientMessage
                m.data[0] = 2                   # "asked for by the user", or GNOME may refuse
                X.XSendEvent(dpy, root, 0, (1 << 19) | (1 << 20), ctypes.byref(m))
                X.XSync(dpy, 0)
                count['sent'] += 1
                return True
        return count['polls'] < 100
    return tick

def patterns(spec):
    out = []
    for p in spec.split(';'):
        p = p.strip()
        if not p:
            continue
        for v in dict.fromkeys((p, p.lower(), p.upper())):
            out.append((0, v))
    return out

try:
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    token = 'zbfiledlg%d' % os.getpid()
    sender = bus.get_unique_name()[1:].replace('.', '_')
    req_path = '/org/freedesktop/portal/desktop/request/%s/%s' % (sender, token)

    filters = []
    for f in a.filter:
        name, _, spec = f.partition('|')
        pats = patterns(spec) or [(0, '*')]
        filters.append((name, pats))

    opts = {'handle_token': GLib.Variant('s', token), 'modal': GLib.Variant('b', True)}
    if filters and a.mode != 'folder':
        opts['filters'] = GLib.Variant('a(sa(us))', filters)
        idx = min(max(a.filter_index, 0), len(filters) - 1)
        opts['current_filter'] = GLib.Variant('(sa(us))', filters[idx])
    if a.folder and os.path.isdir(a.folder) and not a.folder.startswith('/run/'):
        opts['current_folder'] = GLib.Variant('ay', a.folder.encode() + b'\0')
    if a.mode == 'open-multi':
        opts['multiple'] = GLib.Variant('b', True)
    if a.mode == 'folder':
        opts['directory'] = GLib.Variant('b', True)
    if a.mode == 'save' and a.name:
        opts['current_name'] = GLib.Variant('s', a.name)

    def missing_extension(path, idx):
        """In a folder Bottles can't see, the portal only allows the exact name chosen in the dialog, under
        /run/.../doc. ZBrush adds .ztl to a name without it, and that file then stays hidden as .xdp-NAME.ztl-XXXX."""
        if a.mode != 'save' or not re.match(r'/run/(user/\d+|flatpak)/doc/', path) or not filters:
            return ''
        exts = [os.path.splitext(p)[1].lower() for _, p in filters[min(max(idx, 0), len(filters) - 1)][1]]
        every = [os.path.splitext(p)[1].lower().rstrip('*') for _, ps in filters for _, p in ps]
        have = os.path.splitext(path)[1].lower()
        if have and have in every:
            return ''
        return next((e for e in exts if len(e) > 1 and '*' not in e and '?' not in e), '')

    result = {}
    def ask(title):
        """Shows the dialog. Returns (filter index, paths), or None if it was cancelled."""
        ask.n += 1
        opts['handle_token'] = GLib.Variant('s', '%s_%d' % (token, ask.n))
        loop = GLib.MainLoop()

        def on_response(conn, sender_name, path, iface, signal, params):
            result['code'], result['data'] = params.unpack()
            loop.quit()
        sub = bus.signal_subscribe('org.freedesktop.portal.Desktop', 'org.freedesktop.portal.Request', 'Response',
                                   '%s_%d' % (req_path, ask.n), None, Gio.DBusSignalFlags.NO_MATCH_RULE, on_response)
        bus.call_sync('org.freedesktop.portal.Desktop', '/org/freedesktop/portal/desktop',
                      'org.freedesktop.portal.FileChooser', 'SaveFile' if a.mode == 'save' else 'OpenFile',
                      GLib.Variant('(ssa{sv})', ('x11:%s' % a.parent if a.parent else '', title, opts)), None,
                      Gio.DBusCallFlags.NONE, -1, None)
        if a.parent:
            try:
                GLib.timeout_add(150, focus_dialog(int(a.parent, 16)))
            except Exception:
                pass                            # the dialog works without this, it may just need an Alt+Tab
        loop.run()
        bus.signal_unsubscribe(sub)
        data = result['data']
        paths = [urllib.parse.unquote(urllib.parse.urlparse(u).path) for u in data.get('uris', [])]
        if result['code'] != 0 or not paths:
            return None
        cur = data.get('current_filter')
        names = [n for n, _ in filters]
        return (names.index(cur[0]) if cur and cur[0] in names else a.filter_index), paths
    ask.n = 0

    got = ask(a.title or ('Save' if a.mode == 'save' else 'Open'))
    while got and missing_extension(got[1][0], got[0]):
        name = os.path.basename(got[1][0]) + missing_extension(got[1][0], got[0])
        opts['current_name'] = GLib.Variant('s', name)
        got = ask(('Mentsd még egyszer, így: ' if os.environ.get('LANG', '').startswith('hu') else 'Save once more, as: ') + name)
    if not got:
        finish(['CANCEL'])
    idx, paths = got
    finish(['OK', str(idx)] + paths)
except SystemExit:
    raise
except Exception as e:
    finish(['ERROR', repr(e)])
