# Schemat animacji (re utilizowalne szablony wideo 9:16)

Schemat produkcji animowanych rolek/stingów logo, który działa dla każdego
projektu (klub, firma, wydarzenie), nie tylko REKSIO. Bazą jest silnik
`media/wideo/animacje/2026-12-23_rolki-logo/src/silnik.py` (Pillow/OpenCV/numba,
1080×1920, 30 kl./s) — wspólny dla rolek 01–60. Szablony 51–60 dodatkowo biorą
logo, kolory i teksty z `src/konfig.py`, więc nowy projekt nie wymaga pisania
nowego kodu sceny.

## Pipeline (7 kroków)

```text
1. BRIEF          cel (intro/outro/informacja), format 9:16, logo źródłowe,
                  kolory marki, teksty + ich źródło (zweryfikowane dane!)
2. PARAMETRY      edycja `src/konfig.py`: LOGO_PELNE, kolory światła, font,
                  TEKST_HASLO / TEKST_STAMP / etykiety mapy (puste = element znika)
3. SZABLON        wybór mechaniki 51–60 (tabela niżej); bez części maski logo,
                  tylko logo(plik)+alfa → działa z dowolnym znakiem SVG/PNG
4. ARKUSZ         próbne klatki:  python rNN_nazwa.py 0.5 2 4
                  → arkusz w /tmp/ark/; akceptacja STYLU przed renderem
5. RENDER         python rNN_nazwa.py        (master + okładka + podgląd 540×960)
                  python rNN_nazwa.py tlo    (samo ruchome tło bez logo)
6. QA             checklist niżej — wszystkie pola, nie tylko „ładnie wygląda”
7. PUBLIKACJA     wpis w OPIS.md paczki, galeria index.html (sekcja + ZIP),
                  commit → PR → merge do main → GitHub Pages (link z galerii)
```

## Biblioteka szablonów 51–60 (uniwersalne)

| Nr | Szablon | Mechanika | Parametry z configu | Typowy użytek |
| --- | --- | --- | --- | --- |
| 51 | Countdown + assemble | liczby 3-2-1, punkty zlatują się w logo | logo, kolory | start wydarzenia, premiera |
| 52 | VS / Face-off | dwa panele, logo A (kolor) vs logo B (szary placeholder), stamp VS | logo, `TEKST_VS` | zapowiedź meczu/walki dwóch stron |
| 53 | Stamp / wynik | pieczęć z tekstem wbija się w kadr z falą uderzeniową | logo, `TEKST_STAMP` | wynik końcowy (konkret wpisuje projekt) |
| 54 | Kinetic hasło | 3 słowa hasła wchodzą kolejno, finał: logo + stos słów | `TEKST_HASLO[3]` | slogan marki |
| 55 | Neon outline | kontur znaku zapala się sektorami jak rurki, migotanie | logo, `K_CZERWONY` | nocny klimat, neon firmy |
| 56 | Particle assemble | tysiące punktów wiruje i osiada w znaku | logo, kolory | „z chaosu w markę” |
| 57 | Gradient wave | fala w kolorach marki jako żywe tło, logo na wierzchu | `KOLORY_WIDMA` | tło pod dowolną treść / intro serií |
| 58 | Minimal reveal | powolny fade+zoom, jeden sweep światła, zero dodatków | logo | premium / spokojna marka |
| 59 | Map pin ×2 | dwie pinezki (logo + druga lokalizacja), trasa rysuje się falą | etykiety map, logo | biznesy lokalne, oddziały |
| 60 | Sting-loop v2 | puls logo na beat + kwadratowe pierścienie, okres 1 s ×3 | logo, kolor beatu | intro/outro każdej serii |

Szablony 51–60 wyrenderowano jako demo REKSIO 2026-12-24 (galeria paczki rolek, sekcja 51–60).
Rolki 01–50 (REKSIO) to warianty projektowe na tym samym silniku — ich
`OPIS.md` opisuje każdy efekt i tło. Nowe projekty **nie kopiują** plików
rolek; biorą szablon (plik `r5N_*.py`) + własny `konfig.py` (kopia z wartościami
projektu) i własne tło (plik w `tla-i-tekstury/` albo generowane w kodzie).

## Checklist QA (krok 6)

- [ ] 1080×1920, 30 kl./s, H.264 yuv420p, master otwiera się i zapętla
- [ ] logo czytelne na ostatniej klatce; strefa bezpieczna FB/IG (środek kadru)
- [ ] migotanie: żadna ćwierć kadru nie błyska 3× w ciągu sekundy
- [ ] napisy PL: test glifów ąęłńśźż w docelowym kroju (Oswald Bold, SIL OFL 1.1)
- [ ] zero wymyślonych dat/cen/godzin/wyników — teksty tylko ze źródła klienta
- [ ] logo końcowe w kolorach klienta; wersje „z materiału sceny” opisane jako
      kreacje w OPIS.md, nie jako nowy znak
- [ ] archiwum: master + okładka + podgląd + `src/rNN_*.py` + wpis w OPIS.md

## Nowy projekt w 15 minut (checklist startowy)

1. Skopiuj folder `src/` (silnik + konfig + wybrany szablon) do paczki projektu.
2. Wstaw eksporty SVG logo projektu do `media/grafika/logo/eksporty/wektor/svg/`
   i ustaw `LOGO_PELNE` w `konfig.py` (nazwa bez `.svg`).
3. Ustaw kolory światła (`K_BIALY/K_CZERWONY/K_CZARNY` → kolory marki po
   linearyzacji: przybliżenie `(sRGB/255)^2.2` per kanał) i teksty.
4. Arkusz próbny → akceptacja → render → QA → publikacja jak wyżej.
5. Oryginały klienta trzymaj poza gitem (zasada `STRUKTURA.md`); w repo zostają
   skrypty, config z danymi publikacyjnymi i eksporty po akceptacji.
