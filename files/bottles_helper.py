# Runs INSIDE the Bottles Flatpak (python3 - ACTION ARGS < this file) and does what bottles-cli has no
# command for, with Bottles' own code: installing a runner and installing a dependency.
# Prints one JSON object per line, after MARK: {"frac": 0.4} while downloading, {"ok": true/false, "msg": ...} at the end.
import json, os, sys, time

OUT = os.dup(1)
MARK = '@@WFZ '                               # setup.py looks for this
os.dup2(2, 1)                                   # Bottles logs to stdout: keep our channel clean


def emit(**kw):
    # Bottles draws its progress bar without line ends: start a new line, and send all of it in one write
    os.write(OUT, ('\n' + MARK + json.dumps(kw) + '\n').encode())


def main(action, *args):
    sys.path.insert(1, '/app/share/bottles')
    import gi
    gi.require_version('Gtk', '4.0')
    from gi.repository import Gio
    from bottles.backend.managers.manager import Manager
    from bottles.backend.state import EventManager, Events
    from bottles.frontend.params import APP_ID

    m = Manager(g_settings=Gio.Settings.new(APP_ID), is_cli=True)
    m.checks(install_latest=False, first_run=True)
    for e in (Events.ComponentsOrganizing, Events.DependenciesOrganizing):
        EventManager.wait(e)

    last = [0.0]

    def progress(received_size=0, total_size=0, status=None, *a, **k):
        if total_size and time.time() - last[0] > 0.3:
            last[0] = time.time()
            emit(frac=min(1.0, received_size / total_size))

    if action in ('runner', 'dxvk'):
        name = args[0]
        there = lambda: name in getattr(m, {'runner': 'runners_available', 'dxvk': 'dxvk_available'}[action])
        if not there() or 'again' in args:
            r = m.component_manager.install(action, name, func=progress)
            if not r.ok:
                return emit(ok=False, msg=str(r.message or 'download failed'))
        return emit(ok=there(), msg='')

    if action == 'dependency':
        bottle, name = args
        m.check_bottles()
        config = m.local_bottles.get(bottle)
        if not config:
            return emit(ok=False, msg=f'bottle {bottle} not found')
        if name in config.Installed_Dependencies:
            return emit(ok=True, msg='already installed')
        manifest = m.supported_dependencies.get(name)
        if not manifest:
            return emit(ok=False, msg=f'{name} is not in the Bottles catalog (no internet?)')
        r = m.dependency_manager.install(config, [name, manifest])
        return emit(ok=bool(r.status), msg=str(getattr(r, 'message', '') or ''))

    emit(ok=False, msg='unknown action ' + action)


try:
    main(*sys.argv[1:])
except Exception as e:                          # Bottles' internals can change between versions
    emit(ok=False, msg=f'{type(e).__name__}: {e}')
os._exit(0)                                     # don't wait for Bottles' background threads
