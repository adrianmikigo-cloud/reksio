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
- **Etykiety mapy (szablon 59): puste.** Brak zweryfikowanego źródła o siedzibie
  firmy — uzupełnić wyłącznie danymi od właściciela marki, nie zgadywać.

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
| 59 | `wuebbe_rolka-59-mapa-pin2_v1.mp4` | 7,5 s | 2,8 MB | Dwie pinezki z logo + trasa; etykiety puste (brak danych o siedzibie) | tak |
| 60 | `wuebbe_rolka-60-sting-loop2_v1.mp4` | 3,0 s | 1,7 MB | Sting-loop: puls na beat + kwadratowe pierścienie, okres 1 s | — |

Każdy film ma okładkę 1080×1920 w `okladki/` i podgląd 540×960 w `podgląd/`;
ruchome tła bez logo (MP4 + JPG) w `tla/ruchome/`. Arkusz kontaktowy:
`arkusz-wuebbe-51-60.jpg`. Galeria do przeglądania i pobierania: `index.html`.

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
- Status: wersja do akceptacji właściciela marki (szablon 59 czeka na dane o siedzibie).
- Szablon 60 zapętla się co 1 s (film 3 s = 3 powtórzenia) — intro/outro serii.
