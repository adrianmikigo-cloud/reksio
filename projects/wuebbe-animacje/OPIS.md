# Animacje logo WUEBBE GmbH — katalog wariantu

Osobny katalog wariantu Wuebbe tych samych dziesięciu szablonów uniwersalnych
51–60, które w katalogu REKSIO (`media/wideo/animacje/2026-12-23_rolki-logo/`)
występują jako demo klubu. Ten katalog **nie zmienia plików REKSIO** — ma własną
kopię silnika (`src/silnik.py`, lokalne patche ścieżek i prefiksu wyjść
`wuebbe_rolka-…`), własny `src/konfig.py` i własne tła. Schemat produkcji:
[`SCHEMAT-WUEBBE.md`](SCHEMAT-WUEBBE.md) (analogia
`projects/szablony-animacji/SCHEMAT-ANIMACJI.md`).

## Dane źródłowe (bez wymyśleń)

- **Logo:** `logo/Logo_Wuebbe.svg` — oryginał z repo `adrianmikigo-cloud/LL`
  (`wuebbe/img/Logo_Wuebbe.svg`). Do silnika znormalizowane przez
  `src/normalizuj_logo.py` do płótna 1180×1046 (`logo/logo_wuebbe_1180x1046.svg`,
  znak 1020×783 wyśrodkowany).
- **Kolory marki (z wypełnień SVG):** zieleń `#94C11F`, ciemna szarość `#575656`,
  jasna szarość `#9D9D9C` — po linearyzacji w `src/konfig.py`.
- **Teksty (tylko słowa z logo):** `TEKST_HASLO = [FORST, UND, LANDSCHAFTSPFLEGE]`,
  `TEKST_STAMP = WÜBBE`.
- **Siedziba (szablon 59): Winsen (Luhe)** — ze strony firmy `wuebbe-forst.de/kontakt`
  (Standort). Druga lokalizacja bez etykiety (brak danych o kolejnych).
- **Motywy branżowe 61–66** z oferty firmy (Gehölzpflege & Rodungsarbeiten,
  Forstwirtschaft & Energieholz, Biomasseaufbereitung & Logistik): piła, las o świcie,
  słoje drewna, liście, wzrost drzewa, korony. Tła proceduralne generuje
  `src/generuj_tla_lesne.py` → `tla/tlo_las-mgla_9x16.jpg`, `tlo_sloje_9x16.jpg`,
  `tlo_korona_9x16.jpg`, `tlo_deski_9x16.jpg` (deski pod frez 69).

## Filmy (1080×1920, 30 kl./s, bez dźwięku)

| Nr | Plik | Czas | Master | Opis | Ruchome tło |
| --- | --- | --- | --- | --- | --- |
| 51 | `wuebbe_rolka-51-countdown_v1.mp4` | 7,0 s | 4,6 MB | Countdown: liczby 3-2-1, punkty zlatują się w logo (ciemna sala) | tak |
| 52 | `wuebbe_rolka-52-vs_v1.mp4` | 7,0 s | 1,1 MB | VS / face-off: panele ciemna zieleń vs szarość, stamp VS | tak |
| 53 | `wuebbe_rolka-53-stamp_v1.mp4` | 7,0 s | 3,1 MB | Pieczęć „WÜBBE” wbija się w znak z falą uderzeniową | tak |
| 54 | `wuebbe_rolka-54-kinetic_v1.mp4` | 7,5 s | 2,8 MB | Kinetic: FORST / UND / LANDSCHAFTSPFLEGE, finał logo + stos słów | tak |
| 55 | `wuebbe_rolka-55-neon-outline_v1.mp4` | 7,0 s | 7,0 MB | Neon: kontur znaku zapala się sektorami w zieleni marki (cegła) | tak |
| 56 | `wuebbe_rolka-56-particle-assemble_v1.mp4` | 7,5 s | 4,6 MB | Tysiące punktów wiruje i osiada w znaku | tak |
| 57 | `wuebbe_rolka-57-gradient-wave_v1.mp4` | 7,5 s | 2,2 MB | Zielono-szara fala jako żywe tło, logo na wierzchu | tak |
| 58 | `wuebbe_rolka-58-minimal_v1.mp4` | 7,0 s | 1,2 MB | Minimal: powolny fade+zoom znaku, jeden sweep światła | tak |
| 59 | `wuebbe_rolka-59-mapa-pin2_v1.mp4` | 7,5 s | 2,9 MB | Dwie pinezki z logo + trasa; etykieta WINSEN (LUHE) ze strony firmy | tak |
| 60 | `wuebbe_rolka-60-sting-loop2_v1.mp4` | 3,0 s | 1,7 MB | Sting-loop: puls na beat + kwadratowe pierścienie, okres 1 s | — |
| 61 | `wuebbe_rolka-61-pila_v1.mp4` | 7,0 s | 4,4 MB | Piła: tarcza tnie kadr po skosie i wycina logo, iskry spod tarczy (tło: słoje) | tak |
| 62 | `wuebbe_rolka-62-las-mgla_v1.mp4` | 7,5 s | 2,8 MB | Las o świcie: mgła między sosnami, wschodzące słońce, logo wyłania się z mgły | tak |
| 63 | `wuebbe_rolka-63-sloje_v1.mp4` | 7,5 s | 3,2 MB | Słoje: pierścienie przyrostu rosną spod środka; logo najpierw wypalone, potem kolor marki | tak |
| 64 | `wuebbe_rolka-64-liscie_v1.mp4` | 7,5 s | 5,9 MB | Liście: wir liści osiada w kształcie logo, na finale czysty znak (tło: korona) | tak |
| 65 | `wuebbe_rolka-65-wzrost_v1.mp4` | 7,5 s | 2,9 MB | Wzrost: logo wyrasta z ziemi jak drzewo, korzenie pod ziemią, unoszący się pył światła | tak |
| 66 | `wuebbe_rolka-66-korony_v1.mp4` | 7,5 s | 3,0 MB | Korony: czarne korony z góry i dołu kadru rozsuwają się, logo w prześwicie światła | tak |
| 67 | `wuebbe_rolka-67-fraktal_v1.mp4` | 7,5 s | 3,8 MB | Fraktal: rekurencyjne drzewo rośnie gałąź po gałęzi, liście na końcach, logo w koronie | tak |
| 68 | `wuebbe_rolka-68-dym_v1.mp4` | 7,5 s | 3,7 MB | Dym biomasy: spirale dymu i zarzewia zbiegają się i kondensują w logo | tak |
| 69 | `wuebbe_rolka-69-frez_v1.mp4` | 7,5 s | 4,1 MB | Frez CNC: głowica rysuje kontur logo w deskach (pył spod frezu), potem inkrustacja kolorem | tak |
| 70 | `wuebbe_rolka-70-promienie_v1.mp4` | 7,5 s | 3,9 MB | Promienie leśne: wolumetryczne smugi światła, pył w 3 głębiach, logo zapala smuga światła | tak |
| 71 | `wuebbe_rolka-71-atrament_v1.mp4` | 7,5 s | 2,4 MB | Atrament: ciemny zielony tusz rozkwita mackami (pole szumu kątowego) i odsłania logo | tak |
| 72 | `wuebbe_rolka-72-zebnica_v1.mp4` | 7,5 s | 4,0 MB | Zębnica: przesłona z 18 zębami otwiera się na logo; stalowy pierścień zębaty w finale | tak |
| 73 | `wuebbe_rolka-73-strumien_v1.mp4` | 7,5 s | 5,4 MB | Strumień: smugi cząstek płyną spiralami pola przepływu i lądują w punktach znaku; logo z impulsem światła | tak |
| 74 | `wuebbe_rolka-74-wypalanie_v1.mp4` | 7,5 s | 4,3 MB | Wypalanie: gorące żelazo wypala logo w pniu (żar pomarańcz → ciemna czerwień), dym się unosi; finał w kolorach marki | tak |
| 75 | `wuebbe_rolka-75-orbita_v1.mp4` | 7,5 s | 5,1 MB | Orbita: pierścień drewnianych wiórów krąży po pochyłej orbicie wokół logo (przód/tył); wióry gasną w finale | tak |
| 76 | `wuebbe_rolka-76-szron_v1.mp4` | 7,5 s | 3,7 MB | Szron: dendryty kryształów narastają od krawędzi kadru do środka; logo w wolnym oknie, szron topnieje w finale | tak |
| 77 | `wuebbe_rolka-77-kalejdoskop_v1.mp4` | 7,5 s | 5,3 MB | Kalejdoskop: tekstura korony zwija się w symetryczną mandalę (remap polarny, 6 klinów); logo w przygaszonym środku | tak |
| 78 | `wuebbe_rolka-78-kropka_v1.mp4` | 7,5 s | 3,8 MB | Halftone: siatka kropek narasta falą po skosie i układa się w logo; na finale czysty znak | tak |
| 79 | `wuebbe_rolka-79-zorza_v1.mp4` | 7,5 s | 3,2 MB | Zorza: falujące wstęgi zorzy polarnej (zieleń → fiolet) nad grzbietami lasu, migoczące gwiazdy; logo w prześwicie | tak |
| 80 | `wuebbe_rolka-80-izolnie_v1.mp4` | 7,5 s | 5,6 MB | Izolinie: mapa warstwicowa z pola znaku — linie topograficzne rysują się do środka, logo wyłania się z mapy | tak |
| 81 | `wuebbe_rolka-81-odbicie_v1.mp4` | 7,5 s | 3,1 MB | Odbicie: logo nad taflą wody o zmierzchu; odbicie faluje od fal po kroplach deszczu, na finale tafla się uspokaja | tak |
| 82 | `wuebbe_rolka-82-wycinanka_v1.mp4` | 7,5 s | 1,6 MB | Wycinanka: pięć warstw płaskiej sylwetki lasu (papier) rozsuwa się w przeciwnych kierunkach i odsłania logo | tak |
| 83 | `wuebbe_rolka-83-przeciecie_v1.mp4` | 7,5 s | 7,0 MB | Przecięcie: Piła z logo rozcina zdjęcie jak deskę. Lecą wióry, a pod spodem jest nocna praca z ładowarką. Zdjęcia: forwarder, noc | `tlo_ladowarka-noc_9x16` |
| 84 | `wuebbe_rolka-84-dzien-noc_v1.mp4` | 8,5 s | 7,0 MB | Tag und Nacht: Zębatka przesuwa granicę między dniem a nocą, potem odlatuje do logo. Zdjęcia: jcb-pole, noc | `tlo_dzien-i-noc_9x16` |
| 85 | `wuebbe_rolka-85-pokos_v1.mp4` | 8,0 s | 8,6 MB | Pokos: Zgrabiarka z lotu ptaka przejeżdża przez łąkę i zostawia za sobą logo z trawy. Zdjęcia: grabie | `tlo_laka-z-drona_9x16` |
| 86 | `wuebbe_rolka-86-horyzont_v1.mp4` | 8,0 s | 5,4 MB | Za horyzontem: Litery WÜBBE wstają zza ciągnika o zachodzie, zapalają się reflektory. Zdjęcia: deere | `tlo_traktor-zachod_9x16` |
| 87 | `wuebbe_rolka-87-park-maszyn_v1.mp4` | 9,0 s | 5,2 MB | Park maszyn: Pięć prawdziwych maszyn wjeżdża po kolei do zielonego studia. Zdjęcia: jcb-pole, sennebogen, albach, noc, deere | `tlo_studio-zielone_9x16` |
| 88 | `wuebbe_rolka-88-okna_v1.mp4` | 9,0 s | 7,1 MB | Okna: Każda litera jest oknem na inne zdjęcie, kamera przejeżdża od W do E. Zdjęcia: jcb-pnie, sennebogen, zniwa, pnie, forwarder | `tlo_jesien-forwarder_9x16` |
| 89 | `wuebbe_rolka-89-zrebki_v1.mp4` | 8,5 s | 7,6 MB | Zrębki: Rębak wyrzuca 15 tysięcy zrębków, które w powietrzu układają się w logo. Zdjęcia: albach | `tlo_rebak-niebo_9x16` |
| 90 | `wuebbe_rolka-90-zmiana-biegu_v1.mp4` | 8,5 s | 7,2 MB | Zmiana biegu: Zębatka przeskakuje o ząb, a z jej środka wychodzi kolejne zdjęcie. Zdjęcia: drzewo, grabie, sennebogen, zniwa-dron, pnie, jcb-pnie | `tlo_traktor-pyl_9x16` |
| 91 | `wuebbe_rolka-91-sloje_v1.mp4` | 8,5 s | 8,7 MB | Słoje: Przekrój pnia obraca się pierścień po pierścieniu i zamienia w zdjęcia z pracy. Zdjęcia: sennebogen, zniwa | `tlo_zniwa-chmury_9x16` |
| 92 | `wuebbe_rolka-92-kolo-energii_v1.mp4` | 10,4 s | 9,8 MB | Od drzewa do energii: Drzewo, drewno, zrębki, transport: cztery zdjęcia na kole, które staje się logo. Zdjęcia: drzewo, pnie, rebak, ciezarowka | `tlo_ciezarowka-energia_9x16` |

Każdy film ma okładkę 1080×1920 w `okladki/` i podgląd 540×960 w `podgląd/`;
ruchome tła bez logo (MP4 + JPG) w `tla/ruchome/`. Arkusze kontaktowe:
`arkusz-wuebbe-51-60.jpg`, `arkusz-wuebbe-61-66.jpg`, `arkusz-wuebbe-67-72.jpg`, `arkusz-wuebbe-73-82.jpg`, `arkusz-wuebbe-83-92.jpg`, `arkusz-wuebbe-93-102.jpg`. Galeria do przeglądania i pobierania: `index.html`.

## Rolki 83–92: prawdziwe zdjęcia firmy

- **Zdjęcia** (`zdjecia/`): ze strony `wuebbe-forst.de`, skopiowane z repo
  `adrianmikigo-cloud/LL` (`wuebbe/img/`). Użytkownik potwierdził zgodę na ich
  użycie (24.12.2026). Według impressum firmy zdjęcia wymagają pisemnej zgody
  Wübbe GmbH, więc przed publikacją warto mieć ją na piśmie.
- **Przygotowanie** (`src/przygotuj_zdjecia.py`): oryginały mają 960–1500 px szerokości,
  dlatego są powiększone 2,5×. Obszar maszyny: Real-ESRGAN x4plus (BSD-3) zmieszany
  z Lanczos, reszta samo Lanczos. Napisy na maszynach porównane z oryginałami; napis na `deere`
  sieć przekręcała, więc został z samego Lanczosa. Wycięcia maszyn (`zdjecia/maski/`): ISNet, z ręczną poprawką
  dla `albach` i `sennebogen`.
- **Co jest dołożone:** niebo lub ziemia poza kadrem zdjęcia (rozciągnięte skrajne rzędy),
  mgła nad ciągnikiem `jcb-pnie`, wióry, kurz, blask lamp, zielone studio w 87 i przekrój
  pnia w 91. Zdjęcie `grabie` jest obrócone o 90°. Wszystko inne to treść zdjęć.
- **84 „Tag und Nacht”** to dwa różne miejsca i maszyny, a nie para „przed i po”.
- **Logo:** `logo/Logo_Wuebbe_weiss.svg` (biała wersja właściciela, bez zmian kształtu i kolorów).
- **Krój** w `src/`: Montserrat ExtraBold (SIL OFL 1.1).
- **Pomiar migotania** (udział kadru z co najmniej trzema błyskami na sekundę, próg 0,25,
  obraz zmniejszony do 54 px szerokości jak w poprzednich seriach): 83 0,18; 84 0,03; 85 0,23; 86 0,01;
  87 0,06; 88 0,06; 89 0,08; 90 0,11; 91 0,16; 92 0,16. Na drobniejszej skali (90 px) 83, 85 i 91
  mają 0,27, 0,32 i 0,36: to ruch wiórów, źdźbeł i słojów, a nie błyski dużych pól.
- Większe oryginały z aparatu dałyby jeszcze ostrzejszy obraz. Wystarczy podmienić pliki
  w `zdjecia/` i uruchomić skrypt ponownie.

## Rolki 93–102: kolejne zdjęcia firmy

- **Zdjęcia** (`zdjecia/`, 11 nowych): `transport`, `naczepa`, `volvo`, `droga`,
  `galezie`, `lot`, `plac`, `truk`, `pole`, `tory`, `crambo` — ze strony firmy
  (`wuebbe-forst.de`), kopie z repo `adrianmikigo-cloud/LL` (`wuebbe/img/`).
  Zgoda użytkownika na użycie: 24.12.2026. Według impressum firmy zdjęcia wymagają
  pisemnej zgody Wübbe GmbH, więc przed publikacją na Facebooku warto ją mieć.
- **Powiększenie:** samo Lanczos 4× (`src/przygotuj_zdjecia.py`, `cv2.INTER_LANCZOS4`).
  Próby z Real-ESRGAN na CPU w tym środowisku dawały NaN i rozmycie, więc zostały odrzucone.
- **Maski maszyn:** publiczny model u2netp (ONNX) — próg 0,5, domknięcie 7×7,
  odrzucenie składników mniejszych niż 0,5%. `tory` ma maskę 0,1%, więc bez wycięcia;
  `plac` 2,6% i `pole` 3,5% — wycięcia tylko pomocniczo.
- **Kadry** (`KADRY` w `src/foto.py`) są wyrównane na środek maski, żeby maszyna była
  duża i w całości. Przegląd wszystkich dziesięciu: `arkusz-wuebbe-93-102.jpg`.
- **Co jest dołożone:** smugi światła, pył i flara (93); deszcz i krople na szybie (94);
  snop reflektora i mgła (95); róża wiatrów i igła kompasu (96); dwie warstwy ruchu
  i pierwszy plan (97); para, krople i przetarty okrąg (98); świecące krawędzie
  i światło wchodzące od dołu (99); iskry (100); tęcza, mgła i krople (101);
  smugi ruchu (102). Zdjęcia pokazują różne miejsca i maszyny — to nie pary „przed i po”.
- **Logo:** `logo/Logo_Wuebbe_weiss.svg`, bez zmian kształtu i kolorów.
- **Migotanie** (ten sam pomiar co w 83–92: próg 0,25, obraz 54 px szerokości):
  93 0,00; 94 0,00; 95 0,00; 96 0,00; 97 0,00; 98 0,00; 99 0,00; 100 0,00; 101 0,00;
  102 0,00. Najwięcej ruchu ma igła kompasu w 96 (14 pikseli na sekundę), ale nie tworzy błysków.
- Większe oryginały z aparatu albo z drona dałyby ostrzejszy obraz. Wystarczy podmienić
  pliki w `zdjecia/`, uruchomić `src/przygotuj_zdjecia.py` i skrypt danej rolki.

## Rolki 103–112: dziesięć nowych efektów na zdjęciach firmy

- **Zdjęcia:** te same pliki co w 93–102 (`zdjecia/`), bez nowych pobrań; kadry
  w `KADRY` (`src/foto.py`). Przegląd: `arkusz-wuebbe-103-112.jpg`.
- **Efekty:** świt na nocnym placu (103, `plac`); przeskok ostrości z gałęzi na maszynę
  (104, `galezie`); malowanie światłem — świetlna spirala po zmierzchu (105, `tory`);
  cień chmury przechodzący po polu (106, `pole`); kałuża i odbicie po deszczu (107,
  `transport`); podświetlony pyłek (108, `zniwa-dron`); dolly zoom na brzegach kadru
  (109, `rebak`); pseudo-3D obchód maszyny z pasem światła (110, `deere`); anamorficzny
  kadr z pasami i smugami (111, `ciezarowka`); rysunek ołówkiem zamalowany zdjęciem
  (112, `crambo`). Po dwa efekty na rolkę, bez stroboskopu, logo w środkowych 60%
  wysokości, koniec jak plakat, pętla bez skoku.
- **Nowy moduł kropli:** `src/krople.py` — trzy wielkości (mgiełka 1–2 px, średnie
  2,5–4,5 px, duże 5–8 px), sprite z soczewką i refleksem, cache. Zastąpił stare duże
  krople w 94, w 101 i w tle `las-w-deszczu`; dzięki temu deszcz jest drobny i naturalny.
- **Logo:** `logo/Logo_Wuebbe_weiss.svg`, kształt i kolory bez zmian.
- **Migotanie:** mierzony skok jasności pojedynczej klatki (odchylenie od średniej
  sąsiadów, obraz 54 px): 103 0,07; 104 0,38; 105 0,67; 106 0,61; 107 0,11; 108 0,33;
  109 0,12; 110 0,51; 111 0,43; 112 0,13 — w skali 0–100, czyli poniżej 0,7%.
  Brak stroboskopu i pulsowania jasności.
- Zdjęcia pochodzą ze strony firmy i wymagają pisemnej zgody Wübbe GmbH przed
  publikacją na Facebooku; to nie są pary „przed i po”, tylko różne miejsca i maszyny.

## Rolki 113–122: dziesięć dłuższych (12–15 s) w chwycie 83–92

- **Czym się różnią od 93–112:** wracają do chwytu serii 83–92 — jedno urządzenie
  fizyczne działa na prawdziwym zdjęciu (klucz, miara, kłody, ślad opon, chwytak,
  kolumny światła, rysunek techniczny, tabliczka, gwiazdy, sito), jedno ujęcie bez cięć,
  logo jest puentą. Doszedł drugi akt: urządzenie robi swoje, potem to coś zamienia się
  w logo, a kadr trzyma się 2 s jak plakat.
- **Zdjęcia:** te same pliki co w 93–112 (`zdjecia/`), bez nowych pobrań.
  Przegląd: `arkusz-wuebbe-113-122.jpg`, propozycje: `PROPOZYCJE-113-122.md`.
- **Długości:** 113 14 s · 114 13 s · 115 14 s · 116 13,5 s · 117 14 s · 118 14,5 s ·
  119 13 s · 120 13,5 s · 121 15 s · 122 14 s (każda z holdem 2 s na logo).
- **Finał wspólny:** klasa `Znak` z `src/foto.py` — zębatka dokręca się na miejsce,
  wchodzą litery i podpis; ten sam finał co w 83–92, żeby seria trzymała się razem.
- **Migotanie:** mierzone jak w 103–112 (skok jasności klatki, obraz 54 px):
  113 1,03; 114 0,35; 115 0,50; 116 0,72; 117 1,27; 118 0,66; 119 0,89; 120 1,36;
  121 0,82; 122 0,40 % — największy skok pojedynczej klatki w całym filmie.
  W 120 tabliczka przejeżdżająca obok obiektywu dawała w pierwszej wersji skok 20,35 %
  (zniknięcie w jednej klatce) — poprawione: tabliczka zanika z rozmyciem przez 12 klatek.
- **Czas trwania MP4:** 13,5–15,0 s (405–450 klatek po 30 kl./s), ostatnie 2 s to nieruchomy
  plakat z logo — pod pętlę i pod wgranie na FB/IG.
- Zdjęcia ze strony firmy wymagają pisemnej zgody Wübbe GmbH przed publikacją na FB.

## Tapety 4K (3840 × 2160): seria trzecia, dwanaście plakatów

Katalog `tapety-4k/` — galeria z podglądem, plikami JPG i ZIP-em składanym w przeglądarce.
Serie pierwsza i druga są w historii gita (`2ca6971`, `668ffe0`).

- **Jeden język, dwanaście układów.** Każda tapeta to płaska plama koloru (zieleń firmy,
  krem, piasek, atrament), jedno wielkie zdjęcie przycięte twardym kształtem i krótki napis.
  Kształty: łuk, koło z niedopasowaniem, pas skośny, wykrój liter („FORST”, „W”), monogram,
  cztery kolory, tryptyk, sylwetka z cieniem, okładka, raster, taśma klejąca, podział kadru.
- **Znaki drukarskie.** Cienka ramka, krzyżyki pasowania w narożnikach, pasek kolorów,
  ziarno papieru i winieta — to one spinają dwanaście różnych kompozycji w jedną serię.
- **Warsztat:** `src/tapety3.py` (dwanaście plakatów; `python tapety3.py 1 4 7` renderuje
  wybrane) korzysta z biblioteki `src/tapeta.py` — kadry ze zdjęć, wycinanki z masek,
  duotone, raster, siatka, pasek i winieta. Nowe helpery w `tapety3.py`: kształty
  (`arch`, `kolo`, `pas_skosny`, `prost`), typografia (`maska_na_kadrze`, `tekst` z obrotem),
  kompozycja (`wpisz`, `plama`), znaki (`stopka`, `linie_techniczne`, `pap` — taśma).
- **Rozdzielczość:** 3840 × 2160, JPEG 95 z ditheringiem, 0,9–2,5 MB. Zdjęcia powiększane
  maksymalnie ~1,7×; zdjęcie pionowe (volvo) wymaga `sk ≥ 2`, inaczej kadr odbija brzegi.
- **Kolejność:** 01 łuk Sennebogen, 02 koło harwester, 03 pas JCB, 04 wykrój FORST,
  05 monogram W, 06 cztery kolory, 07 tryptyk, 08 sylwetka z cieniem, 09 okładka żniwa,
  10 noc z rastrem, 11 taśma plac, 12 podział forwarder. Przegląd: `arkusz-tapety-4k.jpg`.

## Renderowanie (jak REKSIO, w tym katalogu)

```bash
cd projects/wuebbe-animacje/src
python3 r51_countdown.py                 # master + okładka + podgląd + ruchome tło
python3 r51_countdown.py tlo             # samo ruchome tło bez logo
python3 r51_countdown.py 0.5 1.5 2.5 4.0 5.5 6.8   # arkusz próbny do /tmp/ark/
```

Parametry marki: `src/konfig.py`. Zależności Pythona: Pillow, numpy, OpenCV,
numba, resvg-py, imageio-ffmpeg.

## Uwagi

- Filmy nie mają dźwięku — muzykę dodaje się w aplikacji FB/IG.
- Status: wersja do akceptacji właściciela marki. Szablon 59: etykieta siedziby (Winsen (Luhe)) uzupełniona ze strony firmy; druga lokalizacja bez danych (pusta).
- Szablon 60 zapętla się co 1 s (film 3 s = 3 powtórzenia) — intro/outro serii.
