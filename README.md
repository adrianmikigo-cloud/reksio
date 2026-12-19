# REKSIO Fight Team — repo skilli (tylko Reksio)

Osobne repo na skille agenta AI dla **Stowarzyszenia REKSIO Fight Team Skarszewy**
(licencjonowany klub PZKb; Skarszewy + Starogard Gdański; trenerzy Przemysław
„Reksio” Rekowski i Marina Marzena Soczek). Wydzielone z `adrianmikigo-cloud/01`,
żeby wersje strony (`www01` bazowa, `www02` Emil Kowalski, `www03` autentyczne
media, `www31` redesign 8×7) miały jeden, tylko-reksiowy zestaw skilli.

Repo trzyma też docelową strukturę strony (`site/`), projektów (`projects/`)
i biblioteki multimediów (`media/`) — kanoniczna mapa: [`STRUKTURA.md`](STRUKTURA.md).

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
| **`reksio-reels`** ⭐ własny | Rolki FB/IG 9:16: produkcja Remotion/HyperFrames, napisy PL, muzyka, zgody rodziców, publikacja. Szczegóły: `skills/reksio-reels/references/SPECS-ROLEK.md` |
| **`reksio-grafika-reklamowa`** ⭐ własny | Logo (koncepty SVG), plakaty ze zdjęć klubowych, efekty reklamowe/plakatowe, typografia i napisy PL |
| **`reksio-relacje-zdjeciowe`** ⭐ własny | Relacje foto z turniejów/wyjazdów/sali: selekcja większych paczek zdjęć, kolaże/montaże i plakaty z wielu fotografii (ring, grupy), podpisy, eksport i archiwum. Szczegóły: `skills/reksio-relacje-zdjeciowe/references/WORKFLOW-RELACJI.md` |
| **`reksio-animacje-2d`** ⭐ własny | Proste animacje 2D z keyframe: CSS/GSAP, Lottie, SVG draw-on, logo sting, napisy kinetyczne |
| **`reksio-video-animacja`** ⭐ własny | Animowane wideo/rolki end-to-end: storyboard, techniki 2D, voiceover/SFX, napisy auto PL, QA eksportu |

### ✅ Zewnętrzne — Emil Kowalski, tylko podzbiór webowy (12 szt., `.claude/skills/`)

`emil-design-eng`, `animate`, `choreograph`, `animation-performance`,
`mobile-native`, `apple-design`, `gestures`, `review-animations`,
`improve-animations`, `find-animation-opportunities`, `remove-animations`,
`prototype` — ten sam zestaw, który napędzał `www02`/`www31`, rozszerzony
o audyt/prototypowanie ruchu. Zapięte w `skills-lock.json`.

### ✅ Rozszerzenia tematyczne P1 (5 szt.) — patrz [`ROZSZERZENIA-SKILLI.md`](ROZSZERZENIA-SKILLI.md)

`gsap-scrolltrigger` (cinematic/animacja), `canvas-design` (grafika reklamowa),
`frontend-design` + `web-design-guidelines` (web design), `webapp-testing`
(programowanie). **Pakiet rolek FB/IG**: własny `reksio-reels` (w `skills/`) +
Remotion ×8, HyperFrames ×5, `video-edit-master`, `slack-gif-creator`.
**Grafika/logo/animacje 2D/relacje foto**: własne `reksio-grafika-reklamowa` +
`reksio-relacje-zdjeciowe` + `reksio-animacje-2d`, `logo-design` + `logo-generator`, `kinetic-typography`,
`lottie-animations`, `svg-animations`, `photo-editing-craft`,
`photo-retouch-master`, `algorithmic-art`.
**Animacja wideo/rolek**: własny `reksio-video-animacja` + `beat-sync-editing`,
`logo-animation`, `shot-composition`, `explainer-video`, `whiteboard-animation`,
`javascript-animation`, `physics-spring-choreography`, `svg-lottie-morph`,
`storyboard-timeline-director`, `text-to-lottie`, `reverse-any-video`,
`style-sampling`, głos/dźwięk: `text-to-speech`, `speech-to-text`,
`sound-effects`, `podcast-audio-master` (ElevenLabs wymaga klucza API).
Razem z rdzeniem: **68 aktywnych skilli**.

### ❌ Czego nie wgrywamy (i dlaczego)

| Skill(e) | Powód |
| --- | --- |
| `program-nauczania`, `oficjalne-wydania` (z `01`) | Edukacja/książki ISBN — zero związku z klubem sportowym |
| Pakiet gamedev z `01` (10 szt.: `game-feel`, `level-design`, …) | Reksio to nie gra |
| `docx`, `pdf` (anthropics), K-12, `translate-book` | Dokumenty/lekcje/tłumaczenia książek — nie teraz |
| Emil: `animate-expo`, `write-swift`, `ask-emil`, `ask-sonner`, `break-ui`, `pick-ui-library`, `animation-vocabulary`, `learn-taste` | Natywny Swift/RN, meta-Q&A, eksperymenty i słownik — strona Reksia jest statyczna (HTML/CSS/JS) |

### 🚧 Tier 2 — kandydaci na później (nie instalujemy teraz)

Pełna mapa kategorii (cinematic / animation / web design / programowanie /
grafika reklamowa) z gotowymi komendami: [`ROZSZERZENIA-SKILLI.md`](ROZSZERZENIA-SKILLI.md).
W skrócie: reszta pakietów wideo (`remotion-docs/maps/saas/...`, HyperFrames
`figma`/`reverse-any-video`/`style-sampling` — rdzeń rolek już jest), Emil
`ui-research`/`interrupt-ui`, selekcja z `obra/superpowers`, `ui-ux-pro-max`,
retusz zdjęć z `03N`. Własne na przyszłość: `reksio-brand`, synchronizacja
grafiku z Kalendarzem Google, walidator pliku danych klubu (jak `check-data.mjs` w www32).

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

# 1c) Pakiet rolek FB/IG:
npx skills add remotion-dev/skills -p -y --copy -a claude-code --skill remotion-best-practices --skill remotion-create --skill remotion-render --skill remotion-captions --skill remotion-markup --skill remotion-multimedia --skill remotion-elements --skill remotion-studio
npx skills add heygen-com/hyperframes -p -y --copy -a claude-code --skill hyperframes --skill hyperframes-cli --skill hyperframes-registry --skill media-use --skill slideshow
npx skills add twbst/agent-media-craft -p -y --copy -a claude-code --skill video-edit-master
npx skills add anthropics/skills -p -y --copy -a claude-code --skill slack-gif-creator

# 1d) Grafika ze zdjęć / logo / animacje 2D / napisy:
npx skills add kaankiziltug/logo-design-skill -p -y --copy -a claude-code --skill logo-design
npx skills add op7418/logo-generator-skill -p -y --copy -a claude-code --skill logo-generator
npx skills add iart-ai/kinetic-typography-skills -p -y --copy -a claude-code --skill kinetic-typography
npx skills add freshtechbro/claudedesignskills -p -y --copy -a claude-code --skill lottie-animations
npx skills add supermemoryai/skills -p -y --copy -a claude-code --skill svg-animations
npx skills add aipiratesMunich/photo-editing-craft -p -y --copy -a claude-code --skill photo-editing-craft
npx skills add twbst/agent-media-craft -p -y --copy -a claude-code --skill photo-retouch-master
npx skills add anthropics/skills -p -y --copy -a claude-code --skill algorithmic-art

# 1e) Animacja do wideo/rolek (storyboard, beat-sync, explainer, głos/SFX):
npx skills add Darkshanu/motion-graphics-skills -p -y --copy -a claude-code --skill physics-spring-choreography --skill svg-lottie-morph --skill storyboard-timeline-director
npx skills add iart-ai/motion-design-skills -p -y --copy -a claude-code --skill beat-sync-editing --skill logo-animation --skill shot-composition
npx skills add iart-ai/explainer-video-skills -p -y --copy -a claude-code --skill explainer-video --skill whiteboard-animation
npx skills add iart-ai/javascript-animation-skills -p -y --copy -a claude-code --skill javascript-animation
npx skills add diffusionstudio/lottie -p -y --copy -a claude-code --skill text-to-lottie
npx skills add elevenlabs/skills -p -y --copy -a claude-code --skill text-to-speech --skill speech-to-text --skill sound-effects
npx skills add heygen-com/hyperframes -p -y --copy -a claude-code --skill reverse-any-video --skill style-sampling
npx skills add twbst/agent-media-craft -p -y --copy -a claude-code --skill podcast-audio-master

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

Pełna mapa z zasadami i szablonami paczek: [`STRUKTURA.md`](STRUKTURA.md).

```
.
├── AGENTS.md / README.md / STRUKTURA.md     # zasady, wizytówka, mapa katalogów
├── AUDYT-SKILLI.md / ROZSZERZENIA-SKILLI.md # audyt i mapa kategorii skilli
├── skills/                    # własne skille (źródło prawdy)
├── .claude/skills/            # zewnętrzne wg skills-lock.json + symlinki własnych
├── .agents/skills/            # symlinki aktywnych skilli
├── skills-lock.json           # lockfile instalacji zewnętrznych
├── site/                      # kanoniczna strona (docelowo www31) + assets/ deploy
├── projects/                  # projekty jednorazowe/kampanie (_szablon + paczki)
└── media/                     # biblioteka: zdjecia/ (image), grafika/, audio/, wideo/
```

## Następne kroki

1. Uzupełnić sekcję **„Do potwierdzenia”** w `FAKTY.md` (adresy, telefon, grafik, ceny).
2. Przenieść kod kanonicznej strony (`www31` z repo `01`) do `site/` wg [`STRUKTURA.md`](STRUKTURA.md) i oprzeć na `reksio-fight-team`.
3. Rozważyć Tier 2 dopiero przy realnej potrzebie (np. publikacja postów z grafiku).

Źródła: `adrianmikigo-cloud/01` (`www01`–`www03`, `www31`), `emilkowalski/skills`.
Licencja własnych skilli: MIT.
