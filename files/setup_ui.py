# The window of "Install Wine for ZBrush". Runs INSIDE the Bottles Flatpak, because that always has
# GTK 4 + libadwaita, on every distro. It only draws and asks; setup.py on the host does the work.
# setup.py -> stdin: one JSON object per line. stdout -> setup.py: one JSON object per line.
import base64, json, os, sys, threading, time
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


FOLLOW = bool(os.environ.get('WFZ_FOLLOW'))      # only shows another program's work: starts with that page

ICONS = {'ok': 'object-select-symbolic', 'warn': 'dialog-warning-symbolic', 'fail': 'dialog-error-symbolic',
         'todo': 'content-loading-symbolic', 'skip': 'list-remove-symbolic'}


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title='Wine for ZBrush', default_width=640, default_height=720 if FOLLOW else 860)
        self.busy = False
        self.steps = {}
        self.frac, self.since = None, 0
        GLib.timeout_add(150, self.tick)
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
        self.rows, self.want, self.came_from = [], {}, 'start'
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
        self.stack.add_named(self.page_folders(), 'folders')
        # the language can only be changed on the first page
        self.stack.connect('notify::visible-child-name', lambda s, _p: self.lang.set_visible(
            s.get_visible_child_name() == 'start'))
        if FOLLOW:
            self.stack.set_visible_child_name('work')
        self.page.append(self.stack)

    def set_language(self, hu_button):
        global HU
        HU = hu_button.get_active()
        wait = self.timeout.get_active()
        self.page.remove(self.stack)
        self.build_pages()
        self.timeout.set_active(wait)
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
        self.maxon = Adw.ActionRow(title=T('With the Maxon App', 'A Maxon Appal'), subtitle=T(
            'You sign in there and install ZBrush from it, like on Windows', 'Bejelentkezel, és onnan telepíted a ZBrusht, mint Windowson'))
        self.maxon_btn = Gtk.Button(label=T('Continue…', 'Tovább…'), valign=Gtk.Align.CENTER)
        self.maxon_btn.add_css_class('suggested-action')
        self.maxon_btn.connect('clicked', lambda *_: send(ev='maxon'))
        self.maxon.add_suffix(self.maxon_btn)
        new.add(self.maxon)
        self.pick = Adw.ActionRow(title=T('With ZBrush\'s own installer', 'A ZBrush saját telepítőjével'),
                                  subtitle=T('Choose the ZBrush installer (.exe) you got from Maxon',
                                             'Válaszd ki a Maxontól kapott ZBrush telepítőt (.exe)'))
        self.pick_btn = Gtk.Button(label=T('Choose…', 'Kiválasztás…'), valign=Gtk.Align.CENTER)
        self.pick_btn.add_css_class('suggested-action')
        self.pick_btn.connect('clicked', self.choose)
        self.pick.add_suffix(self.pick_btn)
        new.add(self.pick)
        box.append(new)

        opts = self.opts = Adw.PreferencesGroup()
        self.timeout = Adw.SwitchRow(title=T('Wait longer before "not responding"', 'Később jöjjön a „nem válaszol” ablak'),
                                     subtitle=T('GNOME waits 20 s instead of 5 s, for all programs',
                                                'A GNOME 5 helyett 20 mp-et vár, minden programnál'))
        self.timeout.set_active(True)
        opts.add(self.timeout)
        self.access = Adw.ActionRow(title=T('Folders ZBrush can use', 'Mappák, amiket a ZBrush elérhet'), use_markup=False)
        b = Gtk.Button(label=T('Choose…', 'Kiválasztás…'), valign=Gtk.Align.CENTER)
        b.connect('clicked', self.show_folders)
        self.access.add_suffix(b)
        opts.add(self.access)
        box.append(opts)
        return self.scrolled(box)

    def page_folders(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        title = Gtk.Label(label=T('Folders ZBrush can use', 'Mappák, amiket a ZBrush elérhet'), wrap=True, justify=Gtk.Justification.CENTER)
        title.add_css_class('title-1')
        box.append(title)
        box.append(Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, label=T(
            'What is on can be read, changed and deleted by ZBrush and by every other program in Bottles. '
            'Everything else stays closed to them. Network drives (NAS) can\'t be added.',
            'Ami be van kapcsolva, azt a ZBrush és a Bottles összes többi programja olvashatja, módosíthatja és törölheti. '
            'Minden más zárva marad előttük. Hálózati meghajtót (NAS) nem lehet hozzáadni.')))
        self.folder_group = Adw.PreferencesGroup()
        self.folder_rows = []
        box.append(self.folder_group)
        self.add_btn = Gtk.Button(label=T('Add a folder…', 'Mappa hozzáadása…'), halign=Gtk.Align.CENTER)
        self.add_btn.connect('clicked', self.add_folder)
        box.append(self.add_btn)
        self.folder_note = Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, visible=False)
        box.append(self.folder_note)
        self.save_btn = Gtk.Button(label=T('Save', 'Mentés'))
        self.save_btn.add_css_class('suggested-action')
        self.save_btn.connect('clicked', self.save_folders)
        self.back_btn = Gtk.Button()
        self.back_btn.connect('clicked', lambda *_: self.stack.set_visible_child_name(self.came_from))
        both = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        for b in (self.back_btn, self.save_btn):
            b.add_css_class('pill')
            both.append(b)
        box.append(both)
        small = Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, label=T(
            'In ZBrush\'s Open and Save windows you can still pick a file anywhere: ZBrush gets only that one file.',
            'A ZBrush Megnyitás és Mentés ablakában továbbra is bárhonnan választhatsz fájlt: a ZBrush csak azt az egyet kapja meg.'))
        small.add_css_class('dim-label')
        box.append(small)
        return self.scrolled(box)

    def page_work(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        self.work_title = Gtk.Label(label=T('Installing…', 'Telepítés…'))
        self.work_title.add_css_class('title-1')
        box.append(self.work_title)
        self.bar = Gtk.ProgressBar(pulse_step=0.06)
        self.elapsed = Gtk.Label()
        for c in ('dim-label', 'numeric'):
            self.elapsed.add_css_class(c)
        live = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        live.append(self.bar)
        live.append(self.elapsed)
        box.append(live)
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
                          ('access', T('Folders ZBrush can use…', 'Mappák, amiket a ZBrush elérhet…')),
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
            send(ev='check_exe', exe=f.get_path())      # answered with do_confirm_exe
        dlg.open(self, None, chosen)

    def on_end(self, _b, ev):
        if ev == 'close':
            self.close()
        elif ev == 'back':
            self.stack.set_visible_child_name('start')
            send(ev='recheck')
        elif ev == 'access':
            self.show_folders()
        else:
            send(ev=ev)

    def show_folders(self, *_):
        self.came_from = self.stack.get_visible_child_name()
        self.want = {}
        self.fill_folders()
        self.set_note('')
        self.stack.set_visible_child_name('folders')
        send(ev='folders')                      # what it is now, answered with do_folders

    def set_note(self, text):
        self.folder_note.set_label(text)
        self.folder_note.set_visible(bool(text))

    def fill_folders(self):
        """self.rows: what is saved; self.want: what the user has switched since then."""
        for r in self.folder_rows:
            self.folder_group.remove(r)
        self.folder_rows = []
        for r in self.rows:
            sub = r['path'] + ('\n' + r['text'] if r['text'] else '')
            row = Adw.SwitchRow(title=r['title'], subtitle=sub, use_markup=False, active=self.want.get(r['name'], r['on']))
            row.set_sensitive(r['on'] or not r['why'])          # a refused folder can only be switched off
            if r['why']:
                row.add_prefix(Gtk.Image(icon_name=ICONS['warn'], css_classes=['warning']))
            row.connect('notify::active', self.switched, r)
            self.folder_group.add(row)
            self.folder_rows.append(row)
        self.changed()

    def switched(self, row, _p, r):
        self.want[r['name']] = row.get_active()
        self.set_note('')
        self.changed()

    def changed(self):
        self.want = {n: on for n, on in self.want.items() if any(r['name'] == n and r['on'] != on for r in self.rows)}
        self.save_btn.set_sensitive(bool(self.want))
        self.back_btn.set_label(T('Cancel', 'Mégse') if self.want else T('Back', 'Vissza'))

    def add_folder(self, *_):
        self.add_btn.set_sensitive(False)
        self.set_note('')
        send(ev='add_folder')

    def save_folders(self, *_):
        self.save_btn.set_sensitive(False)
        send(ev='save_folders', want=self.want)

    def do_folder_added(self, path, title, note):
        self.add_btn.set_sensitive(True)
        self.set_note(note)
        if path:
            old = next((r for r in self.rows if r['path'] == path), None)
            if not old:
                old = dict(name=path, path=path, title=title, on=False, usual=False, why=None, text='')
                self.rows.append(old)
            self.want[old['name']] = True
            self.fill_folders()

    def do_folders(self, rows, note, saved):
        if saved:
            self.want = {}
        self.rows = rows + [r for r in self.rows if self.want.get(r['name']) and r['name'] not in [n['name'] for n in rows]]
        self.fill_folders()
        if note:
            self.set_note(note)
        on = ', '.join(r['title'] for r in rows if r['on'])
        self.access.set_subtitle((T('Now: ', 'Most: ') + on) if on else T('Now: none. ZBrush works like this, too.', 'Most: egyik sem. A ZBrush így is működik.'))

    def do_confirm_exe(self, exe, name, ok, text):
        d = Adw.AlertDialog(heading=name, body=text)
        d.add_response('no', T('Cancel', 'Mégse') if ok else 'OK')
        if ok:
            d.add_response('yes', T('Install', 'Telepítés'))
            d.set_response_appearance('yes', Adw.ResponseAppearance.SUGGESTED)
        d.set_close_response('no')
        d.connect('response', lambda _d, r: r == 'yes' and send(ev='install', exe=exe, timeout=self.timeout.get_active()))
        d.present(self)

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
        if not self.busy or FOLLOW:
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

    def do_checks(self, items, bottles, ready):
        self.busy = False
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
                rm.set_sensitive(ready)
                rm.connect('clicked', lambda _b, n=b['name']: self.confirm_uninstall(n))
                row.add_suffix(rm)
            go = Gtk.Button(label=T('Repair', 'Javítás') if b['fixed'] else T('Apply fixes', 'Javítások telepítése'),
                            valign=Gtk.Align.CENTER, sensitive=ready)
            go.connect('clicked', lambda _b, n=b['name']: send(ev='fix', bottle=n, timeout=self.timeout.get_active()))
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
        self.busy, self.frac, self.since = True, None, time.monotonic()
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

    def tick(self):
        """Something always moves while there is work, also when nobody knows how long it takes."""
        if self.busy:
            if self.frac is None:
                self.bar.pulse()
            else:
                self.bar.set_fraction(self.frac)
            s = int(time.monotonic() - self.since)
            text = T('Working… ', 'Dolgozom… ') + f'{s // 60}:{s % 60:02d}'
            if self.elapsed.get_label() != text:
                self.elapsed.set_label(text)
        return True

    def do_progress(self, frac=None):
        self.frac = frac

    def do_step(self, id, state, detail=''):
        if state != 'run':
            self.frac = None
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
