#!/usr/bin/python3
# GNOME (libadwaita) message box for the Toolbag comdlg32 proxy.
# Called with the Windows MessageBox caption, text, button set and icon; writes the chosen
# Windows result id (IDYES = 6, ...) to the --out file, atomically. Exit without writing = failure,
# and the proxy then shows Wine's own message box.
import argparse, ctypes, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('--title', default='')
ap.add_argument('--text', default='')
ap.add_argument('--buttons', type=int, default=0)    # MB_OK = 0 ... MB_CANCELTRYCONTINUE = 6
ap.add_argument('--icon', type=int, default=0)       # MB_ICONERROR 0x10, QUESTION 0x20, WARNING 0x30, INFO 0x40
ap.add_argument('--default', type=int, default=0)    # 0-based default button
ap.add_argument('--parent', default='')              # X11 window id of the owner (hex)
ap.add_argument('--out', required=True)
a = ap.parse_args()
open(a.out + '.started', 'w').close()

def fail():
    # result 0 = "could not show it": the proxy then shows Wine's message box
    tmp = a.out + '.tmp'
    with open(tmp, 'w') as f:
        f.write('0\n')
    os.replace(tmp, a.out)
    sys.exit(0)

try:
    import gi
    gi.require_version('Gtk', '4.0')
    gi.require_version('Adw', '1')
    from gi.repository import Adw, Gtk
    if not Gtk.init_check():
        fail()
except Exception:
    fail()
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

IDOK, IDCANCEL, IDABORT, IDRETRY, IDIGNORE, IDYES, IDNO, IDTRYAGAIN, IDCONTINUE = 1, 2, 3, 4, 5, 6, 7, 10, 11
SETS = {
    0: [('_OK', IDOK)],
    1: [('_OK', IDOK), ('_Cancel', IDCANCEL)],
    2: [('_Abort', IDABORT), ('_Retry', IDRETRY), ('_Ignore', IDIGNORE)],
    3: [('_Yes', IDYES), ('_No', IDNO), ('_Cancel', IDCANCEL)],
    4: [('_Yes', IDYES), ('_No', IDNO)],
    5: [('_Retry', IDRETRY), ('_Cancel', IDCANCEL)],
    6: [('_Cancel', IDCANCEL), ('_Try Again', IDTRYAGAIN), ('_Continue', IDCONTINUE)],
}
if a.buttons not in SETS:
    fail()
buttons = SETS[a.buttons]

def finish(result):
    tmp = a.out + '.tmp'
    with open(tmp, 'w') as f:
        f.write('%d\n' % result)
    os.replace(tmp, a.out)
    app.quit()

def set_transient(win):
    """Ties the dialog to the Toolbag window, so GNOME keeps it on top of it and centers it."""
    if not a.parent:
        return
    try:
        gi.require_version('GdkX11', '4.0')
        from gi.repository import GdkX11
        surface = win.get_surface()
        if not isinstance(surface, GdkX11.X11Surface):
            return
        # Use GTK's own X connection, so the hints reach GNOME before the window is mapped
        # and it is placed (attached and centered) over Toolbag from the start.
        get_ptr = ctypes.pythonapi.PyCapsule_GetPointer
        get_ptr.restype = ctypes.c_void_p
        get_ptr.argtypes = [ctypes.py_object, ctypes.c_char_p]
        gtk = ctypes.CDLL('libgtk-4.so.1')
        gtk.gdk_x11_display_get_xdisplay.restype = ctypes.c_void_p
        gtk.gdk_x11_display_get_xdisplay.argtypes = [ctypes.c_void_p]
        dpy = gtk.gdk_x11_display_get_xdisplay(get_ptr(surface.get_display().__gpointer__, None))
        if not dpy:
            return
        x11 = ctypes.CDLL('libX11.so.6')
        x11.XSetTransientForHint.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
        x11.XInternAtom.restype = ctypes.c_ulong
        x11.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        x11.XChangeProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong,
                                        ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
        xid = surface.get_xid()
        x11.XSetTransientForHint(dpy, xid, int(a.parent, 16))
        dialog = ctypes.c_ulong(x11.XInternAtom(dpy, b'_NET_WM_WINDOW_TYPE_DIALOG', 0))
        x11.XChangeProperty(dpy, xid, x11.XInternAtom(dpy, b'_NET_WM_WINDOW_TYPE', 0), 4,  # XA_ATOM
                            32, 0, ctypes.byref(dialog), 1)                                   # PropModeReplace
    except Exception:
        pass

def activate(app):
    dlg = Adw.MessageDialog(heading=a.title or None, body=a.text)
    dlg.set_application(app)
    dlg.set_title(a.title)
    dlg.set_modal(True)
    for label, rid in buttons:
        dlg.add_response(str(rid), label)
    ids = [rid for _, rid in buttons]
    default = ids[min(max(a.default, 0), len(ids) - 1)]
    dlg.set_default_response(str(default))
    # Esc / closing the window: like Windows, only where a Cancel (or a lone OK) exists
    if IDCANCEL in ids:
        dlg.set_close_response(str(IDCANCEL))
    elif ids == [IDOK]:
        dlg.set_close_response(str(IDOK))
    else:
        dlg.set_close_response('none')
    if default in (IDYES, IDOK, IDRETRY, IDCONTINUE, IDTRYAGAIN) and len(ids) > 1:
        dlg.set_response_appearance(str(default), Adw.ResponseAppearance.SUGGESTED)

    def on_response(d, response):
        if response == 'none':
            return
        finish(int(response))
    dlg.connect('response', on_response)
    dlg.connect('realize', lambda w: set_transient(w))
    dlg.present()

try:
    app = Adw.Application(application_id=None)
    app.connect('activate', activate)
    app.run([])
except Exception:
    fail()
if not os.path.exists(a.out):
    fail()
