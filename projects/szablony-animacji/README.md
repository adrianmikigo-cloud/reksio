# Szablony animacji 9:16 — pakiet do innych projektów

Gotowe, sparametryzowane animacje logo/rolek (51–60) z paczki REKSIO,
przygotowane tak, żeby działały dla dowolnego logo i kolorów marki.

- **Schemat produkcji (krok po kroku):** [`SCHEMAT-ANIMACJI.md`](SCHEMAT-ANIMACJI.md)
- **Silnik i szablony:** `media/wideo/animacje/2026-12-23_rolki-logo/src/`
  (`silnik.py` wspólny · `konfig.py` parametry projektu · `r51_*.py` … `r60_*.py` szablony)
- **Wyniki demo (REKSIO):** `media/wideo/animacje/2026-12-23_rolki-logo/`
  (filmy 51–60, galeria `index.html`, opis efektów w `OPIS.md`)

Szybki start nowego projektu: patrz sekcja „Nowy projekt w 15 minut"
w `SCHEMAT-ANIMACJI.md`. Wymaga: `pip install pillow numpy opencv-python-headless numba resvg-py imageio-ffmpeg`.
