# The window of "Install Wine for ZBrush". Runs INSIDE the Bottles Flatpak, because that always has
# GTK 4 + libadwaita, on every distro. It only draws and asks; setup.py on the host does the work.
# setup.py -> stdin: one JSON object per line. stdout -> setup.py: one JSON object per line.
import base64, json, os, sys, threading
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gio, GLib, Gtk

HU = os.environ.get('WFZ_LANG', os.environ.get('LANG', '')).lower().startswith('hu')


def T(en, hu):
    return hu if HU else en


def send(**kw):
    try:
        sys.stdout.write(json.dumps(kw) + '\n')
        sys.stdout.flush()
    except OSError:
        os._exit(0)


ICONS = {'ok': 'object-select-symbolic', 'warn': 'dialog-warning-symbolic', 'fail': 'dialog-error-symbolic',
         'todo': 'content-loading-symbolic', 'skip': 'list-remove-symbolic'}


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title='Wine for ZBrush', default_width=640, default_height=860)
        self.busy = False
        self.steps = {}
        view = Adw.ToolbarView()
        bar = Adw.HeaderBar()
        self.lang = Gtk.Box(valign=Gtk.Align.CENTER)
        self.lang.add_css_class('linked')
        en, hu = Gtk.ToggleButton(label='English'), Gtk.ToggleButton(label='Magyar')
        hu.set_group(en)
        (hu if HU else en).set_active(True)
        hu.connect('toggled', self.set_language)
        self.lang.append(en)
        self.lang.append(hu)
        bar.pack_start(self.lang)
        view.add_top_bar(bar)
        self.folders_known = False
        self.logos = Gtk.Box(spacing=20, halign=Gtk.Align.CENTER, margin_top=12)
        self.page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.page.append(self.logos)
        self.build_pages()
        view.set_content(self.page)
        self.set_content(view)
        self.connect('close-request', self.on_close)

    def build_pages(self):
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT, vexpand=True)
        self.stack.add_named(self.page_start(), 'start')
        self.stack.add_named(self.page_work(), 'work')
        self.stack.add_named(self.page_end(), 'end')
        # the language can only be changed on the first page
        self.stack.connect('notify::visible-child-name', lambda s, _p: self.lang.set_visible(
            s.get_visible_child_name() == 'start'))
        self.page.append(self.stack)

    def set_language(self, hu_button):
        global HU
        HU = hu_button.get_active()
        wait, folders = self.timeout.get_active(), self.folders.get_active()
        self.page.remove(self.stack)
        self.build_pages()
        self.timeout.set_active(wait)
        self.folders.set_active(folders)
        send(ev='language', hu=HU)              # setup.py answers with the checks in this language

    # ---- pages
    def scrolled(self, child):
        clamp = Adw.Clamp(maximum_size=560, child=child, margin_top=18, margin_bottom=24, margin_start=12,
                          margin_end=12)
        return Gtk.ScrolledWindow(child=clamp, hscrollbar_policy=Gtk.PolicyType.NEVER)

    def page_start(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        title = Gtk.Label(label=T('ZBrush on Linux', 'ZBrush Linuxon'))
        title.add_css_class('title-1')
        box.append(title)
        box.append(Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, label=T(
            'Sets up ZBrush in Bottles with the pen pressure, canvas and dialog fixes.',
            'Beállítja a ZBrusht a Bottlesben, a tollnyomás, a vászon és az ablakok javításaival.')))
        self.checks = Adw.PreferencesGroup(title=T('This computer', 'Ez a gép'))
        again = Gtk.Button(icon_name='view-refresh-symbolic', valign=Gtk.Align.CENTER,
                           tooltip_text=T('Check again', 'Újraellenőrzés'))
        again.add_css_class('flat')
        again.connect('clicked', lambda *_: send(ev='recheck'))
        self.checks.set_header_suffix(again)
        box.append(self.checks)
        self.check_rows = []

        self.found = Adw.PreferencesGroup(title=T('ZBrush already in Bottles', 'ZBrush, ami már a Bottlesben van'))
        box.append(self.found)
        self.found_rows = []

        new = Adw.PreferencesGroup(title=T('New ZBrush', 'Új ZBrush'))
        self.pick = Adw.ActionRow(title=T('Install from the Windows installer', 'Telepítés a windowsos telepítőből'),
                                  subtitle=T('Choose the ZBrush installer (.exe) you got from Maxon',
                                             'Válaszd ki a Maxontól kapott ZBrush telepítőt (.exe)'))
        self.pick_btn = Gtk.Button(label=T('Choose…', 'Kiválasztás…'), valign=Gtk.Align.CENTER)
        self.pick_btn.add_css_class('suggested-action')
        self.pick_btn.connect('clicked', self.choose)
        self.pick.add_suffix(self.pick_btn)
        new.add(self.pick)
        box.append(new)

        opts = Adw.PreferencesGroup()
        self.timeout = Adw.SwitchRow(title=T('Wait longer before "not responding"', 'Később jöjjön a „nem válaszol” ablak'),
                                     subtitle=T('GNOME waits 20 s instead of 5 s, for all programs',
                                                'A GNOME 5 helyett 20 mp-et vár, minden programnál'))
        self.timeout.set_active(True)
        opts.add(self.timeout)
        self.folders = Adw.SwitchRow(visible=False, title=T('Use my own folders', 'A saját mappáim használata'), subtitle=T(
            'ZBrush can open and save in Desktop, Documents, Downloads and Pictures. Every program in Bottles can use them then.',
            'A ZBrush megnyithat és menthet az Asztal, Dokumentumok, Letöltések és Képek mappában. Ezeket utána a Bottles minden programja eléri.'))
        opts.add(self.folders)
        box.append(opts)
        return self.scrolled(box)

    def page_work(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self.work_title = Gtk.Label(label=T('Installing…', 'Telepítés…'))
        self.work_title.add_css_class('title-1')
        box.append(self.work_title)
        self.step_box = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.step_box.add_css_class('boxed-list')
        box.append(self.step_box)
        self.log = Gtk.TextView(editable=False, monospace=True, cursor_visible=False, wrap_mode=Gtk.WrapMode.WORD_CHAR)
        sw = Gtk.ScrolledWindow(child=self.log, min_content_height=200)
        box.append(Gtk.Expander(label=T('Details', 'Részletek'), child=sw))
        return self.scrolled(box)

    def page_end(self):
        self.status = Adw.StatusPage()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, halign=Gtk.Align.CENTER)
        self.end_btns = []
        for ev, label in (('start', T('Start ZBrush', 'ZBrush indítása')),
                          ('folder', T('Open ZBrush\'s folder', 'A ZBrush mappájának megnyitása')),
                          ('back', T('Back', 'Vissza')), ('close', T('Close', 'Bezárás'))):
            b = Gtk.Button(label=label)
            b.add_css_class('pill')
            if ev == 'start':
                b.add_css_class('suggested-action')
            b.connect('clicked', self.on_end, ev)
            box.append(b)
            self.end_btns.append((ev, b))
        self.end_log = Gtk.TextView(editable=False, monospace=True, cursor_visible=False,
                                    wrap_mode=Gtk.WrapMode.WORD_CHAR)
        self.end_details = Gtk.Expander(label=T('Details', 'Részletek'), child=Gtk.ScrolledWindow(
            child=self.end_log, min_content_height=180, min_content_width=480))
        self.end_fixes = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, width_request=480, margin_top=12)
        self.end_fixes.add_css_class('boxed-list')
        box.append(self.end_fixes)
        box.append(self.end_details)
        self.status.set_child(box)
        return self.status

    # ---- user actions
    def choose(self, *_):
        flt = Gtk.FileFilter(name=T('Windows programs (.exe)', 'Windows-programok (.exe)'))
        flt.add_suffix('exe')
        store = Gio.ListStore.new(Gtk.FileFilter)
        store.append(flt)
        dlg = Gtk.FileDialog(title=T('Choose the ZBrush installer', 'Válaszd ki a ZBrush telepítőt'), filters=store)

        def chosen(d, res):
            try:
                f = d.open_finish(res)
            except GLib.Error:
                return                          # cancelled
            send(ev='install', exe=f.get_path(), timeout=self.timeout.get_active(), folders=self.folders.get_visible() and self.folders.get_active())
        dlg.open(self, None, chosen)

    def on_end(self, _b, ev):
        if ev == 'close':
            self.close()
        elif ev == 'back':
            self.stack.set_visible_child_name('start')
            send(ev='recheck')
        else:
            send(ev=ev)

    def confirm_uninstall(self, bottle):
        d = Adw.AlertDialog(heading=T('Remove the fixes?', 'Eltávolítsam a javításokat?'), body=T(
            f'ZBrush and your files in the bottle "{bottle}" stay. Only the fixes, the menu entry and the icons are removed.',
            f'A ZBrush és a fájljaid a(z) „{bottle}” bottle-ben megmaradnak. Csak a javítások, a menüpont és az ikonok kerülnek le.'))
        d.add_response('no', T('Cancel', 'Mégse'))
        d.add_response('yes', T('Remove', 'Eltávolítás'))
        d.set_response_appearance('yes', Adw.ResponseAppearance.DESTRUCTIVE)
        d.connect('response', lambda _d, r: r == 'yes' and send(ev='uninstall', bottle=bottle))
        d.present(self)

    def on_close(self, *_):
        if not self.busy:
            send(ev='close')
            return False
        d = Adw.AlertDialog(heading=T('Still working', 'Még dolgozom'), body=T(
            'Please wait until it is finished, or the setup stays half done.',
            'Várd meg, amíg kész, különben félbemarad a telepítés.'))
        d.add_response('ok', 'OK')
        d.present(self)
        return True

    # ---- messages from setup.py
    def on_msg(self, m):
        getattr(self, 'do_' + m.pop('cmd'))(**m)
        return False

    def do_logos(self, images):
        """images: [(name, base64 PNG)], shown at the top of every page."""
        while self.logos.get_first_child():
            self.logos.remove(self.logos.get_first_child())
        for name, data in images:
            tex = Gdk.Texture.new_from_bytes(GLib.Bytes.new(base64.b64decode(data)))
            img = Gtk.Image(paintable=tex, pixel_size=72, tooltip_text=name)
            img.update_property([Gtk.AccessibleProperty.LABEL], [name])
            self.logos.append(img)

    def do_checks(self, items, bottles, ready, removable, folders):
        self.busy = False
        self.folders.set_visible(folders['show'])
        if not self.folders_known:              # later checks don't undo what the user chose
            self.folders_known = True
            self.folders.set_active(folders['on'])
        for r in self.check_rows:
            self.checks.remove(r)
        self.check_rows = []
        for it in items:
            row = Adw.ActionRow(title=it['title'], subtitle=it.get('detail', ''), use_markup=False,
                                subtitle_selectable=True)
            img = Gtk.Image(icon_name=ICONS[it['state']])
            css = {'ok': 'success', 'warn': 'warning', 'fail': 'error'}.get(it['state'])
            if css:
                img.add_css_class(css)
            row.add_prefix(img)
            if it.get('choices'):
                values = [c[0] for c in it['choices']]
                pick = Gtk.DropDown.new_from_strings([c[1] for c in it['choices']])
                pick.set_valign(Gtk.Align.CENTER)
                pick.set_selected(values.index(it['suggested']))
                b = Gtk.Button(label=T('Set…', 'Beállítás…'), valign=Gtk.Align.CENTER)
                if it['state'] != 'ok':
                    b.add_css_class('suggested-action')

                def changed(d, _p, b=b, values=values, now=it['current']):
                    b.set_sensitive(values[d.get_selected()] != now)
                pick.connect('notify::selected', changed)
                changed(pick, None)
                b.connect('clicked', lambda b, a=it['action'], d=pick, v=values: self.fix_check(b, a, value=v[d.get_selected()]))
                both = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, valign=Gtk.Align.CENTER,
                               margin_top=6, margin_bottom=6)
                both.append(pick)
                both.append(b)
                row.add_suffix(both)
            elif it.get('action'):
                b = Gtk.Button(label=T('Allow…', 'Engedélyezés…'), valign=Gtk.Align.CENTER)
                b.add_css_class('suggested-action')
                b.connect('clicked', self.fix_check, it['action'])
                row.add_suffix(b)
            elif it.get('command'):
                b = Gtk.Button(label=T('Copy command', 'Parancs másolása'), valign=Gtk.Align.CENTER)
                b.connect('clicked', self.copy, it['command'])
                row.add_suffix(b)
            self.checks.add(row)
            self.check_rows.append(row)
        for r in self.found_rows:
            self.found.remove(r)
        self.found_rows = []
        for b in bottles:
            row = Adw.ActionRow(title=b['name'], subtitle=b['program'], use_markup=False)
            if b['fixed']:
                rm = Gtk.Button(icon_name='user-trash-symbolic', valign=Gtk.Align.CENTER,
                                tooltip_text=T('Remove the fixes', 'Javítások eltávolítása'))
                rm.add_css_class('flat')
                rm.set_sensitive(removable)
                rm.connect('clicked', lambda _b, n=b['name']: self.confirm_uninstall(n))
                row.add_suffix(rm)
            go = Gtk.Button(label=T('Repair', 'Javítás') if b['fixed'] else T('Apply fixes', 'Javítások telepítése'),
                            valign=Gtk.Align.CENTER, sensitive=ready)
            go.connect('clicked', lambda _b, n=b['name']: send(ev='fix', bottle=n, timeout=self.timeout.get_active(), folders=self.folders.get_visible() and self.folders.get_active()))
            row.add_suffix(go)
            self.found.add(row)
            self.found_rows.append(row)
        self.found.set_visible(bool(bottles))
        self.pick_btn.set_sensitive(ready)

    def fix_check(self, btn, action, **more):
        btn.set_sensitive(False)                # it can take half a minute; the checks come again after it
        btn.set_label(T('Please wait…', 'Egy kis türelmet…'))
        send(ev=action, **more)

    def copy(self, btn, text):
        Gdk.Display.get_default().get_clipboard().set(text)
        btn.set_label(T('Copied', 'Kimásolva'))

    def step_row(self, sid, text, sub=False, expander=False):
        row = (Adw.ExpanderRow if expander else Adw.ActionRow)(title=text, use_markup=False)
        icon = Gtk.Image(icon_name=ICONS['todo'], margin_start=18 if sub else 0)
        icon.add_css_class('dim-label')
        row.add_prefix(icon)
        spin = Gtk.Spinner(visible=False)
        row.add_suffix(spin)
        self.steps.setdefault(sid, []).append((row, icon, spin))
        return row

    def do_work(self, title, steps, fixes=()):
        self.busy = True
        self.work_title.set_label(title)
        self.step_box.remove_all()
        self.steps = {}
        for sid, text in steps:
            has_list = sid == 'fix' and bool(fixes)
            row = self.step_row(sid, text, expander=has_list)
            self.step_box.append(row)
            if has_list:
                for fid, ftext in fixes:
                    row.add_row(self.step_row(fid, ftext, sub=True))
        self.end_fixes.remove_all()             # the same list stays on the last page
        self.end_fixes.set_visible(False)
        for fid, ftext in fixes:
            self.end_fixes.append(self.step_row(fid, ftext))
        for v in (self.log, self.end_log):
            v.get_buffer().set_text('')
        self.stack.set_visible_child_name('work')

    def do_step(self, id, state, detail=''):
        for row, icon, spin in self.steps[id]:
            row.set_subtitle(detail)
            spin.set_visible(state == 'run')
            spin.set_spinning(state == 'run')
            if state in ICONS:
                icon.set_from_icon_name(ICONS[state])
                icon.remove_css_class('dim-label')
                icon.add_css_class({'ok': 'success', 'warn': 'warning', 'fail': 'error', 'skip': 'dim-label'}[state])
            if id == 'fix' and state == 'run' and isinstance(row, Adw.ExpanderRow):
                row.set_expanded(True)
        if id == 'fix' and state == 'run':
            self.end_fixes.set_visible(self.end_fixes.get_first_child() is not None)

    def do_log(self, text):
        for v in (self.log, self.end_log):
            b = v.get_buffer()
            b.insert(b.get_end_iter(), text + '\n')

    def do_end(self, ok, title, text, buttons):
        self.busy = False
        self.status.set_icon_name('object-select-symbolic' if ok else 'dialog-error-symbolic')
        self.status.set_title(title)
        self.status.set_description(GLib.markup_escape_text(text))
        for ev, b in self.end_btns:
            b.set_visible(ev in buttons)
        self.end_details.set_expanded(not ok)
        self.stack.set_visible_child_name('end')
        self.present()


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id='com.usebottles.bottles.WineForZBrush', flags=Gio.ApplicationFlags.NON_UNIQUE)

    def do_activate(self):
        self.win = Window(self)
        self.win.present()
        threading.Thread(target=self.reader, daemon=True).start()
        send(ev='ready')

    def reader(self):
        for line in CHANNEL:
            if line.strip():
                # before drawing: on a slow computer the spinners would hold the messages up for ever
                GLib.idle_add(self.win.on_msg, json.loads(line), priority=GLib.PRIORITY_DEFAULT)
        GLib.idle_add(self.quit, priority=GLib.PRIORITY_DEFAULT)    # setup.py is gone


CHANNEL = sys.stdin
if __name__ == '__main__':
    GLib.set_prgname('com.usebottles.bottles.WineForZBrush')
    App().run([])
