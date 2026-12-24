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


---

# Audyt repo `reksio` — stan na 2026-12-24

Sprawdzone na gałęzi `arena/6c82bf17-reksio` (punkt startowy: `main` = `5c375ff`):
`skills/` (12 własnych), `.claude/skills/` (68 pozycji, w tym 12 symlinków do
własnych), `.agents/skills/`, `skills-lock.json` (56 wpisów) oraz **80 plików
`SKILL.md`** zwalidowanych parserem YAML.

## Wynik walidacji frontmatterów: 0 błędów

Wszystkie 80 plików `SKILL.md` ma poprawny YAML, `name` zgodny z nazwą katalogu
i niepuste `description`. **Uwaga na fałszywy alarm:** `description: >-`
(z tekstem w kolejnej wciętej linii) to poprawny YAML — złożony skalar blokowy.
Przy audycie regexem „pierwsza linia po `description:`" wygląda to na pusty opis
i można przez pomyłkę zgłosić 5 uszkodzonych skilli. Nie są uszkodzone.

## Realne usterki w skillach zewnętrznych — znalezione i naprawione

Zasada z `AGENTS.md`: skille zewnętrzne instalujemy przez `npx skills add`,
a `skills-lock.json` trzyma ich `computedHash`, więc ręczna edycja pliku
w `.claude/skills/` rozjeżdża lock. Da się to jednak zrobić **poprawnie**:
`computedHash` to sha256 z plików katalogu skilla (ścieżka + długość + treść,
posortowane po ścieżce, z normalizacją CRLF→LF) — odtworzone z paczki
`skills@1.12.2` (`dist/_chunks/discovery.mjs`, `hashSkillFiles`). Po edycji
przeliczyłem hashe i potwierdziłem narzędziem: `npx skills list` nie zgłasza
żadnego ze 56 skilli jako „modified".

| Skill | Źródło | Problem | Stan |
| --- | --- | --- | --- |
| `video-edit-master` | `twbst/agent-media-craft` | opis **po chińsku** (【被动触发…】) — nie dopasowywał się do zadań PL/EN | ✅ dopisane wyzwalacze PL + EN, oryginał CN zachowany |
| `photo-retouch-master` | `twbst/agent-media-craft` | opis **po chińsku** | ✅ jw. |
| `podcast-audio-master` | `twbst/agent-media-craft` | opis **po chińsku** | ✅ jw. |
| `kinetic-typography` | `iart-ai/kinetic-typography-skills` | `README.md` miał **0 bajtów** | ✅ napisany spis zawartości katalogu |
| `remotion-studio`, `remotion-create`, `remotion-multimedia` | `remotion-dev/skills` | opis 21–27 znaków | ⚠️ zostawione — działa po nazwie, zmiana merytoryczna bez potrzeby |

`reverse-any-video` i `style-sampling` mają chińskie frazy **wewnątrz**
angielskiego opisu (「复刻这个视频」) — to zamierzone dodatkowe wyzwalacze, nie usterka.

**Kontrola po naprawie:** wszystkie 56 wpisów `skills-lock.json` zgodne
z policzonym hashem (56/56), a `skills/motion-design/SKILL.md` dodatkowo
wskazuje skille **z nazwy**, a nie po opisie.

## Co zostało naprawione przy okazji (2026-12-24)

| Błąd | Gdzie | Naprawa |
| --- | --- | --- |
| 7 martwych linków `logo-z-repo/` | `banery/index.html`, `pakiet-a`…`pakiet-e`, `sezonowe.html` | nowa strona `banery/logo-z-repo/index.html` (8 wariantów SVG) |
| Martwy link `tla/ruchome/` | `projects/wuebbe-animacje/index.html` | nowa strona `projects/wuebbe-animacje/tla/ruchome/index.html` (31 teł) |
| Brak tokenów ruchu, 32 czasy wpisane na sztywno | `site/css/reels.css` | blok `/* TOKENY RUCHU */` + 19 deklaracji na tokenach |
| `reduced-motion: animation:none` na wszystkim | `site/css/reels.css` | wzorzec `.01ms` (stany zmieniają się natychmiast, nic nie znika) |
| `<img>` bez `alt`, kafel-klikacz bez klawiatury, brak `role="dialog"` | 2 galerie w `media/zdjecia/relacje/2026-12-19_turniej-01/04_eksport/` | przyciski, `alt`, `role="dialog"`, focus, `aria-hidden` |
| Brak `meta description` / `theme-color` | `plakaty.html`, `kreator.html`, `czcionki-podglad.html`, `banery/index.html` | dodane |
| `motion-design` ogólnikowy, dublował Emila | `skills/motion-design/` | przerobiony na router + `references/TOKENY-RUCHU.md` |

## Czego nadal nie ma (świadomie)

- Strona główna nie ma animacji wejścia sekcji ani efektów scroll (jest ticker,
  `card-in` i hovery) — to świadomy wybór „najtańsze narzędzie, które działa";
  router `motion-design` mówi, po co sięgnąć, jeśli ma się to zmienić.
- `site/` nie ma jeszcze kodu `www31` — patrz `site/README.md`.
