# REKSIO — rolki logo

- Data: 2026-12-23.
- Cel: strona z 20 pionowymi animacjami logo REKSIO Fight Team (3 pierwotne + 17 dodatkowych).
- Źródło znaku: `../../media/grafika/logo/zatwierdzone/RTLogo.jpg` (oryginał klubu). W animacjach użyto wiernego wektorowego eksportu `../../media/grafika/logo/eksporty/wektor/png/reksio_logo_primary_ciemne-tlo_3000px.png` i `../../media/grafika/logo/eksporty/wektor/svg/reksio_logo_primary_ciemne-tlo.svg`; status wariantu wektorowego: do akceptacji klubu, patrz `../../media/grafika/logo/eksporty/wektor/OPIS.md`.
- Efekty, tła i napisy: autorska kompozycja proceduralna, bez zdjęć udających autentyczne ujęcia z klubu. Nie dodano muzyki ani głosu.
- Format: MP4/H.264, 1080×1920 (9:16), 25 fps, 12 sekund, bez ścieżki dźwiękowej; plakaty JPG 1080×1920.
- Eksport do strony: `../../site/assets/video/` i `../../site/assets/images/`.
- Odtworzenie: po zainstalowaniu `Pillow`, `numpy` i `imageio-ffmpeg` uruchom `python3 projects/rolki-logo/render.py` dla trzech pierwotnych rolek oraz `python3 projects/rolki-logo/render_extra.py` dla 17 dodatkowych. Skrypty nie są wymagane do działania strony.
- QA: pliki MP4 odtwarzają się w przeglądarce; pobieranie działa; logo zachowuje kolory i proporcje; brak wymyślonych danych klubu, mediów ani wyników.
