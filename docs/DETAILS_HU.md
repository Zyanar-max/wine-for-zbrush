# Részletek

[English](DETAILS.md) | **Magyar** | [Polski](DETAILS_PL.md)

[← Vissza a főoldalra](../README_HU.md)

Minden, ami a telepítéshez nem kell. Ahhoz lásd a [telepítési útmutatót](SETUP_HU.md).

## Letöltések és bejelentkezés

**A Maxon App, a ZBrush és a licence nincs a csomagban.** A Maxon saját telepítője és saját, érvényes licenc kell hozzá. Te jelentkezel be és te aktiválod a licencet, a Maxon saját ablakaiban; a jelszavadat a Maxon saját oldalán írod be, a csomag nem kezeli, és a licenchez sem nyúl.

**Ami bejelentkezéskor áthalad a csomagon (csak ha a Maxon Appal telepítesz):** a Maxon App, a háttérszolgáltatása és a ZBrush a csomag kis `winhttp.dll`-jén keresztül küldi a webes kéréseit, mert az kijavít bennük két dolgot, amit a Wine elront. Ezekben a kérésekben benne van a belépési tokened (a jelszavad nem). A DLL nem tárolja, nem naplózza és nem küldi máshová, a titkosításhoz (HTTPS) és annak ellenőrzéséhez pedig nem nyúl. A forrása az `src/winhttp` mappában van. A Maxon App a bottle-ben tárolt adatokkal tart bejelentkezve; ezeket a Wine gyengébben védi, mint a Windows, ezért ne futtass a Bottlesben olyan programot, amiben nem bízol.

A telepítő nem tudja ellenőrizni, hogy a kiválasztott telepítőfájl eredeti-e; csak a Maxon App kipróbált verzióját ismeri fel az ellenőrzőösszegéről. Csak olyat használj, amit te töltöttél le a maxon.net-ről.

## Eredeti-e a zip?

A kiadás oldalán ott van a zip SHA-256 ellenőrzőösszege, és a zip melletti `.sha256` fájlban is benne van. Ha ellenőrizni szeretnéd a letöltést, nyiss terminált abban a mappában, ahol mindkét fájl van, és futtasd: `sha256sum -c wine-for-zbrush-2.1.4.zip.sha256`. Azt kell kiírnia, hogy `OK` vagy `RENDBEN`. Nem kötelező.

## Mi ellen nem véd ez a csomag

A Bottles Flatpak a fájljaid nagy részétől távol tartja a windowsos programokat, de ez nem teljes védelem. Amit érdemes tudni:

- **A letöltéseidet semmi nem vizsgálja.** Linuxon nincs beépített megfelelője a Windows Defendernek vagy a SmartScreennek. A ZBrush-pluginek programok: csak megbízható helyről töltsd le őket. Ecset, alpha vagy kép soha nem `.exe`, `.scr`, `.bat`, `.lnk` vagy `.msi`.
- **Internet:** a ZBrush, a pluginjei és a Bottles minden más programja elérheti a netet. Egy szokásos tűzfalbeállítás csak a bejövő kapcsolatokat szűri, ezeket nem.
- **Az engedélyezett mappák:** egy kártékony program a Bottlesben elolvashatja, módosíthatja, törölheti vagy elküldheti a bennük lévő fájlokat. Ne tarts ott számlát, személyes iratot vagy jelszót, és legyen olyan mentésed, amit a Bottles nem ér el.
- **X11:** egy futó program láthatja a billentyűzetet, a vágólapot és a képernyőt, a többi programodét is.
- **SELinux:** ha az *Engedélyezés…* gombra kattintottál, egy szabály (`selinuxuser_execmod`) minden általad indított programnál lazább, nem csak a Wine-nál. Maga a SELinux bekapcsolva marad. Visszavonás: `sudo setsebool -P selinuxuser_execmod 0`, de utána lehet, hogy a Wine nem indul el.
- **WebView2 (csak a Maxon Appnál):** a microsoft.com-ról töltődik le, HTTPS-en. Mindig a legújabb verzió, ezért a telepítő nem tudja előre ismert ellenőrzőösszeghez hasonlítani.
- **A fenti ellenőrzőösszeg** azt mutatja meg, hogy a letöltés ép. Nem segít, ha valaki átveszi a GitHub-oldalt, és mindkét fájlt kicseréli.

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

**Ne válts runnert a bottle-nél a Bottlesben.** Ha mégis, [az 1–3. javítás](../README_HU.md#a-zbrush-hibái-és-a-javításuk) elvész.

**Bottles-frissítés után** a Bottles néha visszaállítja a bottle-t, és visszajön a régi Wine fájlablak.

Mindkét esetben kattints a telepítőablakban a **Javítás** gombra, vagy futtasd újra: `sh install.sh --bottle NÉV --yes`. Akárhányszor megteheted.

### Egyszerre csak egy ZBrush

Ha elindítasz egy második ZBrusht, miközben egy már fut, a Bottles lefagy. A Bottles (Flatpak) minden indítást külön dobozban futtat, és a kettő összeakad. A kezelő ezt megakadályozza: a `~/.local/bin/wine-for-zbrush-open` fájl nélkül elindítja a ZBrusht, de ha a ZBrush már fut vagy éppen indul, csak egy értesítést kapsz.

A telepítő a ZBrush menübejegyzéseidet (azokat a `.desktop` fájlokat a `~/.local/share/applications` mappában, amelyek ebből a bottle-ből indítják a ZBrusht) ezen keresztül indíttatja, vagy ha nincs ilyen, létrehoz egy „ZBrush” menübejegyzést. Így a menüből és a dokkról indított ZBrush is védve van.

Indítás előtt az indító bezárja ugyanennek a bottle-nek az esetleg bent maradt, halott Bottles dobozát is: amikor a Wine szolgáltatásai (services.exe, winedevice.exe …) még futnak, de a wineserver már nem. Enélkül a következő indítás ablak nélkül beragadhat. Olyan dobozt soha nem zár be, amiben még fut a wineserver, egy program vagy a Bottles ablaka.

Ha a Bottles ablakában a ▶ gombbal indítod a ZBrusht, az nincs védve.

A kezelő értesítései sürgősek, így a GNOME a teljes képernyős ZBrush fölött is megmutatja őket. 4 másodperc után maguktól eltűnnek.

## Eltávolítás

Ez a saját telepítőjével feltett ZBrushra vonatkozik. A Maxon Apphoz lásd: [Javítás vagy eltávolítás](SETUP_HU.md#javítás-vagy-eltávolítás).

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
- Megnézi a `vcomp140.dll` verzióját: Wine alatt mérve a 14.13 minden processzormagot használ, a 14.40 és a 14.51 csak egyet. Ha 14.13-nál újabb, a ZBrush saját PolyGroupIt bővítményéből a 14.13-ast a `ZBrush.exe` mellé másolja. Az eltávolítás ezt is leszedi. A csomagban nincs Microsoft-fájl.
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

A Maxon Appos út csak a saját dolgain változtat:

- A **Maxon** bottle és a **soda-11.0-10-maxon** runner (ez is hard linkekkel, nem foglal több helyet). Benne van a fenti 3 javítás, és még 7 hely a `winex11.so`-ban; a lista az ellenőrzőösszegekkel: `maxon/files/patches.json`, a hozzáadott kód forrása: `src/winex11`. A DXVK 3.1.1-et a Bottles tölti le, ha hiányzik.
- `winhttp.dll` (forrása: `src/winhttp`) a `Maxon.exe`, a Maxon szolgáltatása és a `ZBrush.exe` mellé. Kétféle webes kérést javít, amit a Wine máshogy küld, mint a Windows ([Wine-hiba 61095](https://bugs.winehq.org/show_bug.cgi?id=61095), [61096](https://bugs.winehq.org/show_bug.cgi?id=61096)), és újrarajzoltatja a Maxon App oldalát. Nem ment el semmit, és máshová nem küld semmit.
- Ennek a bottle-nek a registry-beállításai (mentés: `system.reg.bak-maxon`, `user.reg.bak-maxon`), és minden `ZBrush.exe` mellé ugyanazok a fájlok, mint fent. A Maxon egyetlen fájlját sem módosítja.
- A csomag egy másolata itt: `~/.local/share/wine-for-zbrush/app`. A menüpontok ezt indítják, ezért a letöltött mappa törölhető.
- Menüpontok, ikonok, fájltípusok (csak ha nincs másik ZBrush, amelyiké) és egy-egy link az `~/Applications` mappában minden ZBrush-verzióhoz.

A hibák részletes leírása angolul a [DETAILS.md](DETAILS.md#the-wine-bugs)-ben van.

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
| Tesztelt kernelek | 5.14.0-687.59.1, 687.61.1, 741.28.1, 741.32.1, 741.35.1, 741.37.1, 741.38.1 | 5.14.0-741.38.1 |
| Asztal | GNOME 40.10, **X11** | GNOME 40.10, **X11** |
| ZBrush | 2023.2 (örökös licenc), és a 2026.2.1 a Maxon Appból | 2023.2, és a 2027.1.1 a Maxon Appból |
| Bottles | 67.12 és 67.13 (Flatpak) | 67.12 (Flatpak) |
| Wine runner | soda-11.0-10 → `soda-11.0-10-zbrush`, `soda-11.0-10-maxon` | soda-11.0-10 → `soda-11.0-10-zbrush`, `soda-11.0-10-maxon` |
| DXVK / VKD3D-Proton | 3.1.1 / 3.0.1 | 3.1.1 / 3.1 |
| Szinkronizálás | fsync | fsync |
| Így lett telepítve | 2023.2: `install.sh`; Maxon App és 2026.2.1: a telepítőablakkal, nulláról | a telepítőablakkal, nulláról |
| Mi lett kipróbálva | 2023.2: napi munka; Maxon App: telepítés, bejelentkezés és licenc; 2026.2.1: forgatás, tollnyomás, mentés, Decimation Master | 2023.2: a telepítés nulláról, és hogy a ZBrush elindul és kéri a licencet; 2027.1.1: a Maxon Appból telepítve, használat közben is kipróbálva |

**Wacommal** is működnie kell, mert a hibák a Wine általános táblakezelésében vannak, de nincs kipróbálva. Maga a RHEL, az AlmaLinux és a KDE sincs kipróbálva. A Wayland (XWayland) és más disztribúciók nem támogatottak. A telepítőablakban a Flatpak telepítése (mindkét gépen megvolt már) és a Bottles *Mindenkinek* telepítése még nem volt kipróbálva valódi rendszeren.

## Jó tudni

- **A Bottles nem lát minden mappát.** A Bottles Flatpak alapból nem fér hozzá a Dokumentumok, a Letöltések és az Asztal mappához, ezért az ott lévő ZBrush-fájlokra duplán kattintva csak egy értesítés jön. Hozzáférést a telepítőablakban (*Mappák, amiket a ZBrush elérhet*) vagy a Flatseallel adhatsz, vagy pl. így: `flatpak override --user --filesystem=xdg-documents com.usebottles.bottles`. A ZBrushon belüli megnyitás és mentés mindenhol működik. Az engedélyezett mappákat a Bottles minden programja eléri. Olyan mappában, amit a Bottles nem lát, a végződés nélkül mentett fájl korábban rejtve maradt `.xdp-NÉV.ztl-XXXX` néven; most az ablak még egyszer rákérdez a teljes névvel. Ha egy korábbi verzióval mentett fájlod hiányzik, nyomj Ctrl+H-t a mappában, és nevezd át.
- A ***„WinTab: Tablet Services Not Available”*** üzenet induláskor csak azt jelenti, hogy nincs rajztábla csatlakoztatva. Nyomj OK-t.

## Ismert korlátok

- **Maxon App, licenc:** ha a Maxon Appot elölről újratelepíted, a Maxon Appban vidd át (transfer) a licencedet az új telepítésre. A régiben előtte nem kell felszabadítanod. Ha ugyanabban a Maxon Appban telepítesz vagy frissítesz ZBrusht, ezzel nincs dolgod.
- **Maxon App, indulás:** amíg a Maxon App ablaka megnyílik, az asztal pár másodpercig akadozhat. Utána sima.
- **Maxon App, letöltött méret:** az ablak 0 MB-ot mutathat, amíg a ZBrush letöltődik. A valódi állást a Maxon App mutatja.
- **Maxon App, verzió:** a Maxon App 2027.1.1 és a ZBrush 2026.2.1 (Workstation) és 2027.1.1 (Lenovo T495) lett kipróbálva. A 2024 és a 2025 nincs kipróbálva. Más verziót is enged, de az ablak kiírja, hogy az nincs kipróbálva. Egy Maxon App-frissítéshez új javítások kellhetnek.
- Csak X11, és a RHEL 9 családhoz készült (lásd az oldal tetején).
- A megnyitó ablak a *Legutóbbiak* nézetben indul, nem az utoljára használt mappában (a régebbi GNOME portál nem veszi figyelembe a kezdőmappát).
- A javítások csak a **soda-11.0-10** runnerrel működnek. Más runnernél a szkript nem csinál semmit.
- Egyszerre csak egy ZBrush futhat, és ez csak akkor van védve, ha a kezelőn keresztül indítod (lásd *Egyszerre csak egy ZBrush*).
