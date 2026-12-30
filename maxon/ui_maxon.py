# Added after the package's own setup_ui.py (same look, runs inside the Bottles Flatpak): the pages of the Maxon App setup.
# WFM_MODE: setup = the installation of the Maxon App; follow = the Maxon App installs a ZBrush; fix = only the fixes.
MODE = os.environ.get('WFM_MODE', 'setup')
FOLLOW = MODE == 'follow'
APP_ID = 'com.usebottles.bottles.' + ('MaxonSetup' if MODE == 'setup' else 'WineForZBrush')


class MaxonWindow(Window):
    def __init__(self, app):
        self.names, self.plan = {}, []
        super().__init__(app)
        self.name_it()
        self.set_default_size(680, 900 if MODE == 'setup' else 760)
        if MODE != 'setup':
            self.stack.set_visible_child_name('work')

    def name_it(self):
        self.set_title(T('Maxon App on Linux', 'Maxon App Linuxon') if MODE == 'setup' else T('ZBrush: Wine fixes', 'ZBrush: Wine-javítások'))

    def set_language(self, hu_button):
        super().set_language(hu_button)
        self.name_it()

    def page_start(self):
        first = super().page_start()            # makes the widgets that do_checks() fills
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        title = Gtk.Label(label=T('ZBrush from the Maxon App', 'ZBrush a Maxon Appból'))
        title.add_css_class('title-1')
        box.append(title)
        box.append(Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, label=T(
            'This window shows every step. Nothing starts until you click Install.',
            'Ez az ablak minden lépést megmutat. Semmi sem indul el, amíg a Telepítésre nem kattintasz.')))
        need = Adw.PreferencesGroup(title=T('What you need', 'Ami kell hozzá'))
        site = Adw.ActionRow(title=T('1. Download the Maxon App', '1. Töltsd le a Maxon Appot'), use_markup=False, subtitle=T(
            'The Windows version, from Maxon\'s own page. Already downloaded? Skip this.', 'A windowsos változatot, a Maxon saját oldaláról. Ha már megvan, ezt hagyd ki.'))
        go = Gtk.Button(label=T('Open the page', 'Oldal megnyitása'), valign=Gtk.Align.CENTER)
        go.connect('clicked', lambda *_: send(ev='site'))
        site.add_suffix(go)
        need.add(site)
        self.file_row = Adw.ActionRow(title=T('2. Choose the downloaded file', '2. Válaszd ki a letöltött fájlt'), use_markup=False,
                                      subtitle=T('For example Maxon_App_…_Windows.exe, wherever you saved it', 'Például Maxon_App_…_Windows.exe, bárhová is mentetted'))
        self.file_icon = None
        self.file_btn = Gtk.Button(label=T('Choose…', 'Kiválasztás…'), valign=Gtk.Align.CENTER)
        self.file_btn.add_css_class('suggested-action')
        self.file_btn.connect('clicked', self.choose_maxon)
        self.file_row.add_suffix(self.file_btn)
        need.add(self.file_row)
        box.append(need)
        self.need = need
        self.ready = self.has_file = False
        self.pick_btn = Gtk.Button(label=T('Install', 'Telepítés'), halign=Gtk.Align.CENTER, sensitive=False)
        for c in ('pill', 'suggested-action'):
            self.pick_btn.add_css_class(c)
        self.pick_btn.connect('clicked', lambda *_: send(ev='install', **self.options()))
        box.append(self.pick_btn)
        self.plan_group = Adw.PreferencesGroup(title=T('What will happen', 'Mi fog történni'))
        box.append(self.plan_group)
        self.plan_rows = []
        self.fill_plan()
        self.unused, old = first, self.checks.get_parent()
        for group in (self.checks, self.opts):
            old.remove(group)
            box.append(group)
        return self.scrolled(box)

    def page_work(self):
        page = super().page_work()
        if MODE != 'setup':                     # this window only shows, it has nothing to click on
            note = Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, label=T(
                'This window only shows what happens. Control the installation in the Maxon App.',
                'Ez az ablak csak mutatja, mi történik. A telepítést a Maxon Appon keresztül vezéreld.'))
            note.add_css_class('heading')
            self.work_title.get_parent().insert_child_after(note, self.work_title)
        return page

    def options(self):
        return dict(timeout=self.timeout.get_active())

    def choose_maxon(self, *_):
        flt = Gtk.FileFilter(name=T('Windows programs (.exe)', 'Windows-programok (.exe)'))
        flt.add_suffix('exe')
        store = Gio.ListStore.new(Gtk.FileFilter)
        store.append(flt)
        dlg = Gtk.FileDialog(title=T('Choose the installer of the Maxon App', 'Válaszd ki a Maxon App telepítőjét'), filters=store)

        def chosen(d, res):
            try:
                f = d.open_finish(res)
            except GLib.Error:
                return                          # cancelled
            send(ev='pick', exe=f.get_path())
        dlg.open(self, None, chosen)

    def do_picked(self, name, state, text):
        self.has_file = state != 'fail'
        self.file_row.set_title(name)
        self.file_row.set_subtitle(text)
        if not self.file_icon:
            self.file_icon = Gtk.Image()
            self.file_row.add_prefix(self.file_icon)
        self.file_icon.set_from_icon_name(ICONS[state])
        for s, css in (('ok', 'success'), ('warn', 'warning'), ('fail', 'error')):
            (self.file_icon.add_css_class if s == state else self.file_icon.remove_css_class)(css)
        self.file_btn.set_label(T('Another…', 'Másik…') if self.has_file else T('Choose…', 'Kiválasztás…'))
        (self.file_btn.remove_css_class if self.has_file else self.file_btn.add_css_class)('suggested-action')
        self.pick_btn.set_sensitive(self.ready and self.has_file)

    def do_checks(self, items, bottles, ready):
        super().do_checks(items, bottles, ready)
        self.ready = ready
        # what stops the installation comes to the top, where it can be seen; otherwise the checks are below the plan
        self.checks.get_parent().reorder_child_after(self.checks, self.plan_group if ready else self.need)
        self.pick_btn.set_sensitive(self.ready and self.has_file)

    def fill_plan(self):
        for r in self.plan_rows:
            self.plan_group.remove(r)
        self.plan_rows = []
        for n, (title, text) in enumerate(self.plan, 1):
            row = Adw.ActionRow(title=title, subtitle=text, use_markup=False)
            num = Gtk.Label(label=str(n), width_chars=2)
            num.add_css_class('dim-label')
            row.add_prefix(num)
            self.plan_group.add(row)
            self.plan_rows.append(row)

    def do_plan(self, rows):
        self.plan = rows
        self.fill_plan()

    def page_end(self):
        page = super().page_end()
        if MODE == 'setup':
            for ev, b in self.end_btns:
                if ev == 'start':
                    b.set_label(T('Start the Maxon App', 'Maxon App indítása'))
            box = self.end_btns[0][1].get_parent()
            after = self.end_btns[0][1]
            for ev, label, act in (('repair', T('Repair', 'Javítás'), lambda *_: send(ev='repair', **self.options())),
                                   ('remove', T('Remove…', 'Eltávolítás…'), self.confirm_remove)):
                b = Gtk.Button(label=label)
                b.add_css_class('pill')
                b.connect('clicked', act)
                box.insert_child_after(b, after)
                after = b
                self.end_btns.append((ev, b))
        return page

    def confirm_remove(self, *_):
        d = Adw.AlertDialog(heading=T('Remove it?', 'Eltávolítsam?'), body=T(
            'Removed: the menu entries, the icons and this program. The Maxon App, ZBrush, your license and your files stay in the bottle "Maxon".',
            'Lekerül: a menüpontok, az ikonok és ez a program. A Maxon App, a ZBrush, a licenced és a fájljaid a „Maxon” bottle-ben megmaradnak.'))
        d.add_response('no', T('Cancel', 'Mégse'))
        d.add_response('yes', T('Remove', 'Eltávolítás'))
        d.set_response_appearance('yes', Adw.ResponseAppearance.DESTRUCTIVE)
        d.connect('response', lambda _d, r: r == 'yes' and send(ev='remove'))
        d.present(self)

    def do_step(self, id, state, detail=''):
        if id in self.steps:                    # a window that opened later has fewer lines
            super().do_step(id, state, detail)

    def do_end(self, ok, title, text, buttons):
        super().do_end(ok, title, text, buttons)
        self.end_fixes.set_visible(self.end_fixes.get_first_child() is not None and (ok or MODE != 'setup'))


class MaxonUI(Adw.Application):
    do_activate, reader = App.do_activate, App.reader

    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.NON_UNIQUE)


Window = MaxonWindow
CHANNEL = sys.stdin
GLib.set_prgname(APP_ID)
MaxonUI().run([])
