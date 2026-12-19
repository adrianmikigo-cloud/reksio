# Rozszerzenia skilli Reksia — cinematic / animation / web design / programowanie / grafika reklamowa

Stan po instalacji P1 (2026-12-19): repo ma **68 aktywnych skilli** (w tym pakiet rolek FB/IG, grafika/logo/animacje 2D oraz relacje zdjęciowe poniżej)
(`npx skills list`). Zasada: rdzeń decyduje — `reksio-fight-team` + własne
Kowalski Skills + Emil core; rozszerzenia są doradcze/pomocnicze.
Ciężkie pakiety (wideo, WebGL) instalujemy **per projekt**, nie do rdzenia —
pełna inwentaryzacja źródeł: [`AUDYT-SKILLI.md`](AUDYT-SKILLI.md).

Statusy: ✅ jest w Reksio · 🚧 Tier 2 (masz w `02Bielon`/`03N` albo w paczce
zewnętrznej, instalacja na żądanie jedną komendą niżej) · ❌ świadomie nie.

## 🎬 Cinematic (film / wideo / rolki)

| Skill | Źródło | Status | Do czego Reksiowi |
| --- | --- | --- | --- |
| `gsap-scrolltrigger` | `freshtechbro/claudedesignskills` (masz w 02/03) | ✅ P1 | Kinowe sekcje strony: pinned scroll, parallax, reveals — stack www31 |
| **`reksio-reels`** ⭐ własny | `skills/reksio-reels` w tym repo | ✅ P1 rolek | Format rolek 9:16, napisy PL, muzyka, zgody rodziców, checklist FB+IG ([SPECS](skills/reksio-reels/references/SPECS-ROLEK.md)) |
| `remotion-*` (8/14: best-practices, create, render, captions, markup, multimedia, elements, studio) | `remotion-dev/skills` (02/03) | ✅ P1 rolek | Programowalne wideo: intro/outro, rolki z grafikiem, napisy do walk. Reszta Tier 2: docs, maps, saas, interactivity, license, upgrade |
| `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `slideshow` | `heygen-com/hyperframes` (02/03) | ✅ P1 rolek | HTML→wideo i slideshow z turnieju. Tier 2: `figma`, `remotion-to-hyperframes`, `agent-wrapped` (zainstalowane też: `reverse-any-video`, `style-sampling`) |
| `video-edit-master` | `twbst/agent-media-craft` (03N `.agents`) | ✅ P1 rolek | Montaż surowych klipów z telefonu pod rolkę |
| `blender-cinema-craft` | `twbst/agent-media-craft` (03N `.agents`) | 🚧 Tier 2 | Blender/filmik klubowy — poza formatem rolek |
| `comfyui` | `NousResearch/hermes-agent` (02/03) | 🚧 Tier 2/3 | Generatywne pipeline'y — ciężkie, tylko świadomy projekt |
| `youtube-downloader` | `daymade/claude-code-skills` (02/03) | ❌ | Tylko pobieranie; prawa do cudzych filmów — nie do Reksia |

## ✨ Animation (ruch / interakcje)

| Skill | Źródło | Status | Do czego |
| --- | --- | --- | --- |
| `gsap-scrolltrigger` | jw. | ✅ P1 | jw. |
| `find-animation-opportunities`, `remove-animations` | Emil (nowe w Reksiu) | ✅ P1 | Gdzie animować / co zdjąć — audyt ruchu strony |
| `prototype` | Emil | ✅ P1 | Kilka wersji komponentu naraz (Twój wzorzec wwwNN!) |
| `interrupt-ui`, `ui-research` | Emil upstream (nowsze niż lock w 01) | 🚧 Tier 2 | Przerywalność animacji; research UI przed budową |
| `lottie-animations` | freshtechbro (02/03) | ✅ P1 | Animacje 2D keyframe jako JSON (ikony, loadery, sting) |
| `svg-animations` | supermemoryai (02/03) | ✅ P1 | CSS/SMIL w SVG: draw-on ścieżki, morph, ikony |
| **`reksio-animacje-2d`** ⭐ własny | `skills/reksio-animacje-2d` | ✅ P1 | Przepisy keyframe: CSS/GSAP/Lottie/SVG/Remotion, logo sting, lower-thirds |
| `rive-interactive`, `threejs-webgl`, `react-three-fiber`, `babylonjs-engine`, `motion-framer` | freshtechbro (02/03) | 🚧 Tier 2/3 | Tylko gdy projekt świadomie idzie w 3D/interaktywne hero; framer/react = migracja stacku |

## 🎨 Web design

| Skill | Źródło | Status | Do czego |
| --- | --- | --- | --- |
| `frontend-design` | `anthropics/skills` | ✅ P1 | Nietuzinkowy kierunek wizualny, typografia bez „szablonu AI" |
| `web-design-guidelines` | `vercel-labs/agent-skills` | ✅ P1 | Audyt UI wg Web Interface Guidelines (a11y/UX) |
| `prototype` | Emil | ✅ P1 | jw. |
| `ui-ux-pro-max` | `nextlevelbuilder/ui-ux-pro-max-skill` (02/03) | 🚧 Tier 2 | Bazy stylów/palet/typografii pod wybór kierunku |
| `theme-factory` | `anthropics/skills` | 🚧 Tier 2 | Gotowe motywy kolorów/fontów do artefaktów i landingów |
| `design-taste-frontend`, `design-motion-principles` | untracked w `02Bielon/.agents` | 🚧 Tier 2 | Najpierw dopisz je do locka `02Bielon`, potem kopiuj |
| `pick-ui-library` | Emil | 🚧 Tier 2/3 | Dopiero przy React/TS i wyborze bibliotek UI |

Hierarchia przy konflikcie gustów: `reksio-fight-team` + `emil-design-eng`
wygrywają z `frontend-design`/`ui-ux-pro-max` (te są doradcami).

## 💻 Programowanie

| Skill | Źródło | Status | Do czego |
| --- | --- | --- | --- |
| `webapp-testing` | `anthropics/skills` | ✅ P1 | Programowe testy Playwright (uzupełnia wizualny `browser-visual-testing`) |
| `systematic-debugging`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `test-driven-development`, `writing-plans`, `finishing-a-development-branch` | `obra/superpowers` (15 zweryfikowanych) | 🚧 Tier 2 | Dyscyplina pracy: debug → testy → review → weryfikacja przed commitem. Instaluj **pojedynczo**, bez `using-superpowers` (ten wymusza skilla przed każdą odpowiedzią) |
| `deploy-to-vercel`, `vercel-cli-with-tokens` | `vercel-labs/agent-skills` | 🚧 Tier 2 | Własny `web-deploy` wystarcza; dołóż przy pipeline z podpiętym Vercel |
| `skill-creator` (Anthropic) / `writing-skills` (superpowers) | jw. | 🚧 Tier 2 | Meta: tworzenie/ewaluacja własnych skilli przy rozbudowie pakietu |
| `mcp-builder` | `anthropics/skills` | 🚧 Tier 3 | Tylko budowa własnych serwerów MCP (np. dostęp do danych klubu) |
| `vercel-react-best-practices`, `vercel-composition-patterns`, `vercel-react-view-transitions`, `vercel-react-native-skills` | `vercel-labs/agent-skills` | ❌ teraz | React/Next/RN — Reksio jest vanilla HTML/JS; wróć przy migracji stacku |

Luka w całym koncie: brak dedykowanego code-review/debug skillu — stąd
selekcja z `obra/superpowers` wyżej.

## 📣 Grafika reklamowa (plakaty / social / kampanie)

| Skill | Źródło | Status | Do czego |
| --- | --- | --- | --- |
| `canvas-design` | `anthropics/skills` | ✅ P1 | Plakaty PNG/PDF: turnieje, nabór, grafik zajęć |
| `slack-gif-creator` | `anthropics/skills` (masz w 02/03) | ✅ P1 rolek | Teaser GIF wycięty z rolki (konwencje Slacka → adaptacja FB/IG) |
| `algorithmic-art` | `anthropics/skills` (02/03) | 🚧 Tier 2 | Generatywne tła p5.js pod kampanie |
| `photo-editing-craft`, `photo-retouch-master` | `twbst/agent-media-craft` + `aipiratesMunich` (03N) | 🚧 Tier 2 | Retusz **prawdziwych** zdjęć klubowych. ⚠️ Czerwona linia Reksia bez zmian: zero AI-fotografii udających autentyk (`reksio-fight-team`) |
| `figma` (z hyperframes) | `heygen-com/hyperframes` | 🚧 Tier 2 | Tylko przy workflow w Figmie |
| `brand-guidelines` | `anthropics/skills` | ❌ jako-is | To brand **Anthropic**, nie Reksia. Docelowo: własny skill `reksio-brand` (logo/kolory/fonty po potwierdzeniu — patrz „Do potwierdzenia" w `FAKTY.md`) |

### Aktualizacja: logo + grafika ze zdjęć + napisy (zainstalowane)

- ✅ **`reksio-grafika-reklamowa`** ⭐ własny — logo (koncepty), plakaty ze zdjęć, efekty, typografia PL (przepisy: `skills/reksio-grafika-reklamowa/references/EFEKTY-I-TYPOGRAFIA.md`)
- ✅ `logo-design` (`kaankiziltug/logo-design-skill`) — brief → 3 koncepty SVG → testy 16px/mono → kit; `logo-generator` (`op7418`) — szybkie warianty/showcase
- ✅ `kinetic-typography` (`iart-ai`) — animowane napisy (generowanie napisów w ruchu)
- ✅ `photo-editing-craft` (`aipiratesMunich`, z 03N), `photo-retouch-master` (`twbst`, z 03N), `algorithmic-art` (Anthropic) — grafika ze zdjęć i tła generatywne
- 🚧 Tier 2 dalej: `ai-photo-restyler` (anime-restyle zdjęć; tylko jako jawna kreacja), `rive-interactive`, `diffusionstudio/lottie` (`text-to-lottie`, precyzyjny dialekt JSON), `Darkshanu/motion-graphics-skills` (kompilator keyframe RK4), `theme-factory`

### Aktualizacja 3: animacja do wideo i rolek (zainstalowane)

- ✅ **`reksio-video-animacja`** ⭐ własny — pipeline storyboard → animatic → sceny → głos/napisy → render/QA (przepisy i shotlista: `skills/reksio-video-animacja/references/TECHNIKI-I-SHOTLISTA.md`)
- ✅ Storyboard/rytuał: `storyboard-timeline-director`, `beat-sync-editing`, `shot-composition` | Techniki: `explainer-video`, `whiteboard-animation`, `javascript-animation`, `logo-animation`
- ✅ Keyframe'y liczone, nie zgadywane: `physics-spring-choreography` (sprężyny RK4), `svg-lottie-morph`, `text-to-lottie` (precyzyjny dialekt Lottie JSON)
- ✅ Analiza referencji: `reverse-any-video`, `style-sampling` (tylko struktura/rytm cudzych rolek)
- ✅ Głos i dźwięk: `text-to-speech` + `speech-to-text` + `sound-effects` (ElevenLabs — wymaga konta/klucza API), `podcast-audio-master` (czyszczenie głosu z telefonu)
- 🚧 Tier 2 dalej: `animation-principles`, `motion-art-direction`, `diagram-animation`, `isometric-animation` (iArt), `shader-procedural-bg`, `broadcast-export-qa` (Darkshanu — QA częściowo w SPECS rolek), `dubbing`/`music`/`voice-changer` (ElevenLabs), `blender-cinema-craft`, reszta Remotion (`docs/maps/saas/interactivity`)

### Aktualizacja 4: relacje zdjęciowe, kolaże i plakaty z wielu zdjęć (zainstalowane)

- ✅ **`reksio-relacje-zdjeciowe`** ⭐ własny — relacje z turniejów/wyjazdów/sali: selekcja i spójna obróbka większych paczek zdjęć, kadry z ringu i zdjęcia grupowe, przepisy montażu A–F (hero+pasek, 2×2, mozaika, kronika, plakat zapowiedzi, karuzela), podpisy i archiwum (workflow: `skills/reksio-relacje-zdjeciowe/references/WORKFLOW-RELACJI.md`)
- ✅ `reksio-grafika-reklamowa` rozszerzona o odsyłacz: logo, typografia i pojedynczy plakat/kreacja zostają tam; montaż wielu zdjęć i relacje foto prowadzi nowy skill
- ✅ Narzędzia wsparcia już aktywne: `photo-editing-craft`, `photo-retouch-master`, `canvas-design`, `logo-design`/`logo-generator`, `kinetic-typography`
- 🚧 Tier 2 dalej bez zmian: `ai-photo-restyler` tylko jako jawna kreacja, `blender-cinema-craft`, reszta Remotion/HyperFrames

## Komendy „na żądanie" (Tier 2 → P1 w tym repo)

```bash
# Cinematic / wideo
npx skills add remotion-dev/skills -p -y --copy -a claude-code --skill '*'
npx skills add heygen-com/hyperframes -p -y --copy -a claude-code --skill hyperframes --skill media-use --skill slideshow
npx skills add twbst/agent-media-craft -p -y --copy -a claude-code --skill blender-cinema-craft --skill video-edit-master

# Animation / Web design
npx skills add emilkowalski/skills -p -y --copy -a claude-code --skill interrupt-ui --skill ui-research
npx skills add freshtechbro/claudedesignskills -p -y --copy -a claude-code --skill lottie-animations
npx skills add nextlevelbuilder/ui-ux-pro-max-skill -p -y --copy -a claude-code --skill ui-ux-pro-max
npx skills add anthropics/skills -p -y --copy -a claude-code --skill theme-factory

# Programowanie / grafika reklamowa
npx skills add obra/superpowers -p -y --copy -a claude-code --skill systematic-debugging --skill verification-before-completion --skill requesting-code-review
npx skills add anthropics/skills -p -y --copy -a claude-code --skill slack-gif-creator --skill algorithmic-art --skill skill-creator
npx skills add vercel-labs/agent-skills -p -y --copy -a claude-code --skill deploy-to-vercel
```

Po instalacji zrób symlink jak reszta:
`ln -s ../../.claude/skills/<nazwa> .agents/skills/<nazwa>` i dopisz skill
do tabeli w `README.md`.
