# Logo REKSIO Fight Team na różnych tłach

- Data: 2026-12-23
- Status: **do akceptacji klubu**, tak jak samo logo wektorowe.
- Format: 18 grafik JPG 2160×2160 px, RGB. Wersje 07, 08 i 15 mają też SVG.
- Logo w 01–15: wprost z `../wektor/svg/`, bez zmiany kształtu, kolorów i bez cieni.
- Logo w 16–18: ten sam kształt, ale zmieniony materiał (światło, metal, cień).
  To kreacje okolicznościowe, a nie nowe wersje znaku.
- Podgląd: `index.html` (z przyciskiem ZIP), miniatury 900 px w `podglad/`.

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
| `reksio_logo_tlo-09-flaga.jpg` | satyna w biało-czerwonych barwach | `mono_czarny` |
| `reksio_logo_tlo-10-asfalt.jpg` | mokry asfalt nocą | `primary_ciemne-tlo` |
| `reksio_logo_tlo-11-marmur.jpg` | czarny marmur z czerwoną i złotą żyłą | `primary_ciemne-tlo` |
| `reksio_logo_tlo-12-pedzel.jpg` | biała ściana, czerwone i czarne pociągnięcia pędzla | `primary_kolor` |
| `reksio_logo_tlo-13-burza.jpg` | burza z piorunami | `primary_ciemne-tlo` |
| `reksio_logo_tlo-14-stal.jpg` | szczotkowana stal i iskry | `primary_ciemne-tlo` |
| `reksio_logo_tlo-15-moro.jpg`, `.svg` | ciemne moro z czerwonymi plamami | `primary_ciemne-tlo` |
| `reksio_logo_tlo-16-neon.jpg` | neon na ceglanym murze | kontury z `czyste_ciemne-tlo` |
| `reksio_logo_tlo-17-pas-mistrzowski.jpg` | złota tarcza pasa | relief z `czyste_ciemne-tlo` |
| `reksio_logo_tlo-18-sygnal.jpg` | reflektor na chmurach nad miastem | cień z `mono_czarny` |

## Tła

- 01–06, 09–14 i 16–18: wygenerowane przez AI jako kreacja, 2026-12-23. Nie pokazują
  prawdziwej sali, gali ani ludzi, a miasto na 18 to nie Skarszewy. Same tła leżą
  w `media/grafika/tla-i-tekstury/tlo_*.jpg` (1254×1254 px).
- 07, 08 i 15: narysowane w kodzie jako wektor.
- Neon, płaskorzeźba na pasie i światło na chmurach są policzone w kodzie z wektora;
  AI nie rysowało logo na żadnej grafice.
- W neonie narożniki ringu są uproszczone do pojedynczych rurek.
- Na czerwonym płótnie logo jest białe, bo czerwony napis REKSIO zniknąłby w tle.

## Druk

- Tła z obrazów (wszystkie poza 07, 08 i 15) są powiększone z 1254 px, więc w dużym
  druku będą miękkie. Przy 150 dpi grafika ma ok. 36 cm. Na większy format trzeba
  przygotować tło w wyższej rozdzielczości.
- 07, 08 i 15: SVG można powiększać dowolnie. Spad i CMYK trzeba ustalić z drukarnią.

## Nowe tło lub zmiana układu

`src/zloz.py` składa grafiki 01–15, a `src/niespodzianki.py` 16–18. Wielkość i położenie
logo na 01–15 ustawia się w ostatniej części `zloz.py`.

## QA

- [x] Logo czytelne w pełnym rozmiarze i w miniaturze 160 px (FIGHT TEAM w neonie od ok. 300 px)
- [x] Tła bez napisów, ludzi i obcych znaków
- [ ] Akceptacja klubu
