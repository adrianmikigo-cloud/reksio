# site/ — kanoniczna strona REKSIO

Docelowe miejsce kodu kanonicznej strony (przeniesienie `www31` z repo `01`
jest osobnym następnym krokiem). Pełna mapa: [`../STRUKTURA.md`](../STRUKTURA.md).

- `index.html`, `css/`, `js/` — kod strony; zero inline CSS, zero duplikacji danych.
- `js/data/club-data.js` — **jedno źródło danych** strony (grafik, sekcje, media).
- `assets/images|video|audio|fonts/` — kopie publikacyjne/deploy wybrane z `../media/`.
  Oryginały i paczki zdjęć zostają w `media/zdjecia/`; mapowanie źródło → kopia
  zapisuj w `OPIS.md` paczki w `media/`.
- Fakty tylko z `skills/reksio-fight-team/references/FAKTY.md`; „do potwierdzenia”
  nie trafia na stronę jako fakt.

## Strona z 20 rolkami logo

- Wejście: `../index.html`; dawne archiwum plakatów: `../plakaty.html`.
- Style: `css/reels.css`; interakcje: `js/reels.js`; dane: `js/data/club-data.js`.
- Podgląd lokalny: `npm run dev` (port 4173); kontrola składni: `npm test`.
- Źródło i opis rolek: `../projects/rolki-logo/OPIS.md`.
- Sekcja „Efekty i tła” prowadzi do galerii w `../media/` (70 rolek, tła, logo na tłach, głowa robota, montaż) i do `../banery/`;
  miniatury: `assets/images/kolekcja-*.webp`, złożone z okładek i teł z tych galerii.
- Pages publikuje się tylko z `main` (`../.github/workflows/pages.yml`).
