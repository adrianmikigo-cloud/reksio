# Kowalski Skills — pakiet tylko Reksio

Otwarty pakiet skilli (Agent Skills / `SKILL.md`) zawężony do **REKSIO Fight
Team Skarszewy**. Format zgodny ze specyfikacją [agentskills.io](https://agentskills.io/specification)
— działa z Claude Code, Cursor, Codex i 75+ agentami przez [`npx skills`](https://skills.sh).

Pełny pakiet dla wszystkich projektów www jest w repo `adrianmikigo-cloud/01`
(`skills/`); tu zostają tylko skille potrzebne Reksiowi + skill projektowy klubu.

## Skille

| Skill | Opis |
| --- | --- |
| [`reksio-reels`](reksio-reels/SKILL.md) | Rolki FB/IG 9:16: produkcja Remotion/HyperFrames, napisy PL, muzyka, zgody, publikacja i archiwum (patrz `references/SPECS-ROLEK.md`) |
| [`reksio-grafika-reklamowa`](reksio-grafika-reklamowa/SKILL.md) | Logo/koncepty SVG, plakaty ze zdjęć klubowych, efekty reklamowe i typografia PL (patrz `references/EFEKTY-I-TYPOGRAFIA.md`) |
| [`reksio-relacje-zdjeciowe`](reksio-relacje-zdjeciowe/SKILL.md) | Relacje foto z turniejów/wyjazdów/sali: selekcja paczek zdjęć, kolaże/montaże i plakaty z wielu fotografii (ring, grupy), podpisy FB/IG i archiwum (patrz `references/WORKFLOW-RELACJI.md`) |
| [`reksio-animacje-2d`](reksio-animacje-2d/SKILL.md) | Proste animacje 2D keyframe: CSS/GSAP/Lottie/SVG, logo sting, napisy kinetyczne (patrz `references/KEYFRAME-PRZEPISY.md`) |
| [`reksio-video-animacja`](reksio-video-animacja/SKILL.md) | Animowane wideo/rolki end-to-end: storyboard, techniki, voiceover/SFX, napisy auto, QA (patrz `references/TECHNIKI-I-SHOTLISTA.md`) |
| [`reksio-fight-team`](reksio-fight-team/SKILL.md) | ⭐ Projektowy: fakty REKSIO Fight Team (trenerzy, dyscypliny, grafik Skarszewy/Starogard, media FB/IG), struktura strony www31, czerwone linie. Detale: [`references/FAKTY.md`](reksio-fight-team/references/FAKTY.md) |
| [`strony-www`](strony-www/SKILL.md) | Budowa stron www od zera: stack, sekcje one-page, design system, animacje, RWD, formularze |
| [`motion-design`](motion-design/SKILL.md) | ⭐ Router ruchu na stronach: który skill włączyć (animate / choreograph / gsap-scrolltrigger / …), wspólne tokeny ruchu w `site/css/reels.css`, reduced motion i czerwone linie (patrz `references/TOKENY-RUCHU.md`) |
| [`browser-visual-testing`](browser-visual-testing/SKILL.md) | Testy przeglądarkowe: screenshoty, interakcje, viewporty, regresja wizualna |
| [`web-deploy`](web-deploy/SKILL.md) | Wdrażanie na GitHub Pages i Vercel, diagnoza błędów, weryfikacja po publikacji |
| [`web-quality`](web-quality/SKILL.md) | Audyt przed publikacją: HTML/CSS/JS, a11y, wydajność, SEO, RWD |
| [`tresci-z-internetu`](tresci-z-internetu/SKILL.md) | Treści z internetu: licencje (PD/CC), weryfikacja, cytowanie, atrybucja — m.in. media FB/IG klubu |

Niewgrywane z pakietu z `01`: `program-nauczania`, `oficjalne-wydania` (poza zakresem klubu sportowego).

## Instalacja

```bash
# z GitHuba (z dowolnego projektu)
npx skills add adrianmikigo-cloud/reksio

# tylko wybrane skille
npx skills add adrianmikigo-cloud/reksio --skill reksio-fight-team --skill strony-www

# globalnie (dostępne we wszystkich projektach)
npx skills add adrianmikigo-cloud/reksio -g

npx skills list    # lista zainstalowanych
npx skills update  # aktualizacja do najnowszej wersji z GitHuba
```

Skille Emila Kowalskiego (podzbiór webowy) instaluje się osobno — dokładne
polecenie jest w [`../README.md`](../README.md).

## Struktura (Agent Skills)

```
skills/
├── reksio-fight-team/
│   ├── SKILL.md
│   └── references/FAKTY.md   # opcjonalnie: detale ładowane na żądanie
├── reksio-reels/
│   ├── SKILL.md
│   └── references/SPECS-ROLEK.md
├── reksio-grafika-reklamowa/
│   ├── SKILL.md
│   └── references/EFEKTY-I-TYPOGRAFIA.md
├── reksio-relacje-zdjeciowe/
│   ├── SKILL.md
│   └── references/WORKFLOW-RELACJI.md
├── reksio-animacje-2d/
│   ├── SKILL.md
│   └── references/KEYFRAME-PRZEPISY.md
├── reksio-video-animacja/
│   ├── SKILL.md
│   └── references/TECHNIKI-I-SHOTLISTA.md
├── strony-www/
│   └── SKILL.md      # wymagane: frontmatter (name, description) + instrukcje
├── motion-design/
│   └── SKILL.md
├── browser-visual-testing/
│   └── SKILL.md
├── web-deploy/
│   └── SKILL.md
└── web-quality/
    └── SKILL.md
```

Każdy skill to katalog z `SKILL.md` (YAML frontmatter + Markdown). Opcjonalnie:
`scripts/`, `references/`, `assets/` — patrz [specyfikacja](https://agentskills.io/specification).

## Dodawanie nowego skilla

```bash
npx skills init moj-skill        # szablon SKILL.md
# lub ręcznie: skills/<nazwa>/SKILL.md z frontmatterem:
#   name: moj-skill        # musi = nazwa katalogu, [a-z0-9-], max 64 znaki
#   description: Co robi i kiedy używać (max 1024 znaki)
```

Zasady:

- `name` musi idealnie pasować do nazwy katalogu;
- `description` zawiera słowa kluczowe trafienia (PL + EN) — agent łączy skill na podstawie opisu;
- SKILL.md < 500 linii; szczegóły w plikach `references/` (ładowane na żądanie);
- do tego repo trafiają tylko skille potrzebne Reksiowi — reszta zostaje w `01`.

## Licencja

MIT
