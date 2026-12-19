# Efekty plakatowe i typografia — przepisy REKSIO

Dobieraj max 2 efekty na kreację. Każdy efekt testuj na jednym zdjęciu
klubowym, podgląd w docelowym rozmiarze (telefon!), dopiero potem skala.

## Katalog efektów

| Efekt | Jak zrobić | Kiedy |
| --- | --- | --- |
| Duotone / tritone | zdjęcie → grayscale → mapowanie cieni/świateł na 2–3 kolory marki (CSS `filter + mix-blend-mode`, SVG `feColorMatrix`, PIL `ImageOps`) | mocny, spójny feed; tło pod napis |
| Cutout + cień | maskowanie postaci (`photo-retouch-master`), cień kierunkowy zgodny ze światłem sceny | bohater plakatu „wychodzi" z kadru |
| Sticker outline | cutout + biały/kontrastowy obrys równej szerokości (dilatacja maski / SVG stroke) | social, naklejki, story |
| Kanapka typograficzna | tytuł: połowa za wyciętą postacią, połowa przed (2 warstwy tego samego napisu + maska) | plakat turnieju/naboru — efekt premium przy prostym wykonaniu |
| Halftone | pattern kropek SVG/CSS nad zdjęciem z kryciem 10–25% | sportowa energia, tła sekcji |
| Grain / noise | szum monochromatyczny 4–8% krycia na wierzchu | odświeżenie „sterylnie AI" wygląd |
| Gradient map / color grade | mapowanie tonalne + kierunek barw (ciepłe tło/zimny zawodnik albo odwrotnie) | klimat wieczoru walk |
| Neon glow | tekst SVG/CSS: wielokrotny `text-shadow`/filtr blur, rdzeń jasny | tylko krótkie hasła (np. „FIGHT NIGHT"), oszczędnie |
| RGB split | przesunięcie kanałów R/B ±2–6 px na krawędziach/duotone | dynamiczne zajawki, druk rzadko (ostrość) |
| Torn paper / r ripped edge | maska SVG z poszarpaną krawędzią między zdjęciem a polem tekstu | ogłoszenia naboru, „kartka na ścianie" |
| Speed lines / motion blur | kierunkowy blur tła (nie postaci) + linie wzdłuż ruchu | klipy/zdjęcia w akcji |
| Generative bg | `algorithmic-art` (p5.js): flow fields, cząstki w kolorach klubu pod napis | gdy brakuje kadru lub jako warstwa tła |

## Typografia po polsku

- **Test glyphów zawsze**: `Zażółć gęślą jaźń` + ąęłńśźż_ĄĘŁŃŚŹŻ w docelowym
  kroju i wadze. Brak znaku = inny font albo podmiana glifu — nigdy „bez
  ogonków".
- Hierarchia: tytuł 1–3 słowa (display, tracking lekko −1–2%), info sans
  regular/medium, CTA w kapsule/kontrastowym polu. Odstępy (leading) tytułu
  kompaktowe; interlinia info luźniejsza do skanowania.
- Caps po polsku: diakrytyki zostają (ŁÓDŹ ≠ LODZ w kreacji klubu). All-caps
  tylko krótkie hasła/etykiety.
- Kontrast: napis na zdjęciu tylko na przyciemnionym fragmencie lub z belką/
  obrysem; minimalna czytelność na telefonie w słońcu to test końcowy.
- Slasy/ukośniki sportowe (italic/oblique syntetyczne) nie dla długich tekstów.

## Logo — mini-checklist

- [ ] brief i założenia zapisane; kolory/fonty oznaczone jako koncept vs potwierdzone
- [ ] 3 różne kierunki znaku; test 16 px + mono + reverse + awatar
- [ ] finalny tekst znaku → ścieżki (po licencji fonta); kit SVG + PNG + favicon
- [ ] nazwy: `reksio_logo_<wariant>_<kolor>.svg`; przewodnik: clearspace, min size, zakazy
- [ ] klub akceptuje kierunek przed ogłoszeniem „nowego logo"
