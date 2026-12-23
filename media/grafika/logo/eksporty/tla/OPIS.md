# Logo REKSIO Fight Team na różnych tłach

- Data: 2026-12-23
- Status: **do akceptacji klubu**, tak jak samo logo wektorowe.
- Format: 8 grafik JPG 2160×2160 px, RGB. Wersje 07 i 08 mają też SVG.
- Logo: wprost z `../wektor/svg/`, bez zmiany kształtu, kolorów i bez cieni.
- Podgląd: `index.html`.

| Plik | Tło | Wersja logo |
| --- | --- | --- |
| `reksio_logo_tlo-01-ring.jpg` | ring w reflektorach | `primary_ciemne-tlo` |
| `reksio_logo_tlo-02-dym.jpg` | czerwony dym | `primary_ciemne-tlo` |
| `reksio_logo_tlo-03-cegla.jpg` | czarna cegła | `primary_ciemne-tlo` |
| `reksio_logo_tlo-04-skora.jpg` | czarna skóra | `primary_ciemne-tlo` |
| `reksio_logo_tlo-05-beton.jpg` | jasny beton | `primary_kolor` |
| `reksio_logo_tlo-06-plotno.jpg` | czerwone płótno | `mono_bialy` |
| `reksio_logo_tlo-07-promienie.jpg`, `.svg` | czerwone promienie | `primary_ciemne-tlo` |
| `reksio_logo_tlo-08-raster.jpg`, `.svg` | jasnoszare z czerwonym rastrem | `primary_kolor` |

## Tła

- 01–06: wygenerowane przez AI jako kreacja, 2026-12-23. Nie pokazują prawdziwej sali,
  gali ani ludzi. Same tła leżą w `media/grafika/tla-i-tekstury/tlo_*.jpg` (1254×1254 px).
- 07–08: narysowane w kodzie jako wektor.
- Na czerwonym płótnie logo jest białe, bo czerwony napis REKSIO zniknąłby w tle.

## Druk

- 01–06: tło jest powiększone z 1254 px, więc w dużym druku będzie miękkie. Przy 150 dpi
  grafika ma ok. 36 cm. Na większy format trzeba przygotować tło w wyższej rozdzielczości.
- 07–08: SVG można powiększać dowolnie. Spad i CMYK trzeba ustalić z drukarnią.

## Nowe tło lub zmiana układu

`src/zloz.py` składa wszystkie grafiki od nowa. Wielkość i położenie logo ustawia się
w ostatniej części pliku.

## QA

- [x] Logo czytelne w pełnym rozmiarze i w miniaturze 160 px
- [x] Tła bez napisów, ludzi i obcych znaków
- [ ] Akceptacja klubu
