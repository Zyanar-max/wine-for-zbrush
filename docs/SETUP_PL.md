# Jak zainstalować ZBrusha na Linuksie

[English](SETUP.md) | [Magyar](SETUP_HU.md) | **Polski**

[← Powrót do strony głównej](../README_PL.md)

Ta instrukcja instaluje ZBrusha z **Maxon App**. Wystarczy klikać, terminal nie jest potrzebny.

**Zanim zaczniesz, potrzebujesz:**

- Rocky Linux 9 lub innego systemu z rodziny RHEL 9, w sesji **X11** (przy logowaniu: koło zębate, potem X11 / Xorg)
- **własnej, ważnej licencji ZBrush** i konta Maxon
- wersji Maxon App dla systemu **Windows**, z [oryginalnej strony Maxona](https://www.maxon.net/en/downloads)
- **[najnowszego wydania](https://github.com/Zyanar-max/wine-for-zbrush/releases/latest)** tego pakietu, rozpakowanego. Pobieraj je tylko z tej strony GitHub; [jak sprawdzić plik zip](DETAILS_PL.md#czy-plik-zip-jest-oryginalny)

Okno jest po angielsku lub po węgiersku; język zmienisz w lewym górnym rogu. Ta instrukcja podaje angielskie nazwy.

## 1. Uruchom instalator

Otwórz rozpakowany folder i kliknij dwukrotnie **Install Wine for ZBrush**.

<img src="setup/01-start-the-setup.png" alt="Rozpakowany folder z zaznaczonym plikiem do uruchomienia" width="620">

**Jeśli po dwukrotnym kliknięciu nic się nie dzieje,** spróbuj po kolei:

1. **Zezwól na uruchamianie:** kliknij prawym przyciskiem **Install Wine for ZBrush** → *Właściwości* → *Uprawnienia* → włącz *Zezwolenie na wykonywanie pliku jako programu*. Potem znów kliknij dwukrotnie.
2. **Uruchom zamiast tego `setup.sh`,** otwiera to samo okno:
   - w programie *Pliki* (GNOME): prawy przycisk na `setup.sh` → *Uruchom jako program*
   - w *Nemo*: kliknij dwukrotnie `setup.sh` → *Uruchom w terminalu*
3. **Z terminala:** kliknij prawym przyciskiem puste miejsce w folderze → *Otwórz w terminalu*, wpisz to i naciśnij Enter:
   ```sh
   sh setup.sh
   ```

Jeśli otworzyło się okno terminala, nie zamykaj go do końca instalacji.

## 2. Wybierz Maxon App

Jeśli brakuje Bottles lub Flatpaka, instalator najpierw je instaluje (Flatpak prosi o hasło, a Bottles to duże pobieranie). Przy Bottles wybierasz *Only me* (tylko ja, bez hasła) albo *Everyone* (wszyscy na tym komputerze).

Obok **With the Maxon App** kliknij **Continue…**

<img src="setup/02-setup-window.png" alt="Pierwsza strona okna instalatora" width="420">

**Masz już ZBrusha w Bottles?** Instalator go znajduje i pokazuje na liście, ale go nie rusza. Coś się z nim stanie tylko wtedy, gdy klikniesz przycisk lub kosz obok niego. Nowy ZBrush trafia do własnej, osobnej butelki.

**Co jest czym w tym oknie:**

| This computer (ten komputer) | Co robi |
|---|---|
| **Bottles** | Pokazuje, że Bottles, czyli program, w którym działa ZBrush, jest zainstalowany |
| **SELinux** | Wbudowana ochrona rodziny RHEL (RHEL, Rocky Linux, AlmaLinux). Sprawdza, czy blokuje ona Wine. Jeśli tak, naprawia to *Allow…* (prosi o hasło). Inne dystrybucje mogą mieć inną ochronę, np. Ubuntu ma AppArmor; instalator jej nie sprawdza, a Ubuntu nie jest obsługiwane |
| **Memory limit** | Limit pamięci. Jeśli jest niski, ZBrush może ulec awarii przy dużych modelach. *Set…* go podnosi (prosi o hasło). Nie zajmuje RAM-u |
| **X11** | Sprawdza Twoją sesję. W sesji Wayland tylko ostrzega |
| **Free disk space** | Wolne miejsce na dysku. Zalecane jest około 15 GB |

| ZBrush already in Bottles (ZBrush, który już jest w Bottles) | Co robi |
|---|---|
| **Repair** | Ponownie nakłada poprawki Wine na tego ZBrusha, np. po aktualizacji Bottles. Jeśli nie ma on jeszcze poprawek, przycisk nazywa się *Apply fixes* |
| **Kosz** | Usuwa tylko poprawki, pozycję menu i ikony. ZBrush i Twoje pliki zostają |

| New ZBrush (nowy ZBrush) | Co robi |
|---|---|
| **With the Maxon App** | Ta instrukcja: logujesz się w Maxon App i stamtąd instalujesz ZBrusha |
| **With ZBrush's own installer** | Jeśli masz od Maxona instalator ZBrusha (`.exe`): [patrz niżej](#z-oryginalnym-instalatorem-zbrusha) |

| Ustawienia | Co robi |
|---|---|
| **Wait longer before "not responding"** | GNOME czeka 20 sekund zamiast 5, zanim poinformuje, że program nie odpowiada. Dotyczy wszystkich programów |
| **Folders ZBrush can use** | Które Twoje foldery widzi Bottles. Dotyczy wszystkich programów w Bottles: [patrz niżej](#foldery-których-może-używać-zbrush) |

### Foldery, których może używać ZBrush

Dotyczy to obu sposobów: ZBrusha z Maxon App i ZBrusha zainstalowanego oryginalnym instalatorem. Jeśli Twoje modele są w jednym z tych folderów, warto ustawić to już teraz. Możesz to zrobić także na końcu instalacji.

*Choose…* na pierwszej stronie (albo przycisk na ostatniej) otwiera listę. Włącz lub wyłącz Pulpit, Dokumenty, Pobrane i Obrazy albo dodaj własny folder, a potem kliknij *Save*. Na początku nie jest dodane nic. To, co włączysz, może czytać, zmieniać i usuwać każdy program w Bottles, nie tylko ZBrush. Nie da się dodać dysków sieciowych (NAS), całego folderu domowego, folderów ukrytych ani systemowych. Możesz tu wrócić i zmienić to w każdej chwili.

## 3. Pobierz Maxon App i wybierz plik

> **Pobieraj Maxon App tylko z oficjalnego źródła.** Potrzebna jest wersja dla systemu **Windows**. Nie używaj kopii z innych miejsc: instalator nie potrafi sprawdzić, czy plik jest oryginalny; rozpoznaje tylko przetestowaną wersję.

Kliknij **Choose…** i wskaż plik `.exe` Maxon App, gdziekolwiek został zapisany. Potem kliknij **Install**. Wcześniej nic się nie uruchamia.

<img src="setup/03-maxon-app-setup.png" alt="Strona Maxon App w oknie instalatora" width="420">

**Co się stanie, szczegółowo:**

| # | Krok | Co robi | Twoje zadanie |
|---|---|---|---|
| 1 | **A separate copy of Wine** (osobna kopia Wine) | Wine uruchamia programy Windows na Linuksie. Jeśli brakuje potrzebnej wersji (soda-11.0-10), jest pobierana przez Bottles. Instalator robi z niej własną kopię o nazwie `soda-11.0-10-maxon` i tylko na nią nakłada poprawki Wine. Oryginał i Wine innych programów pozostają bez zmian | Nic |
| 2 | **A separate bottle: Maxon** (osobna butelka) | Butelka to wydzielony folder, który dla programów w środku wygląda jak mały Windows. Trafiają tu Maxon App i ZBrush. Inne butelki i ZBrush, który w nich jest, pozostają nietknięte | Nic, około minuty |
| 3 | **Microsoft WebView2** | Okno Maxon App to tak naprawdę strona internetowa, a rysuje ją WebView2. Jest pobierany z microsoft.com (około 300 MB) i instalowany tylko w tej butelce. Bez niego instalator Maxona przerywa pracę w połowie | Nic |
| 4 | **Maxon App** | Uruchamia się oryginalny instalator Maxona z wybranego przez Ciebie pliku. Nasz instalator go nie zmienia | Przechodzisz przez niego (krok 4) |
| 5 | **Menu entries** (pozycje menu) | W menu aplikacji pojawiają się *Maxon App* i *Maxon App: repair or remove*. Uruchamiają kopię tego programu z `~/.local/share/wine-for-zbrush`, więc pobrany folder można później usunąć | Nic |
| 6 | **Wine fixes** (poprawki Wine) | Pliki pomocnicze i ustawienia w tej butelce: okno nie pozostaje białe, działa logowanie i licencja, nacisk pióra i okno wyboru plików Twojego środowiska. Żaden plik Maxona nie jest zmieniany. Okno wymienia każdą poprawkę i to, co zrobiła | Nic |
| 7 | **ZBrush** | Nie instaluje go nasz instalator, tylko Ty, w Maxon App. Gdy skończysz, samo otworzy się okno i nałoży poprawki także na ZBrusha | Instalujesz go (krok 7) |

Jeśli coś przerwie instalację w połowie, możesz zacząć jeszcze raz: instalator usuwa własną, niedokończoną butelkę `Maxon` i zaczyna od początku.

## 4. Przejdź przez instalator Maxona

Otwiera się oryginalny instalator Maxona. Klikaj **Next**, aż zacznie kopiować pliki.

<img src="setup/04-maxon-installer.png" alt="Oryginalny instalator Maxona" width="700">

*Na zrzucie ekranu opcja „Install service with elevated rights” jest zaznaczona. Według opisu samego Maxona zwykle nie jest potrzebna.*

<img src="setup/05-maxon-installer-progress.png" alt="Instalator Maxona kopiuje pliki" width="700">

Na końcu kliknij **Finish**. Jeśli Maxon App otworzy się już teraz, instalator go zamknie, bo poprawki Wine są nakładane dopiero potem.

<img src="setup/06-maxon-installer-finished.png" alt="Ostatnia strona instalatora Maxona" width="700">

## 5. Uruchom Maxon App

Instalator nakłada poprawki i wymienia każdą z nich. Kliknij **Start the Maxon App**.

<img src="setup/07-maxon-app-ready.png" alt="Maxon App jest gotowy" width="700">

## 6. Zaloguj się

Zaloguj się na własne konto Maxon. To strona samego Maxona; ten pakiet nie przetwarza Twojego hasła.

<img src="setup/08-sign-in.png" alt="Strona logowania Maxona" width="700">

## 7. Zainstaluj ZBrusha

Kliknij **Install** przy ZBrushu. Mała strzałka obok służy do wyboru innej wersji.

<img src="setup/09-install-zbrush.png" alt="ZBrush w Maxon App z przyciskiem Install" width="700">

Samo otwiera się drugie okno i pokazuje, co się dzieje. Instalacją sterujesz w Maxon App. Podczas pobierania okno może pokazywać 0 MB; prawdziwy postęp pokazuje Maxon App.

<img src="setup/10-zbrush-downloading.png" alt="Pobieranie ZBrusha" width="800">

Gdy pojawi się **ZBrush is ready**, poprawki są nałożone. W Maxon App widać, czy licencja jest przypisana do tego komputera.

<img src="setup/11-zbrush-ready.png" alt="ZBrush jest gotowy" width="800">

## 8. Uruchom ZBrusha

Uruchom go z menu aplikacji, z doku albo z Maxon App. Potem włącz **Preferences → Tablet → Use Tablet**, inaczej pióro nie będzie miało nacisku.

Aktualizacje działają tak samo: zaktualizuj ZBrusha w Maxon App, a okno ponownie nałoży poprawki.

---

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

## Naprawa lub usunięcie

*Maxon App: repair or remove* w menu aplikacji. *Repair* działa w tej samej butelce, więc licencja zostaje. *Remove* usuwa pozycje menu, ikony i ten program; butelka z Maxon App i ZBrushem zostaje, dopóki nie usuniesz jej w Bottles.

ZBrush, którego masz już w innej butelce, pozostaje nietknięty i to on nadal otwiera pliki ZBrusha po dwukrotnym kliknięciu. Jeśli innego nie masz, przejmuje to ZBrush z Maxon App.

Okno instalatora znajduje też ZBrusha, którego masz już w Bottles, i potrafi go **naprawić** (*Repair*, np. po aktualizacji Bottles) albo **usunąć** poprawki (przycisk kosza).

## Z oryginalnym instalatorem ZBrusha

Jeśli masz oryginalny instalator ZBrusha (`.exe`), wybierz na pierwszej stronie **With ZBrush's own installer**. Okno pobiera właściwą wersję Wine, tworzy butelkę, instaluje Visual C++, otwiera oryginalny instalator ZBrusha, przez który przechodzisz samodzielnie, i nakłada [poprawki](../README_PL.md#problemy-zbrusha-i-ich-rozwiązania). Lista pokazuje, jak poszła każda z nich.

## Jeśli coś pójdzie nie tak

- Pierwsza strona sprawdza też komputer. Jeśli SELinux blokowałby Wine, naprawia to *Allow…*; jeśli limit pamięci jest niski, podnosi go *Set…*. Oba proszą o hasło.
- Jeśli coś pójdzie nie tak, dziennik jest tutaj: `~/.cache/wine-for-zbrush-setup.log`.
- [Znane ograniczenia](DETAILS_PL.md#znane-ograniczenia)
