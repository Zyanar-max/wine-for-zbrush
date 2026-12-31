# Wine for ZBrush with Maxon App

[English](README.md) | [Magyar](README_HU.md) | **Polski**

**ZBrush** na RHEL 9 i zgodnych systemach Linux (Rocky Linux, AlmaLinux), w sesji X11, gotowy po kilku kliknięciach. Okno instalatora instaluje wszystko, czego ZBrush potrzebuje (**Bottles**, właściwą wersję Wine, Visual C++), uruchamia oryginalny instalator ZBrusha i naprawia to, co samo w Wine nie działa: nacisk pióra, rozrywanie obrazu, okna plików, ikony i inne. Terminal nie jest potrzebny.

> [!IMPORTANT]
> **Potrzebujesz własnej, ważnej licencji ZBrush od Maxona.** Każdy może ją uzyskać na [maxon.net](https://www.maxon.net/en/zbrush).
>
> - **Ten projekt naprawia tylko stronę Wine.** Modyfikuje osobną kopię Wine oraz dodaje kilka plików pomocniczych i ustawień, aby ZBrush i Maxon App działały na Linuksie.
> - **Nie zmienia żadnego pliku Maxona.** Lista zmian: [Co zmienia](#co-zmienia), a kod źródłowy jest w folderze `src`.
> - **Nie zawiera oprogramowania Maxona:** ani ZBrusha, ani Maxon App, ani licencji, ani numeru seryjnego. Oryginalny instalator Maxona pobierasz samodzielnie.
> - **Nie omija ani nie zastępuje licencjonowania.** Logujesz się i aktywujesz licencję w oknach Maxona, tak jak w Windows. Scrackowane kopie nie są obsługiwane.
>
> To nieoficjalny projekt, niepowiązany z firmą Maxon i przez nią niezatwierdzony. ZBrush i Maxon są znakami towarowymi ich właściciela. Projekt powstał na własny użytek.

## Problemy Maxon App i ich rozwiązania

| # | Problem w Maxon App pod Wine | Rozwiązanie |
|---|---------|-----|
| 1 | Logowanie się nie udaje: serwer Maxona odpowiada *400 Bad Request*, bo Wine wysyła typ żądania małymi literami | `winhttp.dll` wysyła go wielkimi literami, tak jak Windows ([błąd Wine 61095](https://bugs.winehq.org/show_bug.cgi?id=61095)) |
| 2 | Logowanie się nie kończy, bo Wine odrzuca żądania z pustym wierszem w nagłówku i w ogóle ich nie wysyła | `winhttp.dll` usuwa puste wiersze ([błąd Wine 61096](https://bugs.winehq.org/show_bug.cgi?id=61096)) |
| 3 | Po zalogowaniu strona zatrzymuje się na *„Waiting for Maxon App”*: Wine ignoruje własne linki `mxapp://` tej aplikacji | Linki są zarejestrowane tam, gdzie Wine je znajduje |
| 4 | Instalator Maxona przerywa pracę w połowie, a Maxon App pokazuje potem tylko kręcące się kółko, bo brakuje Microsoft WebView2 | WebView2 jest instalowany jako pierwszy |
| 5 | Okno pozostaje puste: część WebView2 odpowiedzialna za rysowanie ulega awarii | WebView2 rysuje przez Vulkan (ustawienie dotyczy tylko WebView2) |
| 6 | Strona jest rysowana w złym miejscu, na pasku tytułu | Poprawka Wine (winex11) |
| 7 | Okno robi się białe, gdy zasłoniło je inne okno, albo po uruchomieniu pozostaje czarne | Poprawka Wine (winex11), a `winhttp.dll` prosi stronę o ponowne narysowanie |
| 8 | W GNOME okno ma pasek tytułu w stylu Windows | Poprawka Wine (winex11): ramkę rysuje Twoje środowisko graficzne |
| 9 | Maxon App i ZBrush mają w doku jedną wspólną ikonę | Poprawka Wine (winex11): każdy program ma własną |
| 10 | ZBrush zainstalowany lub zaktualizowany przez Maxon App nie ma żadnej z poprawek | Po każdej instalacji poprawki są nakładane automatycznie, a okno pokazuje każdą z nich |
| 11 | Maxon App rysuje w tle, gdy Ty rzeźbisz | Gdy ZBrush działa, a Maxon App nie jest używany, po 8 sekundach zostaje zminimalizowany; kliknij go, a wróci |

Żaden plik Maxona nie jest zmieniany. Czego nie naprawiono: patrz [Znane ograniczenia](#znane-ograniczenia).

## ZBrush z Maxon App

*Nowość w 2.1: przetestowano na obu komputerach [poniżej](#testowane-na).*

![Okno instalatora instaluje Maxon App](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/maxon-app-setup.png)

![Maxon App instaluje ZBrusha, a okno to pokazuje](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-from-maxon-app.png)

![ZBrush 2026.2.1 na Linuksie](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026.png)

1. Otwórz okno instalatora ([jak](#instalacja-okno-instalatora)) i kliknij *Continue…* obok **With the Maxon App**. Otworzy się drugie okno. Wymienia wszystko, co zostanie zrobione, i nic się nie zaczyna, dopóki nie klikniesz *Install*.
2. Pobierz wersję Maxon App dla systemu **Windows** ze [strony Maxona](https://www.maxon.net/en/downloads) (jest do tego przycisk) i wskaż pobrany plik, gdziekolwiek został zapisany. Instalator nigdy nie pobiera Maxon App za Ciebie.
3. Kliknij *Install*. Powstanie osobna butelka (bottle) o nazwie `Maxon` z własną kopią Wine, zostanie pobrany **Microsoft WebView2** z microsoft.com (około 300 MB; to on rysuje okno Maxon App) i otworzy się oryginalny instalator Maxona, przez który przechodzisz samodzielnie.
4. Uruchom Maxon App, zaloguj się i zainstaluj w nim ZBrusha, tak jak w Windows. Samo otworzy się okno: pokazuje pobieranie i instalację, potem po kolei nakłada poprawki na ZBrusha i przy każdej podaje, co zrobiła. To okno tylko pokazuje, co się dzieje; instalacją sterujesz w Maxon App. Aktualizacje działają tak samo.
5. Uruchamiaj ZBrusha z menu aplikacji, z doku albo z Maxon App.

ZBrush, którego masz już w innej butelce, pozostaje nietknięty i to on nadal otwiera pliki ZBrusha po dwukrotnym kliknięciu. Jeśli innego nie masz, przejmuje to ZBrush z Maxon App.

**Naprawa lub usunięcie:** *Maxon App: repair or remove* w menu aplikacji. *Repair* działa w tej samej butelce, więc licencja zostaje. *Remove* usuwa pozycje menu, ikony i ten program; butelka z Maxon App i ZBrushem zostaje, dopóki nie usuniesz jej w Bottles.

**[Pobierz najnowsze wydanie](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)**, rozpakuj je i kliknij dwukrotnie **Install Wine for ZBrush**.

> **Obsługiwane systemy: tylko X11, tylko rodzina RHEL 9.** Pakiet jest przeznaczony dla Red Hat Enterprise Linux 9 i zgodnych z nim systemów, z GNOME w sesji **X11** (przy logowaniu kliknij koło zębate i wybierz sesję X11 / Xorg). Przetestowano go na Rocky Linux 9. **Wayland nie jest obsługiwany**, także przez XWayland, a inne dystrybucje nie są celem projektu. W sesji Wayland okno instalatora tylko ostrzega; zainstalować można, ale na własne ryzyko.

> **To projekt zrobiony na potrzeby mojego własnego komputera, udostępniany taki, jaki jest. Nie ma wsparcia technicznego, więc proszę nie pisać do mnie w jego sprawie.** Jeśli u Ciebie nie działa, przycisk kosza w oknie instalatora (albo `sh install.sh --uninstall`) usuwa poprawki. Używasz na własne ryzyko.
>
> Vibe coding z [Claude](https://claude.com/claude-code) (Claude Code): błędy Wine zostały znalezione i poprawione, a okno plików, instalator i okno instalatora napisane w rozmowie z Claude.

| # | Problem | Rozwiązanie |
|---|---------|-----|
| 1 | Nacisk pióra przestaje działać po dotknięciu myszy | Poprawka Wine (winex11) |
| 2 | Nacisk pióra przestaje działać po otwarciu okna dialogowego (np. Import) | Poprawka Wine (wintab32) |
| 3 | Rozrywanie obrazu przy górnej krawędzi obszaru roboczego podczas obracania | Poprawka Wine (winex11) |
| 4 | Brzydkie okna Open/Import/Save/Export w stylu Windows | Używane jest okno wyboru plików Twojego środowiska (GNOME/KDE) |
| 5 | Decimation Master zawiesza się przy ok. 90% albo ulega awarii, lub duże modele obracają się wolno, bo ZBrush używa tylko **jednego** rdzenia procesora | Sprawdza Microsoft `vcomp140` i ustawienie DLL. Jeśli ta wersja używa pod Wine tylko jednego rdzenia, ZBrush dostaje dobrą kopię, którą sam ze sobą przynosi |
| 6 | *„ZBrush is not responding”* po 5 s podczas wczytywania | GNOME czeka 20 s, dla wszystkich programów (w oknie instalatora domyślnie włączone, można wyłączyć) |
| 7 | Pliki ZBrusha (.ztl, .zpr, .zbp, .zmt, .zsc…) wyglądają jak pusta kartka i się nie otwierają | Własne ikony plików ZBrusha, a dwukrotne kliknięcie otwiera je w ZBrushu. Jeśli otwarty folder nadal pokazuje puste kartki, odśwież menedżer plików (F5) |
| 8 | Okna komunikatów (*„Save changes before closing?”*) wyglądają jak w Windows 95 | Okna komunikatów GNOME, na środku ZBrusha |
| 9 | Brak pozycji w menu, a działający ZBrush ma w doku ikonę Bottles | Pozycja w menu z ikoną ZBrusha (jeśli już ją masz, zostaje i jest tylko kierowana przez program uruchamiający), tylko jeden ZBrush naraz i własna ikona ZBrusha w doku |
| 10 | Pliki ZBrusha (ZBrushes, ZProjects, ZStartup…) leżą głęboko w ukrytym folderze | Link **ZBrush** w `~/Applications`, który otwiera folder programu ZBrush |
| 11 | *„failed to set protection”* przy uruchamianiu programu (SELinux, domyślnie włączony w RHEL i Rocky) | Sprawdza ustawienie SELinux; okno instalatora może je poprawić jednym przyciskiem, a `install.sh` podaje polecenie |
| 12 | Nowe butelki używają wolniejszej, domyślnej synchronizacji Wine | Włącza **fsync**, jeśli obsługuje go jądro (Linux 5.16+, Rocky/RHEL 9). Zmieniana jest tylko wartość domyślna, Twój własny wybór zostaje |

## Instalacja: okno instalatora

1. Pobieraj plik zip wydania tylko z tej strony GitHub (jak go sprawdzić: [Czy plik zip jest oryginalny?](#czy-plik-zip-jest-oryginalny)), rozpakuj go i kliknij dwukrotnie **Install Wine for ZBrush** (niebieska ikona). To malutki program, który tylko uruchamia `setup.py`; jego źródło jest w `src/launcher`. W terminalu: `sh setup.sh`.
2. Instalowane jest to, czego brakuje: Flatpak (prosi o hasło) i [Bottles](https://usebottles.com) z Flathub (duże pobieranie). Przy Bottles wybierasz *Only me* (tylko ja, bez hasła) albo *Everyone* (wszyscy na tym komputerze). To, co już masz, jest pomijane.
3. W części *New ZBrush* wybierz jeden z dwóch sposobów:
   - **With the Maxon App** (nowsze wersje ZBrusha są dostępne tylko tam): patrz [wyżej](#zbrush-z-maxon-app).
   - **With ZBrush's own installer** (`.exe`), jeśli go masz. Okno pobiera właściwą wersję Wine, tworzy butelkę, instaluje Visual C++, otwiera oryginalny instalator ZBrusha, przez który przechodzisz samodzielnie, i nakłada wszystkie powyższe poprawki. Lista pokazuje, jak poszła każda poprawka, i zostaje na ostatniej stronie.
4. Uruchom ZBrusha z menu aplikacji i włącz **Preferences → Tablet → Use Tablet** (patrz [niżej](#ustaw-to-samodzielnie-w-zbrushu-po-instalacji)).

Pierwsza strona sprawdza też komputer. Jeśli SELinux blokowałby Wine, naprawia to *Allow…*; jeśli limit pamięci jest niski, podnosi go *Set…*. Oba proszą o hasło.

**Foldery, których może używać ZBrush:** *Choose…* na pierwszej stronie (albo przycisk na ostatniej) otwiera listę. Włącz lub wyłącz Pulpit, Dokumenty, Pobrane i Obrazy albo dodaj własny folder, a potem kliknij *Save*. Na początku nie jest dodane nic. To, co włączysz, może czytać, zmieniać i usuwać każdy program w Bottles, nie tylko ZBrush. Nie da się dodać dysków sieciowych (NAS), całego folderu domowego, folderów ukrytych ani systemowych. Możesz tu wrócić i zmienić to w każdej chwili.

Instalator nie potrafi sprawdzić, czy wybrany plik jest oryginalny; po sumie kontrolnej rozpoznaje tylko przetestowaną wersję Maxon App. Używaj tylko tego, co samodzielnie pobierzesz z maxon.net.

Okno jest po angielsku lub po węgiersku; język zmienisz w lewym górnym rogu.

Znajduje też ZBrusha, którego masz już w Bottles, i potrafi go **naprawić** (*Repair*, np. po aktualizacji Bottles) albo **usunąć** poprawki (przycisk kosza).

**Maxon App, ZBrush i licencja nie są częścią pakietu.** Potrzebujesz oryginalnego instalatora Maxona i własnej, ważnej licencji. Logujesz się i aktywujesz licencję samodzielnie, w oknach Maxona; hasło wpisujesz na stronie Maxona, a ten pakiet go nie przetwarza i nie rusza licencji.

**Co przechodzi przez ten pakiet podczas logowania (tylko jeśli instalujesz przez Maxon App):** Maxon App, jego usługa działająca w tle i ZBrush wysyłają żądania sieciowe przez mały plik `winhttp.dll` z tego pakietu, bo naprawia on w nich dwie rzeczy, które Wine robi źle. W tych żądaniach jest Twój token logowania (hasła w nich nie ma). DLL nie zapisuje go, nie rejestruje i nigdzie indziej nie wysyła, nie zmienia też szyfrowania (HTTPS) ani jego sprawdzania. Źródło jest w `src/winhttp`. Maxon App utrzymuje zalogowanie dzięki danym zapisanym w butelce; Wine chroni takie dane słabiej niż Windows, więc nie uruchamiaj w Bottles programów, którym nie ufasz.

Jeśli coś pójdzie nie tak, dziennik jest tutaj: `~/.cache/wine-for-zbrush-setup.log`.

### Czy plik zip jest oryginalny?

Strona wydania podaje sumę kontrolną SHA-256 pliku zip, zawiera ją też plik `.sha256` obok niego. Jeśli chcesz sprawdzić pobrany plik, otwórz terminal w folderze z oboma plikami i uruchom `sha256sum -c wine-for-zbrush-2.1.3.zip.sha256`. Musi się pojawić `OK` (po polsku `DOBRZE`). To nie jest obowiązkowe.

### Przed czym ten pakiet nie chroni

Bottles jako Flatpak trzyma programy Windows z dala od większości Twoich plików, ale nie jest to pełna ochrona. Warto wiedzieć:

- **Nic nie skanuje pobranych plików.** Linux nie ma wbudowanego odpowiednika Windows Defendera ani SmartScreen. Wtyczki ZBrusha to programy: bierz je tylko ze źródeł, którym ufasz. Pędzel, alpha ani obraz nigdy nie jest plikiem `.exe`, `.scr`, `.bat`, `.lnk` ani `.msi`.
- **Internet:** ZBrush, jego wtyczki i każdy inny program w Bottles mogą łączyć się z siecią. Zwykła zapora filtruje tylko połączenia przychodzące, a nie te.
- **Foldery, na które pozwolisz:** szkodliwy program w Bottles mógłby czytać, zmieniać, usuwać lub wysyłać pliki, które w nich są. Nie trzymaj tam faktur, dokumentów tożsamości ani haseł i miej kopię zapasową, do której Bottles nie sięga.
- **X11:** działający program widzi klawiaturę, schowek i ekran, także Twoich innych programów.
- **SELinux:** jeśli kliknięto *Allow…*, jedna reguła (`selinuxuser_execmod`) jest luźniejsza dla wszystkich uruchamianych przez Ciebie programów, nie tylko dla Wine. Sam SELinux pozostaje włączony. Cofnięcie: `sudo setsebool -P selinuxuser_execmod 0`, ale wtedy Wine może się nie uruchomić.
- **WebView2 (tylko z Maxon App):** jest pobierany z microsoft.com przez HTTPS. To zawsze najnowsza wersja, więc instalator nie może jej porównać ze znaną z góry sumą kontrolną.
- **Powyższa suma kontrolna** pokazuje, że plik pobrał się bez uszkodzeń. Nie pomoże, jeśli ktoś przejmie stronę GitHub i podmieni oba pliki.

## Ręcznie: `install.sh`

Jeśli masz już ZBrusha w Bottles albo wolisz terminal, `install.sh` nakłada te same poprawki. Nie instaluje Bottles ani ZBrusha i nie zmienia SELinux, limitu pamięci ani uprawnień Bottles do folderów.

### Wymagania

- [Bottles](https://usebottles.com) (Flatpak lub pakiet systemowy)
- Runner **soda-11.0-10** zainstalowany w Bottles (*Preferences → Runners*)
- ZBrush zainstalowany w butelce (przetestowano: ZBrush 2023.2)
- RHEL 9 lub zgodny system (Rocky Linux, AlmaLinux) z sesją **X11**. Wayland / XWayland nie jest obsługiwany. Przetestowano na Rocky Linux 9.8 i 9.9 z GNOME na X11.
- **SELinux (domyślnie włączony w RHEL i Rocky):** jeśli Wine się nie uruchamia albo pojawia się *„failed to set protection”*, przed instalacją ZBrusha wykonaj raz w terminalu: `sudo setsebool -P selinuxuser_execmod 1`. Pozwala to programom zmieniać własny załadowany kod, czego Wine potrzebuje; SELinux pozostaje włączony. Cofnięcie: to samo z `0`.

### Uruchomienie

1. Zamknij ZBrusha i Bottles.
2. Uruchom:
   ```sh
   sh install.sh
   ```
   Skrypt sam znajduje butelkę, w której jest `ZBrush.exe`. Jeśli masz ich więcej, użyj `sh install.sh --bottle NAZWA`.
3. Uruchom ZBrusha z menu lub z doku.

## Potem

**Nie zmieniaj w Bottles runnera tej butelki.** Jeśli to zrobisz, poprawki 1–3 przestaną działać.

**Po aktualizacji Bottles** zdarza się, że Bottles przywraca ustawienia butelki i wraca stare okno plików Wine.

W obu przypadkach kliknij **Repair** w oknie instalatora albo uruchom ponownie `sh install.sh --bottle NAZWA --yes`. Można to robić dowolną liczbę razy.

### Uruchamiaj tylko jednego ZBrusha

Jeśli uruchomisz drugiego ZBrusha, gdy jeden już działa, Bottles się zawiesi. Bottles (Flatpak) uruchamia wszystko w osobnej piaskownicy, a dwie takie sesje psują się nawzajem. Zapobiega temu program uruchamiający: `~/.local/bin/wine-for-zbrush-open` bez podanego pliku uruchamia ZBrusha, ale jeśli ZBrush już działa lub właśnie startuje, zobaczysz tylko powiadomienie.

Instalator kieruje przez niego pozycje menu ZBrusha (pliki `.desktop` w `~/.local/share/applications`, które uruchamiają ZBrusha z tej butelki), a jeśli ich nie masz, tworzy pozycję „ZBrush”. Dzięki temu uruchamianie z menu i z doku jest zabezpieczone.

Przed startem programu zamyka też martwą piaskownicę Bottles tej samej butelki, jeśli taka została: usługi Wine (services.exe, winedevice.exe, ...), które działają już bez wineservera. Inaczej następne uruchomienie może się zawiesić bez okna. Nigdy nie zamyka piaskownicy, w której działa jeszcze wineserver, program lub okno Bottles.

Uruchamianie ZBrusha przyciskiem ▶ w oknie Bottles nie jest zabezpieczone.

Powiadomienia są oznaczone jako pilne, więc GNOME pokazuje je także nad ZBrushem na pełnym ekranie. Same znikają po 4 sekundach.

## Ustaw to samodzielnie w ZBrushu (po instalacji)

Instalator tego nie zmienia, bo to ustawienia ZBrusha i każdy woli je trochę inne.

### Nacisk pióra: Use Tablet musi być WŁĄCZONE

**Preferences → Tablet → Use Tablet** musi być włączone. W Windows niektóre sterowniki tabletów (np. Xencelabs) wymagają wyłączenia, więc jeśli przenosisz konfigurację ZBrusha z Windows, opcja może być wyłączona. Pióro rysuje wtedy jak mysz, bez nacisku, choć Wine nacisk przekazuje.

### Rozmiar interfejsu (HiDPI / 4K)

Użyj ustawienia w samym ZBrushu. **Nie używaj DPI / skalowania Wine** (`LogPixels` ani opcji DPI w Bottles): powoduje w ZBrushu poważne błędy wyświetlania.

1. **Preferences → Interface → UI → Button Size**: zwiększ wartość. Na ekranie 4K 70–75 to około 150%.
2. Zapisz przez **Ctrl+Shift+I** (Store UI) i uruchom ZBrusha ponownie.

### Ostry obszar roboczy

Domyślnie dokument może być mniejszy niż obszar roboczy. ZBrush go wtedy rozciąga, więc model jest rozmyty, a przy obracaniu jest ucinany na krawędziach.

1. **Document → wyłącz Pro.** Gdy jest włączone, ZBrush przy zmianie rozmiaru zachowuje stare proporcje.
2. Ustaw **Width / Height** na rozmiar obszaru roboczego (np. 3240 × 1880 na 4K), a potem **Resize**. Jeśli obszar się wyczyści, przeciągnij model ponownie i naciśnij **T**.
3. Naciśnij **0** (Actual size), aby wyświetlać 1:1.
4. **Document → Save As Startup Doc**, aby następnym razem tak się uruchamiał.

Większy dokument to więcej pikseli do narysowania, więc obracanie będzie trochę wolniejsze. Jeśli jest za wolno, wybierz mniejszy rozmiar.

## Odinstalowanie

Kliknij przycisk kosza obok ZBrusha w oknie instalatora albo uruchom:

```sh
sh install.sh --uninstall
```

Przywraca to stary runner, oryginalny `wintab32.dll`, okna plików i komunikatów Wine oraz Twoje pozycje menu, a także usuwa link `~/Applications/ZBrush` (tylko link, nie pliki ZBrusha). Synchronizacja wraca do poprzedniego ustawienia. ZBrush, Bottles i Twoje pliki zostają. Ustawienia DLL, czas oczekiwania GNOME, ustawienie SELinux, limit pamięci i uprawnienia Bottles do folderów pozostają bez zmian.

## Co zmienia

- Tworzy runner **soda-11.0-10-zbrush**. To kopia soda-11.0-10 zrobiona z twardych dowiązań, więc nie zajmuje dodatkowego miejsca, z 3 małymi poprawkami binarnymi. Oryginalny runner pozostaje nietknięty. Przed nałożeniem poprawek skrypt sprawdza SHA-256 oryginalnych plików i dokładne bajty w każdym miejscu; jeśli cokolwiek się różni, nic nie zmienia.
- Przełącza butelkę na ten runner (`bottle.yml`; kopia zapasowa: `bottle.yml.bak-wine-for-zbrush`).
- Kopiuje poprawiony `wintab32.dll` do `system32` butelki (oryginał zostaje jako `wintab32.dll.orig`).
- Instaluje `zbfiledlg.dll` i `zbfiledlg.py` w `system32` i rejestruje je dla okien Windows *FileOpenDialog / FileSaveDialog* (`system.reg`; kopia zapasowa: `system.reg.bak-wine-for-zbrush`).
- Ustawia `vcomp140`/`vcomp120`/`vcomp110`/`vcomp100` na `native,builtin` w `user.reg`.
- Sprawdza wersję `vcomp140.dll`: według pomiarów pod Wine 14.13 używa wszystkich rdzeni procesora, a 14.40 i 14.51 tylko jednego. Jeśli jest nowsza niż 14.13, obok `ZBrush.exe` kopiowana jest wersja 14.13 z wtyczki PolyGroupIt samego ZBrusha. Odinstalowanie ją usuwa. W pakiecie nie ma żadnego pliku Microsoftu.
- Umieszcza `comdlg32.dll` i `tbmsgbox.py` obok `ZBrush.exe`, ustawia `comdlg32` na `native,builtin` tylko dla ZBrush.exe (`AppDefaults\ZBrush.exe\DllOverrides` w `user.reg`; kopia zapasowa: `user.reg.bak-wine-for-zbrush`) i usuwa `comdlg32` z listy `KnownDLLs` w `system.reg` (inaczej Wine zawsze ładuje własny).
- Typy plików `application/x-zbrush-tool` (.ztl), `application/x-zbrush-project` (.zpr) i `application/x-zbrush-file` (.zbp, .zmt, .zsc i pozostałe typy, te same, które ZBrush rejestruje w Windows), z ikonami z plików `ZData/*_extension_icons.ico` samego ZBrusha (w `~/.local/share/icons/hicolor` oraz w Twoim motywie ikon, jeśli leży w `~/.local/share/icons`, np. Papirus). Do tego ukryta pozycja „ZBrush” (`wine-for-zbrush-open.desktop` + `~/.local/bin/wine-for-zbrush-open`), która otwiera dwukrotnie kliknięte pliki w butelce. Jeśli ZBrush już działa, plik wczytuje się do niego, jak w Windows. Plik musi być w folderze, który butelka widzi. Jeśli nie jest, zamiast komunikatu ZBrusha *„Unable to open”* pojawia się powiadomienie (*„ZBrush can't see this file”*). Dostęp do folderu dasz w Flatseal lub np. przez `flatpak override --user --filesystem=xdg-desktop com.usebottles.bottles` (tylko Pulpit).
- Pozycje menu, które uruchamiają ZBrusha z tej butelki, dostają `Exec=` wskazujące na `~/.local/bin/wine-for-zbrush-open` (kopia zapasowa obok nich: `*.bak-wine-for-zbrush`), aby nie dało się przypadkiem uruchomić drugiego ZBrusha. Jeśli nie ma żadnej: pozycja „ZBrush” (`wine-for-zbrush.desktop`).
- Własna ikona w doku: GNOME pokazuje okno z Flatpaka Bottles z ikoną pozycji menu tylko wtedy, gdy nazwa jej pliku zaczyna się od `com.usebottles.bottles.`; inaczej widać ikonę Bottles. Dlatego pozycje menu dostają ten przedrostek (przypięta ikona w doku zostaje przypięta, a odinstalowanie przywraca stare nazwy) i wiersz `StartupWMClass=`, a butelka zmienną środowiskową `SteamAppId=zbrush` (w `bottle.yml`).
- Jeśli ZBrusha nie ma na liście programów butelki (`bottle.yml`), dodaje go poleceniem `bottles-cli add` samego Bottles. Wpis zostaje po odinstalowaniu.
- Tworzy link `~/Applications/ZBrush` do folderu programu ZBrush. Jeśli jest tam już coś innego o tej nazwie, zostawia to w spokoju.
- Włącza w butelce fsync (`sync:` w `bottle.yml`), tylko jeśli była ustawiona wartość domyślna Wine i obsługuje to jądro.
- Około 6 sekund po zainstalowaniu ikon ustawia uprawnienia Twoich plików ZBrusha w folderze domowym, na Pulpicie, w Dokumentach, Pobranych i Obrazach (bez podfolderów) na takie, jakie już mają. Dzięki temu otwarte okno menedżera plików pokazuje nowe ikony. Zawartość i daty się nie zmieniają.
- SELinux: `install.sh` tylko go sprawdza. Okno instalatora może włączyć `selinuxuser_execmod`, ale tylko wtedy, gdy klikniesz *Allow* i podasz hasło.
- Limit pamięci: niektóre systemy (np. Rocky 9) pozwalają programowi tylko na 65530 obszarów pamięci i przy dużych modelach ZBrush może ulec awarii. W oknie instalatora możesz wybrać `vm.max_map_count` (*Default* 65530, *Medium*, *High*, *Highest*); zmienia się tylko wtedy, gdy klikniesz *Set* i podasz hasło. To nie jest ilość RAM-u, więc *High* jest w porządku także na słabszych komputerach. Aby cofnąć, wybierz *Default*; usuwa to też `/etc/sysctl.d/90-wine-for-zbrush.conf`. Ile RAM-u używa sam ZBrush, ustawisz w ZBrushu: *Preferences → Mem*. `install.sh` tego nie rusza.

Sposób z Maxon App zmienia tylko własne rzeczy:

- Butelka **Maxon** i runner **soda-11.0-10-maxon** (też z twardych dowiązań, bez dodatkowego miejsca). Ma 3 powyższe poprawki i jeszcze 7 miejsc w `winex11.so`; lista z sumami kontrolnymi: `maxon/files/patches.json`, źródło dodanego kodu: `src/winex11`. Jeśli brakuje DXVK 3.1.1, pobiera go Bottles.
- `winhttp.dll` (źródło: `src/winhttp`) obok `Maxon.exe`, usługi Maxona i `ZBrush.exe`. Naprawia dwa rodzaje żądań sieciowych, które Wine wysyła inaczej niż Windows ([błąd Wine 61095](https://bugs.winehq.org/show_bug.cgi?id=61095), [61096](https://bugs.winehq.org/show_bug.cgi?id=61096)), i odświeża stronę Maxon App. Niczego nie zapisuje i nigdzie indziej nie wysyła.
- Ustawienia rejestru tej butelki (kopie zapasowe: `system.reg.bak-maxon`, `user.reg.bak-maxon`), a obok każdego `ZBrush.exe` te same pliki co wyżej. Żaden plik Maxona nie jest zmieniany.
- Kopia tego pakietu w `~/.local/share/wine-for-zbrush/app`: uruchamiają ją pozycje menu, więc pobrany folder można usunąć.
- Pozycje menu, ikony, typy plików (tylko jeśli nie należą do innego ZBrusha) i link w `~/Applications` do każdej wersji ZBrusha.

Szczegółowy opis błędów Wine, okna plików i okien komunikatów jest po angielsku w [README.md](README.md#the-wine-bugs).

## Testowane na

| | Workstation | Lenovo T495 |
|---|---|---|
| Procesor | AMD Ryzen 9 5900X (12 rdzeni / 24 wątki) | AMD Ryzen 5 PRO 3500U (4 rdzenie / 8 wątków) |
| RAM | 128 GB | 16 GB |
| Karta graficzna | NVIDIA GeForce RTX 3090 | AMD Radeon Vega 8 (zintegrowana) |
| Sterownik graficzny | NVIDIA 580.178.04 (open kernel module) | Mesa 26.2.8 (Flatpak) |
| Ekran | 2 × 4K (3840 × 2160), 60 Hz | 1920 × 1080 |
| Tablet | Xencelabs Pen Tablet Medium + Quick Keys (bezprzewodowo, przez odbiornik USB) | Xencelabs Pen Tablet Medium + Quick Keys (bezprzewodowo, przez odbiornik USB), ten sam |
| System | Rocky Linux 9.8 i 9.9 | Rocky Linux 9.9 |
| Testowane jądra | 5.14.0-687.59.1, 687.61.1, 741.28.1, 741.32.1, 741.35.1, 741.37.1, 741.38.1 | 5.14.0-741.38.1 |
| Środowisko | GNOME 40.10, **X11** | GNOME 40.10, **X11** |
| ZBrush | 2023.2 (licencja wieczysta) i 2026.2.1 z Maxon App | 2023.2 i 2027.1.1 z Maxon App |
| Bottles | 67.12 i 67.13 (Flatpak) | 67.12 (Flatpak) |
| Runner Wine | soda-11.0-10 → `soda-11.0-10-zbrush`, `soda-11.0-10-maxon` | soda-11.0-10 → `soda-11.0-10-zbrush`, `soda-11.0-10-maxon` |
| DXVK / VKD3D-Proton | 3.1.1 / 3.0.1 | 3.1.1 / 3.1 |
| Synchronizacja | fsync | fsync |
| Sposób instalacji | 2023.2: `install.sh`; Maxon App i 2026.2.1: okno instalatora, od zera | okno instalatora, od zera |
| Co przetestowano | 2023.2: codzienna praca; Maxon App: instalacja, logowanie i licencja; 2026.2.1: obracanie, nacisk pióra, zapisywanie, Decimation Master | 2023.2: instalacja od zera oraz to, że ZBrush się uruchamia i prosi o licencję; 2027.1.1: zainstalowany z Maxon App i sprawdzony w użyciu |

**Wacom** też powinien działać, bo błędy są w ogólnej obsłudze tabletów w Wine, ale nie został przetestowany. Nie testowano także samego RHEL, AlmaLinux ani KDE. Wayland (XWayland) i inne dystrybucje nie są obsługiwane. Instalowanie Flatpaka przez okno instalatora (na obu komputerach już był) i instalowanie Bottles dla *Everyone* nie było jeszcze sprawdzane na prawdziwym systemie.

## Autorzy grafik i znaki towarowe

Pingwin w oknie instalatora to Tux, autorzy: Larry Ewing (lewing@isc.tamu.edu) i The GIMP. Ikony ZBrusha nie ma w pakiecie; okno bierze ją z zainstalowanego ZBrusha. ZBrush jest znakiem towarowym firmy Maxon, a ten projekt nie ma z nią nic wspólnego.

## Dobrze wiedzieć

- **Bottles nie widzi wszystkich folderów.** Domyślnie Flatpak Bottles nie ma dostępu do Dokumentów, Pobranych ani Pulpitu, więc dwukrotne kliknięcie pliku ZBrusha w tych miejscach pokazuje tylko powiadomienie. Dostęp do folderu dasz w oknie instalatora (*Folders ZBrush can use*), w Flatseal lub np. przez `flatpak override --user --filesystem=xdg-documents com.usebottles.bottles`. Otwieranie i zapisywanie w samym ZBrushu działa wszędzie. Z dozwolonych folderów może korzystać każdy program w Bottles. W folderze, którego Bottles nie widzi, plik zapisany bez rozszerzenia zostawał dawniej ukryty pod nazwą `.xdp-NAZWA.ztl-XXXX`; teraz okno prosi o ponowny zapis z pełną nazwą. Jeśli brakuje Ci pliku z wcześniejszej wersji, naciśnij w folderze Ctrl+H i zmień jego nazwę.
- ***„WinTab: Tablet Services Not Available”*** przy uruchamianiu oznacza tylko, że nie jest podłączony żaden tablet. Kliknij OK.

## Znane ograniczenia

- **Maxon App, licencja:** jeśli zainstalujesz Maxon App ponownie od zera, musisz jeszcze raz przypisać licencję do tego komputera. Nie dotyczy to instalowania i aktualizowania ZBrusha w tym samym Maxon App. Zanim usuniesz stary Maxon App, zwolnij w nim licencję.
- **Maxon App, uruchamianie:** gdy otwiera się okno Maxon App, pulpit może się przez kilka sekund przycinać. Potem działa płynnie.
- **Maxon App, rozmiar pobierania:** podczas pobierania ZBrusha okno może pokazywać 0 MB. Prawdziwy postęp pokazuje Maxon App.
- **Maxon App, wersja:** przetestowano Maxon App 2027.1.1 z ZBrushem 2026.2.1 (Workstation) i 2027.1.1 (Lenovo T495). Wersji 2024 i 2025 nie sprawdzano. Inne wersje są dozwolone, ale okno informuje, że nie były testowane. Aktualizacja Maxon App może wymagać nowych poprawek.
- Tylko X11, dla rodziny RHEL 9 (patrz wyżej: obsługiwane systemy).
- Okno otwierania zaczyna od widoku *Ostatnie* zamiast od ostatniego folderu (portal GNOME w starszych systemach ignoruje folder początkowy).
- Poprawki działają tylko z runnerem **soda-11.0-10**. Inne są odrzucane (skrypt to sprawdza).
- Tylko jeden ZBrush naraz, a zabezpieczenie działa tylko wtedy, gdy uruchamiasz go przez program uruchamiający (patrz *Uruchamiaj tylko jednego ZBrusha*).
