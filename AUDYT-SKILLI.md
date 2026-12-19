# Audyt skilli — wszystkie repo użytkownika (2026-12-19)

Stan na domyślnych gałęziach repo `adrianmikigo-cloud/*`, sprawdzony przez
API GitHuba: `skills-lock.json`, `.agents/skills/`, `.claude/skills/`, `skills/`
oraz pełne drzewa git (repo bez wyników poniżej przeszukane w całości,
`truncated=false`).

**Podsumowanie:** skille ma tylko **3 z 18 repo** — `01`, `02Bielon`, `03N`
(łącznie **172 unikalne nazwy** skilli). Wspólny rdzeń wszystkich trzech to
**23 skille**. Repo `reksio` na gałęzi `main` to jeszcze pusty szkielet —
16 skilli Reksia leży na gałęzi `arena/04a38641-reksio`.

## Repo bez żadnych skilli (14)

`04`, `05`, `05M`, `1` (puste repo), `10`, `AKBAU`, `akbau-group`,
`akbau-projekt`, `AKSOS`, `erp`, `HypeZone` (puste repo), `NumiPro`,
`register`, `SecureChat` — brak `skills/`, `.agents/skills/`,
`.claude/skills/`, `skills-lock.json` i dowolnego `SKILL.md` w drzewie.

## `01` — lock 43 · `.agents` 48 · `.claude` 44 · własne `skills/` 8

| Źródło | Skille |
| --- | --- |
| `emilkowalski/skills` (20) | pełny pakiet: `animate`, `animate-expo`, `animation-performance`, `animation-vocabulary`, `apple-design`, `ask-emil`, `ask-sonner`, `break-ui`, `choreograph`, `emil-design-eng`, `find-animation-opportunities`, `gestures`, `improve-animations`, `learn-taste`, `mobile-native`, `pick-ui-library`, `prototype`, `remove-animations`, `review-animations`, `write-swift` |
| gamedev (10) | `create-game-assets`, `game-feel`, `game-jam`, `game-ui-ux`, `input-systems`, `level-design`, `platformer`, `prototype-fast`, `puzzle`, `save-systems` |
| `anthropics/skills` (2) | `docx`, `pdf` |
| `anthropics/k12-teacher-skills` (4) | `k12-check-for-understanding`, `k12-lesson-differentiation`, `k12-lesson-plan-creation`, `k12-lesson-prep` |
| `deusyu/translate-book` (1) | `translate-book` |
| Własne z `01` (w locku 6) | `strony-www`, `web-deploy`, `web-quality`, `oficjalne-wydania`, `program-nauczania`, `tresci-z-internetu` |
| Własne w `skills/`, poza lockiem | `motion-design`, `browser-visual-testing` (są w `skills/`, brak ich w `.agents`/`.claude`) |
| W `.agents`, poza lockiem (5) | `academic-research`, `infographic-visualization`, `instructional-design`, `speechwriting-storytelling` (bez symlinków w `.claude`), `warsaw-five-art` ⭐ (własny skill projektowy) |

## `02Bielon` — lock 77 · `.agents` 79 · `.claude` 79 (pełna zgodność, +2 untracked)

W `skills/` dodatkowo 56 symlinków do `.agents/skills/` (duplikat lokalizacji).

| Źródło | Skille |
| --- | --- |
| `emilkowalski/skills` (20) | ten sam pełny pakiet co w `01` |
| `remotion-dev/skills` (14) | `remotion-best-practices`, `remotion-captions`, `remotion-create`, `remotion-docs`, `remotion-elements`, `remotion-interactivity`, `remotion-license`, `remotion-maps`, `remotion-markup`, `remotion-multimedia`, `remotion-render`, `remotion-saas`, `remotion-studio`, `remotion-upgrade` |
| `firecrawl/cli` (13) | `firecrawl`, `-agent`, `-alexandria`, `-crawl`, `-developer-index`, `-download`, `-interact`, `-map`, `-monitor`, `-parse`, `-research-index`, `-scrape`, `-search` |
| `heygen-com/hyperframes` (9) | `figma`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling` |
| `freshtechbro/claudedesignskills` (7) | `babylonjs-engine`, `gsap-scrolltrigger`, `lottie-animations`, `motion-framer`, `react-three-fiber`, `rive-interactive`, `threejs-webgl` |
| `anthropics/skills` (3) | `algorithmic-art`, `canvas-design`, `slack-gif-creator` |
| Własne z `01` (3) | `strony-www`, `web-deploy`, `web-quality` |
| Pojedyncze | `agent-browser` (vercel-labs), `scrapling-official`, `comfyui` (hermes-agent), `youtube-downloader`, `hf-cli` (huggingface), `defuddle` (obsidian), `svg-animations`, `ui-ux-pro-max` |
| W `.agents`, poza lockiem (2) | `design-motion-principles`, `design-taste-frontend` |

Rekordzista „tylko tu”: praktycznie cały stack wideo/media/scrapingu — w `01`
go nie ma.

## `03N` — lock 143 · `.agents` 85 · `.claude` 77 ⚠️ lock NIEzgodny z dyskiem

- **62 skille są w locku, ale ich nie ma w `.agents/skills/`** — w tym całe
  pakiety: `elevenlabs/skills` (14: `agents`, `dubbing`, `music`, `realtime`,
  `speech-engine`, `speech-to-text`, `text-to-speech`, `voice-changer`,
  `voice-isolator`, …), `yanghhu/miragea-voiceover-skills` (41 skilli
  voiceover/audio), manga/webtoon (`generatemangapage`, `base-webtoon-style`,
  `build-scroll-webtoon`), `ai-photo-restyler`, `lazybird-api`.
- **8 skilli w `.agents` bez symlinków w `.claude`:** `blender-cinema-craft`,
  `video-edit-master`, `photo-retouch-master`, `photo-editing-craft`,
  `podcast-audio-master`, `shortcast`, `layered-holo-card`, `threejs-parallax`
  (ostatnie 2 też poza lockiem).
- Poza tym ten sam media-stack co `02Bielon` (Emil 20, Remotion 14,
  Firecrawl 13, HyperFrames 9, freshtechbro 7, pojedyncze jak wyżej)
  + `twbst/agent-media-craft` (czwórka powyżej) i własne `strony-www`,
  `web-deploy`, `web-quality` z `01`.

Czyli `03N` wygląda na repo po dużej instalacji „na zapas”, której dysk
nie udźwignął w całości — lock obiecuje 143, działa ~85 (77 w Claude Code).

## Wspólny rdzeń (wszystkie 3 repo, 23)

Emil (20): `animate`, `animate-expo`, `animation-performance`,
`animation-vocabulary`, `apple-design`, `ask-emil`, `ask-sonner`, `break-ui`,
`choreograph`, `emil-design-eng`, `find-animation-opportunities`, `gestures`,
`improve-animations`, `learn-taste`, `mobile-native`, `pick-ui-library`,
`prototype`, `remove-animations`, `review-animations`, `write-swift`
＋ własne `strony-www`, `web-deploy`, `web-quality` z `01`.

## Wniosek dla repo Reksio

Zestaw w tym repo (7 własnych + 9 Emila) celowo jest szczupły wobec
77–143 w `02Bielon`/`03N`. Z tamtych pakietów do Reksia miałyby sens tylko
przy konkretnej potrzebie: `gsap-scrolltrigger` (już pokryte przez
`motion-design` + Emila), media wideo (`remotion-*`/`hyperframes-*`) dla rolek
FB/IG, `firecrawl-*`/`scrapling-official` do zbierania materiałów — reszta
(gamedev, K-12, voiceover ElevenLabs/Miragea, manga) jest Reksiowi zbędna.
`03N` warto kiedyś naprawić: rozjazd locka z dyskiem to proszenie się o kłopoty
przy `npx skills update`/`install`.
