# media/ — biblioteka multimediów REKSIO

Wspólne źródło mediów dla strony (`../site/`), projektów (`../projects/`)
i social mediów. Pełna mapa: [`../STRUKTURA.md`](../STRUKTURA.md).

- `zdjecia/` — IMAGE: prawdziwe zdjęcia klubowe (`_inbox/` → selekcja →
  `biblioteka/` albo `relacje/<data>_<slug>/` z `OPIS.md`; szablon paczki:
  `relacje/_szablon/`).
- `grafika/` — GRAPHICS: logo (koncepty/zatwierdzone/eksporty), plakaty,
  social posty/karuzele/stories, tła/tekstury i szablony źródłowe.
- `audio/` — AUDIO: voiceover PL, muzyka tylko licencjonowana, SFX, podcasty.
  Licencje/genezę każdego pliku opisuje `OPIS.md` paczki/projektu.
- `wideo/` — VIDEO: `klipy-zrodlowe/` (inbox), `rolki/<data>_<slug>/`
  (master + napisy + okładka + opis; szablon: `rolki/_szablon/`),
  `animacje/`, `filmy/`, `okladki/`.

Oryginały i surowe pliki trzymamy poza gitem (`.gitignore`); w repo trafiają
wybrane eksporty po akceptacji, źródła montażu, napisy i `OPIS.md`.
Zero generowanych „fotografii” udających autentyk klubu.
