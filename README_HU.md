# Wine for ZBrush with Maxon App

[English](README.md) | **Magyar** | [Polski](README_PL.md)

**ZBrush** RHEL 9-en és a vele kompatibilis Linuxokon (Rocky Linux, AlmaLinux), X11 alatt, pár kattintással. Egy telepítőablak feltesz mindent, ami a ZBrushhoz kell (**Bottles**, a megfelelő Wine, Visual C++), elindítja a ZBrush saját telepítőjét, és megjavítja, ami a Wine alatt magától nem működik: a tollnyomást, a vászon szétcsúszását, a fájlablakokat, az ikonokat és mást. Terminál nem kell hozzá.

![A ZBrush 2026.2.1 és a Maxon App egy Rocky Linux 9.9 asztalon, egy 101 millió pontos szoborral](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026-desktop.jpg)

> [!IMPORTANT]
> **Saját, érvényes ZBrush-licenc kell hozzá a Maxontól.** Bárki beszerezheti a [maxon.net](https://www.maxon.net/en/zbrush) oldalon.
>
> - **Ez a projekt csak a Wine oldalát javítja.** Egy külön Wine-másolatot módosít, és néhány segédfájlt meg beállítást ad hozzá, hogy a ZBrush és a Maxon App fusson Linuxon.
> - **A Maxon egyetlen fájlját sem módosítja.** Hogy mit módosít, az itt van felsorolva: [Mit változtat](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#mit-változtat), a forráskód pedig az `src` mappában van.
> - **Nincs benne Maxon-szoftver:** se ZBrush, se Maxon App, se licenc, se sorozatszám. A Maxon saját telepítőjét te töltöd le.
> - **Nem kerüli meg és nem helyettesíti a licencelést.** A Maxon saját ablakaiban jelentkezel be és aktiválsz, mint Windowson. Crackelt példányt nem támogat.
>
> Ez egy nem hivatalos projekt, nem áll kapcsolatban a Maxonnal, és a Maxon nem hagyta jóvá. A ZBrush és a Maxon a tulajdonosuk védjegye. Saját felhasználásra készült projekt.

![A Maxon App és a ZBrush 2026.2.1 egymás mellett Linuxon](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026-maxon-app.png)

![ZBrush 2026.2.1 Linuxon](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026.png)

## Telepítés

1. **[Töltsd le a legújabb kiadást](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)**, és csomagold ki.
2. Kattints duplán erre: **Install Wine for ZBrush**.
3. Kövesd az ablakot. **[Képes útmutató lépésről lépésre](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/SETUP_HU.md)**

> **Támogatott rendszerek: csak X11, csak a RHEL 9 család.** A csomag a Red Hat Enterprise Linux 9-hez és a vele kompatibilis rendszerekhez készült, GNOME **X11** munkamenettel (bejelentkezéskor a fogaskeréknél válaszd az X11 / Xorg munkamenetet). Rocky Linux 9-en lett kipróbálva. **A Wayland nem támogatott**, XWaylanden keresztül sem, és más disztribúció nem cél. Wayland munkamenetben a telepítőablak csak figyelmeztet; telepíteni ott is lehet, saját felelősségre.

## A Maxon App hibái és a javításuk

| # | Hiba a Maxon Appban Wine alatt | Javítás |
|---|---------|-----|
| 1 | Nem sikerül a bejelentkezés: a Maxon szervere *400 Bad Request* hibát ad, mert a Wine kisbetűvel küldi a kérés típusát | A `winhttp.dll` nagybetűvel küldi, ahogy a Windows ([Wine-hiba 61095](https://bugs.winehq.org/show_bug.cgi?id=61095)) |
| 2 | Nem fejeződik be a bejelentkezés, mert a Wine el sem küldi azt a kérést, amelynek a fejlécében üres sor van | A `winhttp.dll` kiveszi az üres sorokat ([Wine-hiba 61096](https://bugs.winehq.org/show_bug.cgi?id=61096)) |
| 3 | Bejelentkezés után az oldal a *„Waiting for Maxon App”* feliratnál marad: a Wine nem veszi figyelembe az app saját `mxapp://` linkjeit | A linkek oda is be vannak jegyezve, ahol a Wine megtalálja őket |
| 4 | A Maxon telepítője félúton leáll, és a Maxon App utána csak egy pörgő kört mutat, mert hiányzik a Microsoft WebView2 | A WebView2 települ először |
| 5 | Üres marad az ablak: összeomlik a WebView2 rajzoló része | A WebView2 Vulkannal rajzol (ez a beállítás csak rá vonatkozik) |
| 6 | Az oldal rossz helyre, a címsorra rajzolódik | Wine-javítás (winex11) |
| 7 | Az ablak kifehéredik, ha egy másik ablak eltakarta, vagy indulás után fekete marad | Wine-javítás (winex11), és a `winhttp.dll` újrarajzoltatja az oldalt |
| 8 | GNOME alatt windowsos címsora van az ablaknak | Wine-javítás (winex11): a keretet az asztalod rajzolja |
| 9 | A Maxon App és a ZBrush közös ikonnal látszik a dokkon | Wine-javítás (winex11): mindkettőnek saját ikonja van |
| 10 | A Maxon Appból telepített vagy frissített ZBrushon egyik javítás sincs rajta | Minden telepítés után maguktól felkerülnek, és egy ablak egyenként mutatja őket |
| 11 | A Maxon App a háttérben tovább rajzol, miközben dolgozol | Amíg a ZBrush fut, 8 másodperc használaton kívüli idő után a tálcára kerül; kattints rá, és visszajön |

A Maxon egyetlen fájlját sem módosítja. Ami nincs javítva: lásd [Ismert korlátok](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#ismert-korlátok).

## A ZBrush hibái és a javításuk

| # | Probléma | Megoldás |
|---|----------|----------|
| 1 | Elszáll a tollnyomás, amint hozzányúlsz az egérhez | Wine-javítás (winex11) |
| 2 | Elszáll a tollnyomás egy ablak (pl. Import) után | Wine-javítás (wintab32) |
| 3 | Tearing a vászon tetején forgatáskor | Wine-javítás (winex11) |
| 4 | Csúnya, windowsos Open/Import/Save/Export ablak | A Linuxod saját fájlválasztója (GNOME/KDE) jön fel |
| 5 | A Decimation Master 90%-nál elakad vagy összeomlik, vagy a nagy modellek lassan forognak, mert a ZBrush csak **egy** processzormagot használ | Ellenőrzi a Microsoft-féle `vcomp140`-et és a beállítást. Ha a verziója Wine alatt csak egy magot használ, a ZBrush a saját mappájában lévő jó példányt kapja |
| 6 | Betöltéskor 5 mp után: *„ZBrush is not responding”* | A GNOME 20 mp-et vár, minden programnál (a telepítőablakban alapból be van kapcsolva, kikapcsolható) |
| 7 | A ZBrush-fájlok (.ztl, .zpr, .zbp, .zmt, .zsc…) üres lapként látszanak, és nem nyílnak meg | A ZBrush saját fájlikonjai, és dupla kattintásra megnyílnak a ZBrushban. Ha egy nyitott mappában még üres lapok látszanak, frissítsd a fájlkezelőt (F5) |
| 8 | Az üzenetablakok (*„Save changes before closing?”*) Windows 95-ösek | GNOME-os üzenetablakok, a ZBrush közepén |
| 9 | Nincs menüpont, és a futó ZBrush a dokkon a Bottles ikonjával látszik | Menüpont a ZBrush ikonjával (ha már van menüpontod, az marad, csak az indítón keresztül indul), egyszerre csak egy ZBrush, és a ZBrush saját ikonja a dokkon |
| 10 | A ZBrush fájljai (ZBrushes, ZProjects, ZStartup…) mélyen egy rejtett mappában vannak | Egy **ZBrush** link az `~/Applications` mappában, ami a ZBrush programmappáját nyitja meg |
| 11 | Program indításakor *„failed to set protection”* hiba (SELinux, RHEL-en és Rockyn alapból be van kapcsolva) | Ellenőrzi a SELinux beállítást; a telepítőablak egy gombbal javítja, az `install.sh` kiírja a parancsot |
| 12 | Az új bottle a Wine lassabb, alapértelmezett szinkronizálását használja | Bekapcsolja az **fsyncet**, ha a kernel támogatja (Linux 5.16+, Rocky/RHEL 9). Csak az alapértéket írja át, a saját választásod megmarad |

## Tesztgépek

| | Workstation | Lenovo T495 |
|---|---|---|
| CPU | AMD Ryzen 9 5900X | AMD Ryzen 5 PRO 3500U |
| GPU | NVIDIA GeForce RTX 3090 | AMD Radeon Vega 8 (integrált) |
| Rendszer | Rocky Linux 9, GNOME, X11 | Rocky Linux 9, GNOME, X11 |
| ZBrush | 2023.2, és 2026.2.1 a Maxon Appból | 2023.2, és 2027.1.1 a Maxon Appból |

Bővebben a tesztekről: [Tesztgépek](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#tesztgépek).

## Bővebben

- **[Képes telepítési útmutató](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/SETUP_HU.md)**, benne a tollnyomás, a felületméret és az éles vászon is
- [Ismert korlátok](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#ismert-korlátok)
- [Eltávolítás](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#eltávolítás)
- [Mit változtat a gépeden](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#mit-változtat)
- [Mi ellen nem véd](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#mi-ellen-nem-véd-ez-a-csomag)
- [Kézzel, terminálból](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_HU.md#kézzel-installsh)
- [A Wine-hibák részletesen (angolul)](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#the-wine-bugs)

> **Ezt a saját gépemre készítettem, és úgy osztom meg, ahogy van. Támogatást nem adok hozzá, kérlek, ne keress meg vele.** Ha nálad nem működik, a telepítőablak kuka gombja (vagy a `sh install.sh --uninstall`) leszedi a javításokat. Csak saját felelősségre használd.
>
> Vibe coding, [Claude](https://claude.com/claude-code)-dal (Claude Code) készült: a Wine-hibák felderítése és javítása, a fájlablak, a telepítő és a telepítőablak is Claude-dal közös munkában született.

## Források

A telepítőablak pingvinje Tux, Larry Ewing (lewing@isc.tamu.edu) és a The GIMP munkája. A ZBrush ikonja nincs benne a csomagban, az ablak a telepített ZBrushodból veszi. A ZBrush a Maxon védjegye, ennek a projektnek nincs köze a Maxonhoz.
