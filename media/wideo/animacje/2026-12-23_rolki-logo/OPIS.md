# Rolki z logo REKSIO Fight Team

- Data: 2026-12-23
- Status: **do akceptacji klubu**, tak jak samo logo wektorowe.
- Format: 10 filmów MP4, 1080×1920 (9:16), 30 kl./s, H.264, yuv420p, bez dźwięku.
- Kanały: Facebook Reels, Instagram Reels, Stories, YouTube Shorts.
- Podgląd: `index.html`. W `podglad/` są lekkie wersje 540×960 tylko na stronę,
  a w `okladki/` okładki 1080×1920.

| Plik | Co się dzieje | Długość | Tło w `media/grafika/tla-i-tekstury/` |
| --- | --- | --- | --- |
| `reksio_rolka-01-neon_v1.mp4` | Rurki migają i zapalają się po kolei. | 7,0 s | `tlo_cegla-neon_9x16.jpg` |
| `reksio_rolka-02-sygnal_v1.mp4` | Reflektor szuka miejsca na chmurach i ustawia ostrość. | 7,5 s | `tlo_miasto-noca_9x16.jpg` |
| `reksio_rolka-03-pas-mistrzowski_v1.mp4` | Światło przesuwa się po złocie i emalii. | 6,5 s | `tlo_pas-mistrzowski_9x16.jpg` |
| `reksio_rolka-04-burza_v1.mp4` | Piorun uderza w tarczę i zapala kolory. | 6,5 s | `tlo_burza_9x16.jpg` |
| `reksio_rolka-05-stal_v1.mp4` | Palnik wycina logo, lecą iskry, metal stygnie. | 7,0 s | `tlo_stal_9x16.jpg` |
| `reksio_rolka-06-ring_v1.mp4` | Reflektory zapalają się jeden po drugim. | 6,5 s | `tlo_ring-ciemny_9x16.jpg` |
| `reksio_rolka-07-uderzenie_v1.mp4` | Logo wbija się w beton trzema ciosami. | 5,5 s | `tlo_beton-ciemny_9x16.jpg`, `tlo_beton-pekniety_9x16.jpg` |
| `reksio_rolka-08-haft_v1.mp4` | Igła wyszywa logo nitka po nitce, kamera odjeżdża z makro. | 7,5 s | `tlo_material-czarny_9x16.jpg` |
| `reksio_rolka-09-trybuny_v1.mp4` | Jedna opaska LED, a po chwili tysiące świateł układają logo. | 7,5 s | rysowane w kodzie |
| `reksio_rolka-10-tetno_v1.mp4` | Trzecie uderzenie serca rysuje tarczę, potem logo bije dalej. | 7,6 s | rysowane w kodzie |

## Jak użyć

- Do publikacji bierz plik z głównego katalogu, nie z `podglad/`.
- Muzykę dodaj z biblioteki w aplikacji FB/IG. Nie zgrywaj utworów z YouTube ani Spotify.
- Rolki nadają się też na początek lub koniec innego filmu (wejście albo zakończenie z logo).
- Logo mieści się w środku kadru: nad opisem rolki, z dala od przycisków po prawej
  i w wycinku 3:4 widocznym na profilu.

## Logo i tła

- Kształt logo pochodzi z `media/grafika/logo/eksporty/wektor/svg/`. AI nie rysowało logo.
- 04–07 i 10 kończą się logo w kolorach klubu. W 01, 02, 03, 08 i 09 logo jest z materiału sceny
  (szkło, cień, metal, nici, światła); to kreacje, a nie nowe wersje znaku.
- W neonie narożniki ringu są uproszczone do pojedynczych rurek.
- Tła z tabeli wygenerowało AI, 2026-12-23. Nie pokazują prawdziwej sali, gali ani ludzi,
  a miasto w 02 to nie Skarszewy. Ruch, światło, iskry, deszcz, haft i trybuny są policzone w kodzie.
- 08 pokazuje efekt haftu, a nie projekt dla hafciarni. Do haftu trzeba osobnego pliku.

## Zmiany

`src/silnik.py` to wspólna część, a każda rolka ma swój plik `src/rNN_*.py`.
`python rNN_nazwa.py 0.5 2 4` robi szybki arkusz kadrów, a bez liczb pełny film z okładką i podglądem.

## QA

- [x] 1080×1920, 30 kl./s, plik otwiera się i zapętla
- [x] Logo czytelne na końcu każdej rolki
- [x] Migotanie: na żadnej rolce ćwierć kadru nie błyska 3 razy w ciągu sekundy
- [ ] Podgląd na telefonie w aplikacji FB i IG
- [ ] Akceptacja klubu
