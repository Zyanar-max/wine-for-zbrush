# ZBrush telepítése Linuxra

[English](SETUP.md) | **Magyar** | [Polski](SETUP_PL.md)

[← Vissza a főoldalra](../README_HU.md)

Ez az útmutató a **Maxon Appból** telepíti a ZBrusht. Csak kattintani kell, terminál nem kell hozzá.

**Mielőtt elkezded, ezek kellenek:**

- Rocky Linux 9 vagy más rendszer a RHEL 9 családból, **X11** munkamenettel (bejelentkezéskor: fogaskerék, majd X11 / Xorg)
- **saját, érvényes ZBrush-licenc** és a Maxon-fiókod
- a Maxon App **windowsos** változata, a [Maxon saját oldaláról](https://www.maxon.net/en/downloads)
- ennek a csomagnak a **[legújabb kiadása](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)**, kicsomagolva. Csak erről a GitHub-oldalról töltsd le; [így ellenőrizheted a zipet](DETAILS_HU.md#eredeti-e-a-zip)

A képeken angol az ablak; a bal felső sarokban magyarra válthatod.

## 1. Indítsd el a telepítőt

Nyisd meg a kicsomagolt mappát, és kattints duplán erre: **Install Wine for ZBrush**.

<img src="setup/01-start-the-setup.png" alt="A kicsomagolt mappa, bejelölve az indítandó fájl" width="620">

**Ha a dupla kattintásra nem történik semmi,** próbáld ezeket, ebben a sorrendben:

1. **Engedélyezd a futtatását:** jobb klikk az **Install Wine for ZBrush** fájlra → *Tulajdonságok* → *Jogosultságok* → kapcsold be: *Fájl végrehajtásának engedélyezése programként*. Utána kattints rá újra duplán.
2. **Indítsd helyette a `setup.sh`-t,** ugyanazt az ablakot nyitja meg:
   - a *Fájlok* programban (GNOME): jobb klikk a `setup.sh`-ra → *Futtatás programként*
   - *Nemóban*: dupla kattintás a `setup.sh`-ra → *Futtatás terminálban*
3. **Terminálból:** jobb klikk a mappában egy üres helyre → *Megnyitás terminálban*, írd be ezt, és nyomj Entert:
   ```sh
   sh setup.sh
   ```

Ha megnyílt egy terminálablak, hagyd nyitva, amíg a telepítés be nem fejeződik.

## 2. Válaszd a Maxon Appot

Ha hiányzik a Bottles vagy a Flatpak, a telepítő először azt teszi fel (a Flatpak kéri a jelszavad, a Bottles pedig nagy letöltés). A Bottlesnél választhatsz: *Csak nekem* (jelszó nélkül) vagy *Mindenkinek* a gépen.

Az **A Maxon Appal** sorban kattints a **Tovább…** gombra.

<img src="setup/02-setup-window.png" alt="A telepítőablak első oldala" width="420">

**Már van ZBrushod a Bottlesben?** A telepítő felismeri és kiírja, de nem nyúl hozzá. Csak akkor történik vele valami, ha a mellette lévő gombra vagy a kukára kattintasz. Az új ZBrush saját, külön bottle-be kerül.

**Mi mit csinál ebben az ablakban:**

| Ez a gép | Mit csinál |
|---|---|
| **Bottles** | Mutatja, hogy a Bottles, vagyis a ZBrusht futtató program telepítve van |
| **SELinux** | A RHEL család (RHEL, Rocky Linux, AlmaLinux) beépített védelme. Megnézi, hogy letiltja-e a Wine-t. Ha igen, az *Engedélyezés…* megoldja (kéri a jelszavad). Más disztribúción más védelem lehet, pl. Ubuntun AppArmor; azt a telepítő nem ellenőrzi, és az Ubuntu nem támogatott |
| **Memóriakorlát** | Ha alacsony, a ZBrush nagy modelleknél összeomolhat. A *Beállítás…* megemeli (kéri a jelszavad). RAM-ot nem foglal |
| **X11** | Ellenőrzi a munkamenetedet. Wayland alatt csak figyelmeztet |
| **Szabad hely** | Kb. 15 GB ajánlott |

| ZBrush, ami már a Bottlesben van | Mit csinál |
|---|---|
| **Javítás** | Újra felteszi a Wine-javításokat arra a ZBrushra, pl. egy Bottles-frissítés után. Ha még nincs rajta javítás, a gomb neve *Javítások telepítése* |
| **Kuka** | Csak a javításokat, a menüpontot és az ikonokat szedi le. A ZBrush és a fájljaid megmaradnak |

| Új ZBrush | Mit csinál |
|---|---|
| **A Maxon Appal** | Ez az útmutató: bejelentkezel a Maxon Appba, és onnan telepíted a ZBrusht |
| **A ZBrush saját telepítőjével** | Ha van a Maxontól ZBrush-telepítőd (`.exe`): [lásd lentebb](#a-zbrush-saját-telepítőjével) |

| Beállítások | Mit csinál |
|---|---|
| **Később jöjjön a „nem válaszol” ablak** | A GNOME 5 helyett 20 másodpercet vár, mielőtt kiírja, hogy egy program nem válaszol. Minden programra érvényes |
| **Mappák, amiket a ZBrush elérhet** | Melyik mappáidat láthatja a Bottles. A Bottles minden programjára érvényes: [lásd lentebb](#mappák-amiket-a-zbrush-elérhet) |

### Mappák, amiket a ZBrush elérhet

Mindkét útra érvényes: a Maxon Appból és a saját telepítőjével feltett ZBrushra is. Ha a modelljeid egy ilyen mappában vannak, érdemes már most beállítani. A telepítés végén is megteheted.

Az első oldalon a *Kiválasztás…* (vagy az utolsó oldalon a gomb) megnyit egy listát. Kapcsold be vagy ki az Asztal, Dokumentumok, Letöltések és Képek mappát, vagy adj hozzá saját mappát, aztán kattints a *Mentésre*. Kezdetben semmi nincs hozzáadva. Ami be van kapcsolva, azt nemcsak a ZBrush, hanem a Bottles minden programja olvashatja, módosíthatja és törölheti. Hálózati meghajtót (NAS), a teljes saját mappádat, rejtett mappát és rendszermappát nem lehet hozzáadni. Később bármikor átállíthatod.

## 3. Töltsd le a Maxon Appot, és válaszd ki a fájlt

> **A Maxon Appot csak a hivatalos forrásból töltsd le.** A **windowsos** változat kell. Máshonnan származó példányt ne használj: a telepítő nem tudja ellenőrizni, hogy egy fájl eredeti-e, csak a kipróbált verziót ismeri fel.

Kattints a **Kiválasztás…** gombra, és keresd meg a Maxon App `.exe` fájlját, bárhová is mentetted. Utána kattints a **Telepítésre**. Addig semmi sem indul el.

<img src="setup/03-maxon-app-setup.png" alt="A telepítőablak Maxon App oldala" width="420">

**Mi fog történni, részletesen:**

| # | Lépés | Mit csinál | A te dolgod |
|---|---|---|---|
| 1 | **Saját Wine-másolat** | A Wine futtatja a windowsos programokat Linuxon. Ha a szükséges verzió (soda-11.0-10) hiányzik, a Bottlesen keresztül letölti. A telepítő saját másolatot készít belőle `soda-11.0-10-maxon` néven, és csak erre teszi rá a Wine-javításokat. Az eredeti és a többi programod Wine-ja marad, ami volt | Semmi |
| 2 | **Saját bottle: Maxon** | A bottle egy elkülönített mappa, ami a benne lévő programoknak egy kis Windowsnak látszik. Ide kerül a Maxon App és a ZBrush. A többi bottle-höz, és az azokban lévő ZBrushhoz nem nyúl | Semmi, kb. egy perc |
| 3 | **Microsoft WebView2** | A Maxon App ablaka valójában egy weboldal, és ezt a WebView2 rajzolja ki. A microsoft.com-ról töltődik le (kb. 300 MB), és csak ebbe a bottle-be települ. Nélküle a Maxon telepítője félúton leáll | Semmi |
| 4 | **Maxon App** | Elindul a Maxon saját telepítője, abból a fájlból, amit kiválasztottál. A telepítő nem módosítja | Végigkattintod (4. lépés) |
| 5 | **Menüpontok** | Az alkalmazásmenüben megjelenik a *Maxon App* és a *Maxon App: javítás, eltávolítás*. Ezek a program egy másolatát indítják innen: `~/.local/share/wine-for-zbrush`, ezért a letöltött mappát később törölheted | Semmi |
| 6 | **Wine-javítások** | Segédfájlok és beállítások ebben a bottle-ben: nem marad fehér az ablak, működik a bejelentkezés és a licenc, a tollnyomás és az asztalod saját fájlválasztója. A Maxon egyetlen fájlját sem módosítja. Az ablak minden javítást kiír, azt is, mit csinált | Semmi |
| 7 | **ZBrush** | Ezt nem a telepítő teszi fel, hanem te, a Maxon Appban. Ha kész, magától megnyílik egy ablak, és a ZBrushra is felteszi a javításokat | Te telepíted (7. lépés) |

Ha félúton valami nem sikerül, elindíthatod újra: a telepítő törli a saját, félbemaradt `Maxon` bottle-jét, és elölről kezdi.

## 4. Kattints végig a Maxon telepítőjén

Megnyílik a Maxon saját telepítője. Kattints a **Next** gombra, amíg el nem kezd másolni.

<img src="setup/04-maxon-installer.png" alt="A Maxon saját telepítője" width="700">

*Az „Install service with elevated rights” a képen be van pipálva. A Maxon saját szövege szerint erre általában nincs szükség.*

<img src="setup/05-maxon-installer-progress.png" alt="A Maxon telepítője másol" width="700">

A végén kattints a **Finish** gombra. Ha a Maxon App már most megnyílik, a telepítő bezárja, mert a Wine-javítások csak ezután jönnek.

<img src="setup/06-maxon-installer-finished.png" alt="A Maxon telepítőjének utolsó oldala" width="700">

## 5. Indítsd el a Maxon Appot

A telepítő felteszi a javításokat, és mindegyiket kiírja. Kattints a **Maxon App indítása** gombra.

<img src="setup/07-maxon-app-ready.png" alt="A Maxon App kész" width="700">

## 6. Jelentkezz be

Jelentkezz be a saját Maxon-fiókoddal. Ez a Maxon saját oldala, a jelszavadat a csomag nem kezeli.

<img src="setup/08-sign-in.png" alt="A Maxon bejelentkező oldala" width="700">

## 7. Telepítsd a ZBrusht

Kattints a ZBrushnál az **Install** gombra. A mellette lévő kis nyíllal másik verziót választhatsz.

<img src="setup/09-install-zbrush.png" alt="A ZBrush a Maxon Appban, az Install gombbal" width="700">

Magától megnyílik egy második ablak, ami mutatja, mi történik. A telepítést a Maxon Appban vezérled. Letöltés közben az ablak 0 MB-ot mutathat; a valódi haladást a Maxon App mutatja.

<img src="setup/10-zbrush-downloading.png" alt="A ZBrush letöltése" width="800">

Ha azt írja, hogy **ZBrush is ready**, a javítások fent vannak. A Maxon Appban látod, hogy a licenced hozzá van-e rendelve ehhez a géphez.

<img src="setup/11-zbrush-ready.png" alt="A ZBrush kész" width="800">

## 8. Indítsd el a ZBrusht

Indítsd az alkalmazásmenüből, a dokkról vagy a Maxon Appból. Utána kapcsold be: **Preferences → Tablet → Use Tablet**, különben a tollnak nincs nyomása.

A frissítés ugyanígy megy: frissítsd a ZBrusht a Maxon Appban, és az ablak újra felteszi a javításokat.

---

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

## Javítás vagy eltávolítás

Az alkalmazásmenüben a *Maxon App: javítás, eltávolítás*. A *Javítás* ugyanabban a bottle-ben dolgozik, így a licenced megmarad. Az *Eltávolítás* a menüpontokat, az ikonokat és ezt a programot szedi le; a bottle a Maxon Appal és a ZBrushsal megmarad, amíg a Bottlesben nem törlöd.

A másik bottle-ben már meglévő ZBrushodhoz nem nyúl, és a dupla kattintás is annál marad. Ha nincs másik, a Maxon Appból telepített ZBrush kapja meg.

A telepítőablak megtalálja a Bottlesben már meglévő ZBrusht is, és azt meg tudja **javítani** (pl. egy Bottles-frissítés után), vagy el tudja **távolítani** a javításokat.

## A ZBrush saját telepítőjével

Ha a ZBrush saját telepítője (`.exe`) van meg neked, az első oldalon az **A ZBrush saját telepítőjével** utat válaszd. Az ablak letölti a megfelelő Wine-t, létrehoz egy bottle-t, telepíti a Visual C++-t, megnyitja a ZBrush saját telepítőjét, amin te kattintasz végig, aztán felteszi a [javításokat](../README_HU.md#a-zbrush-hibái-és-a-javításuk). Egy lista mutatja, melyik hogyan sikerült.

## Ha valami nem sikerül

- Az első oldal a gépedet is ellenőrzi. Ha a SELinux akadályozná a Wine-t, az *Engedélyezés…* megoldja; ha alacsony a memóriakorlát, a *Beállítás…* megemeli. Mindkettő a jelszavadat kéri.
- Ha valami nem sikerül, a napló itt van: `~/.cache/wine-for-zbrush-setup.log`.
- [Ismert korlátok](DETAILS_HU.md#ismert-korlátok)
