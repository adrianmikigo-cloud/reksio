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
