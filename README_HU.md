# Wine for ZBrush

[English](README.md) | **Magyar**

**ZBrush** RHEL 9-en és a vele kompatibilis Linuxokon (Rocky Linux, AlmaLinux), X11 alatt, pár kattintással. Egy telepítőablak feltesz mindent, ami a ZBrushhoz kell (**Bottles**, a megfelelő Wine, Visual C++), elindítja a ZBrush saját telepítőjét, és megjavítja, ami a Wine alatt magától nem működik: a tollnyomást, a vászon szétcsúszását, a fájlablakokat, az ikonokat és mást. Terminál nem kell hozzá.

**[Töltsd le a legújabb kiadást](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)**, csomagold ki, és kattints duplán erre: **Install Wine for ZBrush**.

[![Videó: ZBrush Linuxon, telepítés nulláról](https://img.youtube.com/vi/MlVXQkxZfT0/maxresdefault.jpg)](https://www.youtube.com/watch?v=MlVXQkxZfT0)

**[▶ Nézd meg a telepítést nulláról a YouTube-on (3 perc)](https://www.youtube.com/watch?v=MlVXQkxZfT0)**

> **Támogatott rendszerek: csak X11, csak a RHEL 9 család.** A csomag a Red Hat Enterprise Linux 9-hez és a vele kompatibilis rendszerekhez készült, GNOME **X11** munkamenettel (bejelentkezéskor a fogaskeréknél válaszd az X11 / Xorg munkamenetet). Rocky Linux 9-en lett kipróbálva. **A Wayland nem támogatott**, XWaylanden keresztül sem, és más disztribúció nem cél. Wayland munkamenetben a telepítőablak csak figyelmeztet; telepíteni ott is lehet, saját felelősségre.

> **Ezt a saját gépemre készítettem, és úgy osztom meg, ahogy van. Támogatást nem adok hozzá, kérlek, ne keress meg vele.** Ha nálad nem működik, a telepítőablak kuka gombja (vagy a `sh install.sh --uninstall`) leszedi a javításokat. Csak saját felelősségre használd.
>
> Vibe coding, [Claude](https://claude.com/claude-code)-dal (Claude Code) készült: a Wine-hibák felderítése és javítása, a fájlablak, a telepítő és a telepítőablak is Claude-dal közös munkában született.

| # | Probléma | Megoldás |
|---|----------|----------|
| 1 | Elszáll a tollnyomás, amint hozzányúlsz az egérhez | Wine-javítás (winex11) |
| 2 | Elszáll a tollnyomás egy ablak (pl. Import) után | Wine-javítás (wintab32) |
| 3 | Tearing a vászon tetején forgatáskor | Wine-javítás (winex11) |
| 4 | Csúnya, windowsos Open/Import/Save/Export ablak | A Linuxod saját fájlválasztója (GNOME/KDE) jön fel |
| 5 | A Decimation Master 90%-nál elakad vagy összeomlik | Ellenőrzi a Microsoft-féle `vcomp140`-et és a beállítást |
| 6 | Betöltéskor 5 mp után: *„ZBrush is not responding”* | A GNOME 20 mp-et vár, minden programnál (a telepítőablakban alapból be van kapcsolva, kikapcsolható) |
| 7 | A ZBrush-fájlok (.ztl, .zpr, .zbp, .zmt, .zsc…) üres lapként látszanak, és nem nyílnak meg | A ZBrush saját fájlikonjai, és dupla kattintásra megnyílnak a ZBrushban. Ha egy nyitott mappában még üres lapok látszanak, frissítsd a fájlkezelőt (F5) |
| 8 | Az üzenetablakok (*„Save changes before closing?”*) Windows 95-ösek | GNOME-os üzenetablakok, a ZBrush közepén |
| 9 | Nincs menüpont, és a futó ZBrush a dokkon a Bottles ikonjával látszik | Menüpont a ZBrush ikonjával (ha már van menüpontod, az marad, csak az indítón keresztül indul), egyszerre csak egy ZBrush, és a ZBrush saját ikonja a dokkon |
| 10 | A ZBrush fájljai (ZBrushes, ZProjects, ZStartup…) mélyen egy rejtett mappában vannak | Egy **ZBrush** link az `~/Applications` mappában, ami a ZBrush programmappáját nyitja meg |
| 11 | Program indításakor *„failed to set protection”* hiba (SELinux, RHEL-en és Rockyn alapból be van kapcsolva) | Ellenőrzi a SELinux beállítást; a telepítőablak egy gombbal javítja, az `install.sh` kiírja a parancsot |
| 12 | Az új bottle a Wine lassabb, alapértelmezett szinkronizálását használja | Bekapcsolja az **fsyncet**, ha a kernel támogatja (Linux 5.16+, Rocky/RHEL 9). Csak az alapértéket írja át, a saját választásod megmarad |

## Telepítés: a telepítőablak

1. Töltsd le és csomagold ki a kiadás zipjét, majd kattints duplán erre: **Install Wine for ZBrush** (a kék ikon). Ez egy pici program, ami csak elindítja a `setup.py`-t, a forrása az `src/launcher` mappában van. Terminálból: `sh setup.sh`.
2. Ami hiányzik, azt feltelepíti: a Flatpakot (kéri a jelszavad) és a [Bottlest](https://usebottles.com) a Flathubról (nagy letöltés). A Bottlesnél választhatsz: *Csak nekem* (jelszó nélkül) vagy *Mindenkinek* a gépen. Ami már megvan, az kimarad.
3. Válaszd ki a ZBrush windowsos telepítőjét (`.exe`). Az ablak letölti a megfelelő Wine-t, létrehoz egy bottle-t, telepíti a Visual C++-t, megnyitja a ZBrush saját telepítőjét, amin te kattintasz végig, aztán felteszi az összes fenti javítást. Egy lista mutatja, melyik javítás hogyan sikerült, és ez az utolsó oldalon is ott marad.
4. Indítsd a ZBrusht az alkalmazásmenüből, és kapcsold be: **Preferences → Tablet → Use Tablet** (lásd [lentebb](#ezeket-a-zbrushban-magadnak-kell-beállítani-telepítés-után)).

Az első oldal a gépedet is ellenőrzi. Ha a SELinux akadályozná a Wine-t, az *Engedélyezés…* megoldja; ha alacsony a memóriakorlát, a *Beállítás…* megemeli. Mindkettő a jelszavadat kéri.

Az ablak magyar vagy angol, a bal felső sarokban lehet váltani.

Megtalálja a Bottlesben már meglévő ZBrusht is, és azt meg tudja **javítani** (pl. egy Bottles-frissítés után), vagy el tudja **távolítani** a javításokat.

**A ZBrush és a licence nincs a csomagban.** A Maxon saját telepítője és saját, érvényes licenc kell hozzá. A Maxon linuxos alkalmazása csak parancssoros, és amikor kipróbáltam (2026 december), nem működött együtt a Wine alatt futó ZBrushsal, ezért a licenc aktiválását neked kell megoldanod; a csomag ehhez nem nyúl.

Ha valami nem sikerül, a napló itt van: `~/.cache/wine-for-zbrush-setup.log`.

## Kézzel: `install.sh`

Ha a ZBrush már megvan a Bottlesben, vagy jobban szereted a terminált, az `install.sh` ugyanezeket a javításokat teszi fel. A Bottlest és a ZBrusht nem telepíti, és nem nyúl a SELinuxhoz, a memóriakorláthoz és a Bottles mappaengedélyeihez.

### Ami kell hozzá

- [Bottles](https://usebottles.com) (Flatpak vagy natív)
- A Bottlesben a **soda-11.0-10** runner (*Beállítások → Runners*)
- Egy bottle-be telepített ZBrush (kipróbálva: ZBrush 2023.2)
- RHEL 9 vagy vele kompatibilis rendszer (Rocky Linux, AlmaLinux), **X11** munkamenettel. A Wayland / XWayland nem támogatott. Kipróbálva: Rocky Linux 9.8 és 9.9, GNOME, X11.
- **SELinux (RHEL-en és Rockyn alapból be van kapcsolva):** ha a Wine nem indul el, vagy *„failed to set protection”* hibát kapsz, futtasd ezt egyszer egy terminálban, még a ZBrush telepítése előtt: `sudo setsebool -P selinuxuser_execmod 1`. Ez megengedi a programjaidnak, hogy módosítsák a saját betöltött kódjukat, amire a Wine-nak szüksége van. A SELinux bekapcsolva marad. Visszavonás: ugyanez `0`-val.

### Futtatás

1. Zárd be a ZBrusht és a Bottlest.
2. Futtasd:
   ```sh
   sh install.sh
   ```
   Magától megkeresi azt a bottle-t, amelyikben a `ZBrush.exe` van. Ha több ilyen van: `sh install.sh --bottle NÉV`.
3. Indítsd a ZBrusht a menüből vagy a dokkról.

## Utána

**Ne válts runnert a bottle-nél a Bottlesben.** Ha mégis, az 1–3. javítás elvész.

**Bottles-frissítés után** a Bottles néha visszaállítja a bottle-t, és visszajön a régi Wine fájlablak.

Mindkét esetben kattints a telepítőablakban a **Javítás** gombra, vagy futtasd újra: `sh install.sh --bottle NÉV --yes`. Akárhányszor megteheted.

### Egyszerre csak egy ZBrush

Ha elindítasz egy második ZBrusht, miközben egy már fut, a Bottles lefagy. A Bottles (Flatpak) minden indítást külön dobozban futtat, és a kettő összeakad. A kezelő ezt megakadályozza: a `~/.local/bin/wine-for-zbrush-open` fájl nélkül elindítja a ZBrusht, de ha a ZBrush már fut vagy éppen indul, csak egy értesítést kapsz.

A telepítő a ZBrush menübejegyzéseidet (azokat a `.desktop` fájlokat a `~/.local/share/applications` mappában, amelyek ebből a bottle-ből indítják a ZBrusht) ezen keresztül indíttatja, vagy ha nincs ilyen, létrehoz egy „ZBrush” menübejegyzést. Így a menüből és a dokkról indított ZBrush is védve van.

Indítás előtt az indító bezárja ugyanennek a bottle-nek az esetleg bent maradt, halott Bottles dobozát is: amikor a Wine szolgáltatásai (services.exe, winedevice.exe …) még futnak, de a wineserver már nem. Enélkül a következő indítás ablak nélkül beragadhat. Olyan dobozt soha nem zár be, amiben még fut a wineserver, egy program vagy a Bottles ablaka.

Ha a Bottles ablakában a ▶ gombbal indítod a ZBrusht, az nincs védve.

A kezelő értesítései sürgősek, így a GNOME a teljes képernyős ZBrush fölött is megmutatja őket. 4 másodperc után maguktól eltűnnek.

## Ezeket a ZBrushban magadnak kell beállítani (telepítés után)

Ezeket a szkript nem állítja át, mert ZBrush-beállítások, és mindenki kicsit máshogy szereti.

### Tollnyomás: a Use Tablet legyen BEkapcsolva

A **Preferences → Tablet → Use Tablet** legyen bekapcsolva. Windows alatt egyes táblameghajtóknál (pl. Xencelabs) ki kell kapcsolni, ezért ha a ZBrush-configodat Windowsról hozod át, kikapcsolva jöhet. Ilyenkor a toll úgy rajzol, mint az egér, nyomás nélkül, pedig a Wine átadja a nyomást.

### Felületméret (HiDPI / 4K)

A ZBrush saját beállítását használd. **A Wine DPI-/méretezési beállítását ne** (`LogPixels` vagy a Bottles DPI-opciója), mert attól erős képhibák jelennek meg a ZBrushban.

1. **Preferences → Interface → UI → Button Size**: húzd feljebb. 4K-s kijelzőn a 70–75 körülbelül 150%.
2. Mentsd el: **Ctrl+Shift+I** (Store UI), aztán indítsd újra a ZBrusht.

### Éles vászon

Alapból a dokumentum kisebb lehet a vászonnál. Ilyenkor a ZBrush felnagyítja, ezért homályos a modell, forgatáskor pedig levágódik a széleken.

1. **Document → a Pro legyen kikapcsolva.** Ha be van kapcsolva, átméretezéskor megtartja a régi arányt.
2. A **Width / Height** legyen akkora, mint a vászon területe (4K-n pl. 3240 × 1880), aztán **Resize**. Ha letörlődik a vászon, húzd ki újra a modellt, és nyomj **T**-t.
3. Nyomj **0**-t (Actual), így 1:1-ben látszik.
4. **Document → Save As Startup Doc**, hogy legközelebb is így induljon.

Nagyobb dokumentumnál több pixelt kell újrarajzolni, ezért a forgatás kicsit lassulhat. Ha túl lassú, válassz kisebb méretet.

## Eltávolítás

Kattints a telepítőablakban a ZBrush melletti kuka gombra, vagy futtasd:

```sh
sh install.sh --uninstall
```

Visszaállítja a régi runnert, az eredeti `wintab32.dll`-t, a Wine fájlablakát és üzenetablakait, valamint a menübejegyzéseidet, és törli az `~/Applications/ZBrush` linket (csak a linket, a ZBrush fájljait nem). A szinkronizálás is visszaáll arra, ami volt. A ZBrush, a Bottles és a fájljaid megmaradnak. A DLL-beállítások, a GNOME-várakozás, a SELinux-beállítás, a memóriakorlát és a Bottles mappaengedélyei maradnak, ahogy vannak.

## Mit változtat

- Létrehozza a **soda-11.0-10-zbrush** runnert. Ez a soda-11.0-10 másolata (hard linkekkel, így nem foglal több helyet), 3 apró bináris javítással. Az eredeti runnerhez nem nyúl. Javítás előtt ellenőrzi az eredeti fájlok ellenőrzőösszegét és a javítandó bájtokat. Ha bármi eltér, semmit nem módosít.
- A bottle-t erre a runnerre állítja (`bottle.yml`, mentés: `bottle.yml.bak-wine-for-zbrush`).
- A javított `wintab32.dll`-t bemásolja a bottle `system32` mappájába (az eredeti: `wintab32.dll.orig`).
- A `zbfiledlg.dll`-t és a `zbfiledlg.py`-t a `system32`-be teszi, és beállítja őket a Windows fájlablakai (*FileOpenDialog / FileSaveDialog*) helyére (`system.reg`, mentés: `system.reg.bak-wine-for-zbrush`).
- A `vcomp140`/`120`/`110`/`100` beállítását `native,builtin`-re teszi (`user.reg`).
- A `comdlg32.dll`-t és a `tbmsgbox.py`-t a `ZBrush.exe` mellé teszi, a `comdlg32`-t csak a ZBrush.exe-nek `native,builtin`-re állítja (`AppDefaults\ZBrush.exe\DllOverrides` a `user.reg`-ben, mentés: `user.reg.bak-wine-for-zbrush`), és a `system.reg`-ben leveszi a `comdlg32`-t a `KnownDLLs` listáról (különben a Wine mindig a sajátját tölti be). Ettől a ZBrush kérdései (*„Save changes before closing?”* …) GNOME-os (libadwaita) ablakban jelennek meg, ugyanazokkal a gombokkal, a ZBrushhoz csatolva és középen. Ha a GNOME-os ablak nem tud megjelenni, a régi Wine-os jön. Kikapcsolás: a Bottlesben a bottle környezeti változóihoz add hozzá: `TBMSGBOX_DISABLE=1`.
- Felveszi a ZBrush fájltípusait (.ztl, .zpr, valamint a .zbp, .zmt, .zsc és a többi, ugyanazok, amelyeket a ZBrush Windowson regisztrál) a ZBrush saját ikonjaival (`~/.local/share/icons/hicolor`, és ha az ikontémád a `~/.local/share/icons` alatt van, pl. a Papirus, akkor abba is). Létrehoz egy rejtett „ZBrush” kezelőt is (`wine-for-zbrush-open.desktop` + `~/.local/bin/wine-for-zbrush-open`), ami dupla kattintásra megnyitja a fájlt a bottle-ben. Ha a ZBrush már fut, a fájl abba töltődik be, ahogy Windowson. A Bottles (Flatpak) minden indítást külön dobozban, saját Wine-szerverrel futtat, ezért egy második ZBrush nem látja az elsőt, és összeakadnak. Ezért a kezelő a futó ZBrush dobozában indítja a másodikat (`flatpak enter`), az átadja a fájlt, majd kilép. A fájlnak olyan mappában kell lennie, amit a bottle lát. Ha nem ilyenben van, a ZBrush *„Unable to open”* hibája helyett értesítést kapsz (*„ZBrush can't see this file”*). Hogy a Bottles lásson egy mappát, használd a Flatsealt, vagy pl. `flatpak override --user --filesystem=xdg-desktop com.usebottles.bottles` (csak az Asztal mappa).
- Azok a menübejegyzések, amelyek ebből a bottle-ből indítják a ZBrusht, a `~/.local/bin/wine-for-zbrush-open` indítóra mutató `Exec=` sort kapnak (mentés mellettük: `*.bak-wine-for-zbrush`), így véletlenül sem indul második ZBrush. Ha nincs ilyen: létrehoz egy „ZBrush” menübejegyzést (`wine-for-zbrush.desktop`).
- Saját ikon a dokkon: a GNOME a Bottles Flatpakból jövő ablakot csak akkor mutatja egy menübejegyzés ikonjával, ha a bejegyzés fájlneve `com.usebottles.bottles.`-szal kezdődik, különben a Bottles ikonja látszik. Ezért a menübejegyzések ezt az előtagot kapják (`com.usebottles.bottles.<régi név>.desktop`; a dokkra rögzített ikon rögzítve marad, az eltávolítás pedig visszaadja a régi neveket), és egy `StartupWMClass=` sort az ablak nevével. A Proton-alapú runnerek (pl. a soda) minden ablakot ugyanazzal a névvel jelölnek (`steam_proton`), ezért a bottle kap egy `SteamAppId=zbrush` környezeti változót (a `bottle.yml`-ben), és a ZBrush ablakainak neve `steam_app_zbrush` lesz.
- Ha a ZBrush nincs elmentve a bottle programlistájába (`bottle.yml`), felveszi a Bottles saját `bottles-cli add` parancsával. A Bottles akkor is mutathatja a ZBrusht, ha nincs elmentve. Ez a bejegyzés eltávolítás után is megmarad.
- Létrehozza az `~/Applications/ZBrush` linket a ZBrush programmappájára. Ha már van ott ilyen nevű más dolog, ahhoz nem nyúl.
- Bekapcsolja a bottle-ben az fsyncet (`sync:` a `bottle.yml`-ben), de csak ha a Wine alapértéke volt beállítva, és a kernel támogatja.
- Az ikonok telepítése után kb. 6 másodperccel a saját mappádban, az Asztalon, a Dokumentumokban, a Letöltésekben és a Képekben (almappákban nem) a ZBrush-fájljaid jogosultságát ugyanarra állítja, ami volt. Ettől a nyitott fájlkezelő is megmutatja az új ikonokat. A fájlok tartalma és dátuma nem változik.
- SELinux: az `install.sh` csak ellenőrzi. A telepítőablak be tudja kapcsolni a `selinuxuser_execmod` beállítást, de csak ha az *Engedélyezés* gombra kattintasz és megadod a jelszavad.
- Memóriakorlát: egyes rendszereken (pl. Rocky 9) egy program csak 65530 memóriaterületet kaphat, és a ZBrush nagy modelleknél összeomolhat. A telepítőablakban kiválaszthatod a `vm.max_map_count` értékét (*Alap* 65530, *Közepes*, *Magas*, *Legnagyobb*); csak akkor változik, ha a *Beállítás* gombra kattintasz és megadod a jelszavad. Ez nem RAM-mennyiség, ezért a *Magas* kis gépen is jó. Visszavonás: válaszd az *Alap* értéket, ez az `/etc/sysctl.d/90-wine-for-zbrush.conf` fájlt is törli. Azt, hogy a ZBrush mennyi RAM-ot használjon, a ZBrushban állíthatod: *Preferences → Mem*. Az `install.sh` ehhez nem nyúl.

A hibák részletes leírása angolul a `README.md`-ben van.

## Tesztgépek

| | Workstation | Lenovo T495 |
|---|---|---|
| Processzor | AMD Ryzen 9 5900X (12 mag / 24 szál) | AMD Ryzen 5 PRO 3500U (4 mag / 8 szál) |
| Memória | 128 GB | 16 GB |
| Videókártya | NVIDIA GeForce RTX 3090 | AMD Radeon Vega 8 (integrált) |
| Videókártya-meghajtó | NVIDIA 580.178.04 (open kernel module) | Mesa 26.2.8 (Flatpak) |
| Kijelző | 2 × 4K (3840 × 2160), 60 Hz | 1920 × 1080 |
| Tábla | Xencelabs Pen Tablet Medium + Quick Keys (vezeték nélküli dongle) | Xencelabs Pen Tablet Medium + Quick Keys (vezeték nélküli dongle), ugyanaz |
| Rendszer | Rocky Linux 9.8 és 9.9 | Rocky Linux 9.9 |
| Tesztelt kernelek | 5.14.0-687.59.1, 687.61.1, 741.28.1, 741.32.1, 741.35.1, 741.37.1 | 5.14.0-741.38.1 |
| Asztal | GNOME 40.10, **X11** | GNOME 40.10, **X11** |
| ZBrush | 2023.2 (örökös licenc) | 2023.2 |
| Bottles | 67.12 (Flatpak) | 67.12 (Flatpak) |
| Wine runner | soda-11.0-10 → `soda-11.0-10-zbrush` | soda-11.0-10 → `soda-11.0-10-zbrush` |
| DXVK / VKD3D-Proton | 3.1.1 / 3.0.1 | 3.1.1 / 3.1 |
| Szinkronizálás | fsync | fsync |
| Így lett telepítve | `install.sh` | a telepítőablakkal, nulláról |
| Mi lett kipróbálva | napi munka a ZBrushban | a telepítés nulláról, és hogy a ZBrush elindul és kéri a licencet |

**Wacommal** is működnie kell, mert a hibák a Wine általános táblakezelésében vannak, de nincs kipróbálva. Maga a RHEL, az AlmaLinux és a KDE sincs kipróbálva. A Wayland (XWayland) és más disztribúciók nem támogatottak. A telepítőablakban a Flatpak telepítése (mindkét gépen megvolt már) és a Bottles *Mindenkinek* telepítése még nem volt kipróbálva valódi rendszeren.

## Források

A telepítőablak pingvinje Tux, Larry Ewing (lewing@isc.tamu.edu) és a The GIMP munkája. A ZBrush ikonja nincs benne a csomagban, az ablak a telepített ZBrushodból veszi. A ZBrush a Maxon védjegye, ennek a projektnek nincs köze a Maxonhoz.

## Jó tudni

- **A Bottles nem lát minden mappát.** A Bottles Flatpak alapból nem fér hozzá a Dokumentumok, a Letöltések és az Asztal mappához, ezért az ott lévő ZBrush-fájlokra duplán kattintva csak egy értesítés jön. Hozzáférést a Flatseallel adhatsz, vagy pl. így: `flatpak override --user --filesystem=xdg-documents com.usebottles.bottles`. A ZBrushon belüli megnyitás és mentés mindenhol működik. A telepítőablak ezt megteszi az Asztal, Dokumentumok, Letöltések és Képek mappával, ha *A saját mappáim használata* be van kapcsolva (ezeket utána a Bottles minden programja eléri; visszavonni a Flatsealben lehet). Olyan mappában, amit a Bottles nem lát, a végződés nélkül mentett fájl korábban rejtve maradt `.xdp-NÉV.ztl-XXXX` néven; most az ablak még egyszer rákérdez a teljes névvel. Ha egy korábbi verzióval mentett fájlod hiányzik, nyomj Ctrl+H-t a mappában, és nevezd át.
- A ***„WinTab: Tablet Services Not Available”*** üzenet induláskor csak azt jelenti, hogy nincs rajztábla csatlakoztatva. Nyomj OK-t.

## Ismert korlátok

- Csak X11, és a RHEL 9 családhoz készült (lásd az oldal tetején).
- A megnyitó ablak a *Legutóbbiak* nézetben indul, nem az utoljára használt mappában (a régebbi GNOME portál nem veszi figyelembe a kezdőmappát).
- A javítások csak a **soda-11.0-10** runnerrel működnek. Más runnernél a szkript nem csinál semmit.
- Egyszerre csak egy ZBrush futhat, és ez csak akkor van védve, ha a kezelőn keresztül indítod (lásd *Egyszerre csak egy ZBrush*).
