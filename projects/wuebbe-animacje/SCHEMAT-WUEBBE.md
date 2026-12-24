# Schemat animacji WUEBBE (wariant katalogowy szablonów 51–60)

Wariant Wuebbe schematu uniwersalnego (`projects/szablony-animacji/SCHEMAT-ANIMACJI.md`):
te same szablony 51–60 i ten sam silnik co REKSIO, ale we własnym katalogu
`projects/wuebbe-animacje/` i z parametrami marki WUEBBE GmbH. Katalog REKSIO
jest przy tym nietknięty — to osobna kopia silnika z lokalnymi patchami ścieżek
i nazw wyjść (`wuebbe_rolka-…`), nie edycja oryginału.

## Pipeline (7 kroków, wersja Wuebbe)

```text
1. BRIEF          cel (intro/outro/informacja), format 9:16 1080×1920, 30 kl./s,
                  logo źródłowe: repo LL, wuebbe/img/Logo_Wuebbe.svg
                  kolory marki Z PLIKU SVG: zieleń #94C11F, ciemna szarość
                  #575656, jasna szarość #9D9D9C
                  teksty TYLKO ze słów logo: FORST / UND / LANDSCHAFTSPFLEGE,
                  stamp WÜBBE. Zero wymyślonych danych; siedziba z oficjalnej strony firmy
                  (wuebbe-forst.de/kontakt: Winsen (Luhe)) → etykieta mapy 59;
                  druga lokalizacja bez źródła → pusta (element znika)
2. LOGO           normalizacja do płótna silnika 1180×1046:
                  python src/normalizuj_logo.py
                  (bbox alfy → skala tak, by znak miał max. 1020 px szerokości,
                  wyśrodkowany; oryginał zostaje w logo/Logo_Wuebbe.svg,
                  wynik: logo/logo_wuebbe_1180x1046.svg)
3. PARAMETRY      src/konfig.py: LOGO_PELNE='logo_wuebbe_1180x1046', kolory
                  światła po linearyzacji ((sRGB/255)^2.2 per kanał):
                  K_CZERWONY = zieleń marki, K_BIALY/K_CZARNY = szarości,
                  KOLORY_WIDMA zielono-szara, TEKST_HASLO, TEKST_STAMP,
                  ETYKIETA_MAPA = 'WINSEN (LUHE)' (strona firmy),
                  ETYKIETA_MAPA2 = '' (puste = brak napisu)
4. SZABLON        wybór mechaniki 51–60 (tabela niżej). Patche kontekstowe
                  Wuebbe vs demo REKSIO: r52 panele w kolorach marki zamiast
                  bordowo-granatowych, r54 tło sali zamiast ringu bokserskiego
5. ARKUSZ         próbne klatki:  python rNN_nazwa.py 0.5 1.5 2.5 4.0 5.5 6.8
                  → arkusz w /tmp/ark/; akceptacja STYLU przed renderem
6. RENDER         python rNN_nazwa.py        (master + okładka + podgląd 540×960
                                              + ruchome tło bez logo)
                  python rNN_nazwa.py tlo    (samo ruchome tło bez logo)
7. QA + PUBLIKACJA  checklist niżej; wpis w OPIS.md tego katalogu, galeria
                  index.html, arkusz kontaktowy arkusz-wuebbe-51-60.jpg;
                  commit → PR → merge do main → GitHub Pages
```

## Biblioteka szablonów 51–60 (wariant Wuebbe)

| Nr | Szablon | Mechanika | Parametry z configu | Uwaga Wuebbe |
| --- | --- | --- | --- | --- |
| 51 | Countdown + assemble | liczby 3-2-1, punkty zlatują się w logo | logo, kolory | tło: ciemna sala |
| 52 | VS / Face-off | dwa panele, znak w kolorze vs szary, stamp VS | logo, `TEKST_VS` | panele: ciemna zieleń / neutralna szarość |
| 53 | Stamp | pieczęć „WÜBBE” wbija się w znak z falą uderzeniową | logo, `TEKST_STAMP` | obrys pieczęci w zieleni marki |
| 54 | Kinetic hasło | FORST → UND → LANDSCHAFTSPFLEGE, finał: logo + stos słów | `TEKST_HASLO[3]` | tło sali (nie ring) |
| 55 | Neon outline | kontur znaku zapala się sektorami jak rurki, migotanie | logo, `K_CZERWONY` | neon w zieleni marki, tło cegły |
| 56 | Particle assemble | tysiące punktów wiruje i osiada w znaku | logo, kolory | punkty w kolorze znaku |
| 57 | Gradient wave | fala zielono-szara jako żywe tło, logo na wierzchu | `KOLORY_WIDMA` | kolory marki z SVG |
| 58 | Minimal reveal | powolny fade+zoom, jeden sweep światła | logo | spokojna wersja premium |
| 59 | Map pin ×2 | dwie pinezki z logo, trasa rysuje się falą | etykiety map (puste) | bez etykiet do czasu danych o siedzibie |
| 60 | Sting-loop v2 | puls logo na beat + kwadratowe pierścienie, okres 1 s ×3 | logo, kolor beatu | pętla 3 s do intro/outro serii |

## Animacje branżowe WUEBBE 61–66 (efekty pisane pod branżę)

Sceny spoza uniwersalnej biblioteki 51–60: ten sam silnik i `konfig.py`, ale mechaniki
i tła dopasowane do leśnictwa/pielęgnacji krajobrazu (oferta ze strony firmy).
Tła generuje `src/generuj_tla_lesne.py` (proceduralne, w palecie marki).

| Nr | Scena | Mechanika | Tło |
| --- | --- | --- | --- |
| 61 | Piła | tarcza piły przecina kadr po skosie, logo odsłania się za linią cięcia, iskry; tarcza parkuje w rogu | słoje drewna |
| 62 | Las o świcie | dryfujące pasma mgły, poświata słońca i promienie, logo wyłania się z mgły | las we mgle |
| 63 | Słoje | animowane pierścienie przyrostu + impulsy, logo wypalone → wypełnienie kolorem od środka | słoje drewna |
| 64 | Liście | sprite'y liści zlatują i osiadają w kształcie logo, finał: czysty znak | korona (bokeh) |
| 65 | Wzrost | logo wyrasta z linii gruntu (kotwica dół), korzenie rysują się pod ziemią, pył światła, kołysanie | las we mgle + gleba |
| 66 | Korony | pasy koron sosen z góry/dół kadru kołyszą się i rozsuwają; logo w prześwicie | korona (bokeh) |
| 67 | Fraktal | rekurencyjne drzewo (segmenty+liście z czasem narodzin), logo w koronie | korona (bokeh) |
| 68 | Dym biomasy | sprite'y dymu na spiralach zbiegają się do środka + zarzewie, kondensacja w logo | słoje (przygaszone) |
| 69 | Frez CNC | kontury maski logo (cv2.findContours) rysowane głowicą po łuku długości, rowek+pył, inkrustacja | deski |
| 70 | Promienie leśne | statyczne maski smug światła + przejeżdżająca smuga, pył w 3 głębiach | las we mgle |
| 71 | Atrament | pole promień+szum kątowy (macki), jasny rant krawędzi, przygasanie pod logo | korona (ciemna) |
| 72 | Zębnica | przesłona: promień × funkcja zęba (18 zębów, faza zwalniająca) + pierścień zębaty w finale | korona (bokeh) |
| 73 | Strumień | cząstki po spiralach pola przepływu lądują w punktach znaku (punkty_w), logo fade-in + impuls | korona (bokeh) |
| 74 | Wypalanie | pień z lewej + gorące żelazo (żar→czerwień), sprite'y dymu, przejście do czystych kolorów | słoje drewna |
| 75 | Orbita | ~130 wiórów (bank sprite'ów 4 odcienie × 8 obrotów × 3 skale) po orbicie eliptycznej, sortowanie przód/tył, fade w finale | korona (bokeh) |
| 76 | Szron | dendryty rekurencyjne od krawędzi (stop przy oknie logo 605 px) + miękki nalot, topnienie (thaw) w finale | korona (bokeh) |
| 77 | Kalejdoskop | remap polarny: kąt modulo klin π/3 odwracany co drugi, kołyszący obrót, przygaszenie środka | korona (kalejdoskop) |
| 78 | Halftone | komórki siatki 27 px w masce logo, promień ∝ alfa^(0,65), fala narastania po przekątnej, blend do znaku | deski |
| 79 | Zorza | proceduralne wstęgi zorzy (funkcja wysokości + sinusy, streaki pionowe), gwiazdy migocące | las we mgle (ciemne) |
| 80 | Izolinie | pole = rozmyta maska znaku; linie sin(π·16·H), front na progu, wypełnienie wnętrza, fade do znaku | korona (bokeh) |
| 81 | Odbicie | logo + odbicie lustrzane pod horyzontem; fale deszczu remapem (pierścienie w (x,y,t)), fade odbicia | gradient zmierzch + korona |
| 82 | Wycinanka | 5 kafelkowanych pasów sylwetki (PIL polygon) o różnych odcieniach, przesunięcia X/Y przy otwarciu; logo między warstwami | proceduralne niebo |

## Checklist QA (krok 7)

- [ ] 1080×1920, 30 kl./s, H.264 yuv420p, bez dźwięku; master otwiera się i zapętla
- [ ] logo czytelne na ostatniej klatce; strefa bezpieczna FB/IG (środek kadru wolny od przycisków)
- [ ] migotanie: żadna ćwierć kadru nie błyska 3× w ciągu sekundy; hook ≤2 s
- [ ] glify DE: Ü w „WÜBBE” w kroju Oswald Bold (testowane na arkuszach)
- [ ] zero wymyślonych dat/cen/godzin/adresów — teksty tylko ze słów logo; siedziba
      do uzupełnienia wyłącznie ze źródła właściciela marki (wtedy też etykiety mapy)
- [ ] logo końcowe w kolorach klienta (zieleń #94C11F + szarości ze SVG)
- [ ] archiwum: master + okładka + podgląd + ruchome tło + `src/rNN_*.py` + wpis w OPIS.md

## Nowy projekt na bazie Wuebbe

1. Skopiuj cały katalog `projects/wuebbe-animacje/` jako punkt startowy.
2. Włóż logo projektu do `logo/`, uruchom `src/normalizuj_logo.py`, ustaw
   `LOGO_PELNE` i kolory w `src/konfig.py`, wpisz teksty ze zweryfikowanego źródła.
3. Arkusz próbny → akceptacja → render → QA → publikacja jak wyżej.
