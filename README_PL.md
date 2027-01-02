# Wine for ZBrush with Maxon App

[English](README.md) | [Magyar](README_HU.md) | **Polski**

**ZBrush** na RHEL 9 i zgodnych systemach Linux (Rocky Linux, AlmaLinux), w sesji X11, gotowy po kilku kliknięciach. Okno instalatora instaluje wszystko, czego ZBrush potrzebuje (**Bottles**, właściwą wersję Wine, Visual C++), uruchamia oryginalny instalator ZBrusha i naprawia to, co samo w Wine nie działa: nacisk pióra, rozrywanie obrazu, okna plików, ikony i inne. Terminal nie jest potrzebny.

![ZBrush 2026.2.1 i Maxon App na pulpicie Rocky Linux 9.9, z rzeźbą liczącą 101 milionów punktów](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026-desktop.jpg)

> [!IMPORTANT]
> **Potrzebujesz własnej, ważnej licencji ZBrush od Maxona.** Każdy może ją uzyskać na [maxon.net](https://www.maxon.net/en/zbrush).
>
> - **Ten projekt naprawia tylko stronę Wine.** Modyfikuje osobną kopię Wine oraz dodaje kilka plików pomocniczych i ustawień, aby ZBrush i Maxon App działały na Linuksie.
> - **Nie zmienia żadnego pliku Maxona.** Lista zmian: [Co zmienia](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#co-zmienia), a kod źródłowy jest w folderze `src`.
> - **Nie zawiera oprogramowania Maxona:** ani ZBrusha, ani Maxon App, ani licencji, ani numeru seryjnego. Oryginalny instalator Maxona pobierasz samodzielnie.
> - **Nie omija ani nie zastępuje licencjonowania.** Logujesz się i aktywujesz licencję w oknach Maxona, tak jak w Windows. Scrackowane kopie nie są obsługiwane.
>
> To nieoficjalny projekt, niepowiązany z firmą Maxon i przez nią niezatwierdzony. ZBrush i Maxon są znakami towarowymi ich właściciela. Projekt powstał na własny użytek.

![Maxon App i ZBrush 2026.2.1 obok siebie na Linuksie](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026-maxon-app.png)

![ZBrush 2026.2.1 na Linuksie](https://raw.githubusercontent.com/Zyanar-max/wine-for-zbrush/main/docs/zbrush-2026.png)

## Instalacja

1. **[Pobierz najnowsze wydanie](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)** i rozpakuj je.
2. Kliknij dwukrotnie **Install Wine for ZBrush**.
3. Postępuj zgodnie z oknem. **[Instrukcja krok po kroku ze zrzutami ekranu](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/SETUP_PL.md)**

> **Obsługiwane systemy: tylko X11, tylko rodzina RHEL 9.** Pakiet jest przeznaczony dla Red Hat Enterprise Linux 9 i zgodnych z nim systemów, z GNOME w sesji **X11** (przy logowaniu kliknij koło zębate i wybierz sesję X11 / Xorg). Przetestowano go na Rocky Linux 9. **Wayland nie jest obsługiwany**, także przez XWayland, a inne dystrybucje nie są celem projektu. W sesji Wayland okno instalatora tylko ostrzega; zainstalować można, ale na własne ryzyko.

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

Żaden plik Maxona nie jest zmieniany. Czego nie naprawiono: patrz [Znane ograniczenia](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#znane-ograniczenia).

## Problemy ZBrusha i ich rozwiązania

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

## Testowane na

| | Workstation | Lenovo T495 |
|---|---|---|
| Procesor | AMD Ryzen 9 5900X | AMD Ryzen 5 PRO 3500U |
| Karta graficzna | NVIDIA GeForce RTX 3090 | AMD Radeon Vega 8 (zintegrowana) |
| System | Rocky Linux 9, GNOME, X11 | Rocky Linux 9, GNOME, X11 |
| ZBrush | 2023.2 i 2026.2.1 z Maxon App | 2023.2 i 2027.1.1 z Maxon App |

Więcej o testach: [Testowane na](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#testowane-na).

## Więcej informacji

- **[Instrukcja instalacji ze zrzutami ekranu](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/SETUP_PL.md)**, także nacisk pióra, rozmiar interfejsu i ostry obszar roboczy
- [Znane ograniczenia](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#znane-ograniczenia)
- [Odinstalowanie](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#odinstalowanie)
- [Co zmienia na Twoim komputerze](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#co-zmienia)
- [Przed czym nie chroni](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#przed-czym-ten-pakiet-nie-chroni)
- [Ręcznie, w terminalu](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS_PL.md#ręcznie-installsh)
- [Błędy Wine od strony technicznej (po angielsku)](https://github.com/Zyanar-max/wine-for-zbrush/blob/main/docs/DETAILS.md#the-wine-bugs)

> **To projekt zrobiony na potrzeby mojego własnego komputera, udostępniany taki, jaki jest. Nie ma wsparcia technicznego, więc proszę nie pisać do mnie w jego sprawie.** Jeśli u Ciebie nie działa, przycisk kosza w oknie instalatora (albo `sh install.sh --uninstall`) usuwa poprawki. Używasz na własne ryzyko.
>
> Vibe coding z [Claude](https://claude.com/claude-code) (Claude Code): błędy Wine zostały znalezione i poprawione, a okno plików, instalator i okno instalatora napisane w rozmowie z Claude.

## Autorzy grafik i znaki towarowe

Pingwin w oknie instalatora to Tux, autorzy: Larry Ewing (lewing@isc.tamu.edu) i The GIMP. Ikony ZBrusha nie ma w pakiecie; okno bierze ją z zainstalowanego ZBrusha. ZBrush jest znakiem towarowym firmy Maxon, a ten projekt nie ma z nią nic wspólnego.
