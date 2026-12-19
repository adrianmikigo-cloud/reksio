# REKSIO Fight Team — repo skilli (tylko Reksio)

Osobne repo na skille agenta AI dla **Stowarzyszenia REKSIO Fight Team Skarszewy**
(licencjonowany klub PZKb; Skarszewy + Starogard Gdański; trenerzy Przemysław
„Reksio” Rekowski i Marina Marzena Soczek). Wydzielone z `adrianmikigo-cloud/01`,
żeby wersje strony (`www01` bazowa, `www02` Emil Kowalski, `www03` autentyczne
media, `www31` redesign 8×7) miały jeden, tylko-reksiowy zestaw skilli.

## Jakie skille wgrywamy — decyzja

### ✅ Własne — `skills/` (Kowalski Skills, 7 szt.)

| Skill | Po co Reksiowi |
| --- | --- |
| **`reksio-fight-team`** ⭐ nowy | Fakty klubu, kanoniczna struktura www31, grafik, media FB/IG, czerwone linie (zero wymyślonych godzin/cen/wyników/zdjęć AI). Szczegóły: `skills/reksio-fight-team/references/FAKTY.md` |
| `strony-www` | Budowa/przebudowa one-page strony klubu od sekcji po formularz |
| `motion-design` | Animacje GSAP/ScrollTrigger/Lenis, `prefers-reduced-motion` |
| `browser-visual-testing` | Testy: filtr grafiku, Lightbox, mobile drawer, RWD |
| `web-quality` | Audyt przed publikacją (a11y, SEO, wydajność) |
| `web-deploy` | Publikacja GitHub Pages / Vercel + weryfikacja na żywo |
| `tresci-z-internetu` | Prawdziwe media z FB/IG klubu: licencje, weryfikacja, atrybucja |

### ✅ Zewnętrzne — Emil Kowalski, tylko podzbiór webowy (12 szt., `.claude/skills/`)

`emil-design-eng`, `animate`, `choreograph`, `animation-performance`,
`mobile-native`, `apple-design`, `gestures`, `review-animations`,
`improve-animations`, `find-animation-opportunities`, `remove-animations`,
`prototype` — ten sam zestaw, który napędzał `www02`/`www31`, rozszerzony
o audyt/prototypowanie ruchu. Zapięte w `skills-lock.json`.

### ✅ Rozszerzenia tematyczne P1 (5 szt.) — patrz [`ROZSZERZENIA-SKILLI.md`](ROZSZERZENIA-SKILLI.md)

`gsap-scrolltrigger` (cinematic/animacja), `canvas-design` (grafika reklamowa),
`frontend-design` + `web-design-guidelines` (web design), `webapp-testing`
(programowanie). Razem z rdzeniem: **24 aktywne skille**.

### ❌ Czego nie wgrywamy (i dlaczego)

| Skill(e) | Powód |
| --- | --- |
| `program-nauczania`, `oficjalne-wydania` (z `01`) | Edukacja/książki ISBN — zero związku z klubem sportowym |
| Pakiet gamedev z `01` (10 szt.: `game-feel`, `level-design`, …) | Reksio to nie gra |
| `docx`, `pdf` (anthropics), K-12, `translate-book` | Dokumenty/lekcje/tłumaczenia książek — nie teraz |
| Emil: `animate-expo`, `write-swift`, `ask-emil`, `ask-sonner`, `break-ui`, `pick-ui-library`, `animation-vocabulary`, `learn-taste` | Natywny Swift/RN, meta-Q&A, eksperymenty i słownik — strona Reksia jest statyczna (HTML/CSS/JS) |

### 🚧 Tier 2 — kandydaci na później (nie instalujemy teraz)

- Emil: `prototype`, `find-animation-opportunities`, `remove-animations`, `ui-research`, `interrupt-ui`
- Własne, gdyby doszły potrzeby klubu: synchronizacja grafiku z Kalendarzem Google,
  kreator postów FB/IG z zatwierdzonych faktów, walidator pliku danych klubu (jak `check-data.mjs` w www32).

## Instalacja / odtworzenie

```bash
# 1) Emil (dokładnie ten podzbiór):
npx skills add emilkowalski/skills -p -y --copy -a claude-code \
  --skill emil-design-eng --skill animate --skill choreograph \
  --skill animation-performance --skill mobile-native --skill apple-design \
  --skill gestures --skill review-animations --skill improve-animations \
  --skill find-animation-opportunities --skill remove-animations --skill prototype

# 1b) Rozszerzenia P1 (cinematic/animacja/web design/programowanie/grafika) —
#     pełna lista i Tier 2: ROZSZERZENIA-SKILLI.md
npx skills add freshtechbro/claudedesignskills -p -y --copy -a claude-code --skill gsap-scrolltrigger
npx skills add anthropics/skills -p -y --copy -a claude-code --skill canvas-design --skill frontend-design --skill webapp-testing
npx skills add vercel-labs/agent-skills -p -y --copy -a claude-code --skill web-design-guidelines

# 2) Własne skille Reksia (z tego repo, do dowolnego projektu):
npx skills add adrianmikigo-cloud/reksio            # wszystkie własne
npx skills add adrianmikigo-cloud/reksio --skill reksio-fight-team

# 3) Kontrola / aktualizacja:
npx skills list
npx skills update
```

Własne skille działają od ręki też bez instalacji: `.claude/skills/<nazwa>`
to symlinki do `skills/<nazwa>` (jedno źródło prawdy).

## Struktura

```
.
├── AGENTS.md                  # zasady dla agentów pracujących w tym repo
├── skills/                    # własne: reksio-fight-team + 6 z pakietu Kowalski Skills
│   └── reksio-fight-team/
│       ├── SKILL.md
│       └── references/FAKTY.md   # zweryfikowane dane klubu + „do potwierdzenia”
├── .claude/skills/            # Emil (kopie, wg skills-lock.json) + symlinki własnych
├── .agents/skills/            # symlinki (kanoniczna ścieżka jak w repo 01)
└── skills-lock.json           # lockfile instalacji Emila
```

## Następne kroki

1. Uzupełnić sekcję **„Do potwierdzenia”** w `FAKTY.md` (adresy, telefon, grafik, ceny).
2. Przenieść kod kanonicznej strony (`www31` z repo `01`) — np. do `site/` — i oprzeć na `reksio-fight-team`.
3. Rozważyć Tier 2 dopiero przy realnej potrzebie (np. publikacja postów z grafiku).

Źródła: `adrianmikigo-cloud/01` (`www01`–`www03`, `www31`), `emilkowalski/skills`.
Licencja własnych skilli: MIT.
