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

Każdy film ma okładkę 1080×1920 w `okladki/` i podgląd 540×960 w `podgląd/`;
ruchome tła bez logo (MP4 + JPG) w `tla/ruchome/`. Arkusze kontaktowe:
`arkusz-wuebbe-51-60.jpg`, `arkusz-wuebbe-61-66.jpg`, `arkusz-wuebbe-67-72.jpg`, `arkusz-wuebbe-73-82.jpg`. Galeria do przeglądania i pobierania: `index.html`.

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
