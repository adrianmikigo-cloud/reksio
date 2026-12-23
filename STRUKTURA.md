# STRUKTURA.md — struktura katalogów repo REKSIO

Kanoniczna mapa repo: skille, strona www, projekty jednorazowe i biblioteka
multimediów. Zasady danych i czerwone linie: `AGENTS.md` oraz
[`skills/reksio-fight-team/references/FAKTY.md`](skills/reksio-fight-team/references/FAKTY.md).
Workflow mediów doprecyzowują skille: `reksio-relacje-zdjeciowe` (zdjęcia),
`reksio-grafika-reklamowa` (logo/plakaty), `reksio-reels` i
`reksio-video-animacja` (wideo/rolki).

## Zasady główne

1. **Jedno źródło prawdy per obszar:** skille w `skills/`, dane strony w
   `site/js/data/club-data.js`, źródła mediów w `media/`, paczki projektowe
   w `projects/<data>_<slug>/`.
2. **Media źródłowe vs kopie deploy:** `media/` trzyma oryginały robocze,
   selekcję i archiwum; `site/assets/` oraz `projects/<slug>/eksport/` trzymają
   kopie publikacyjne (zoptymalizowane pod kanał). Ścieżkę źródła wpisuj
   w `OPIS.md` paczki/projektu.
3. **Ciężkie oryginały poza Gitem:** surowe zdjęcia z telefonu, foldery
   `00_originaly/`, `_inbox/` po selekcji, surowe klipy i pliki projektowe
   programów graficznych nie trafiają do repo (patrz `.gitignore`). W repo
   zostają: wybrane eksporty po akceptacji, źródła montażu (HTML/SVG/kod),
   napisy, opisy i metadane paczki.
4. **Tylko prawdziwe media klubowe:** zero wygenerowanych „fotografii”
   udających autentyk; AI wolno do tła/tekstury/jawnej kreacji/plakatu.
5. **Nazwy ASCII:** katalogi i pliki bez polskich znaków i spacji; polskie
   znaki zostają w treści (podpisy, napisy, `OPIS.md`).
6. **Każda paczka ma `OPIS.md`:** źródło materiału, zgody, fakty i ich źródła,
   użyta licencja muzyki/głosu, eksporty, QA. Brak `OPIS.md` = paczka robocza,
   niepublikowalna.
7. **Wyniki/ceny/grafik tylko ze źródeł:** wartości „do potwierdzenia”
   z FAKTY.md nie trafiają ani do `site/`, ani do grafik/podpisów.

## Drzewo docelowe repo

```text
.
├── AGENTS.md                 # zasady pracy agentów w tym repo
├── README.md                 # wizytówka repo i lista skilli
├── STRUKTURA.md              # ten dokument — kanoniczna mapa katalogów
├── AUDYT-SKILLI.md           # audyt skilli z repo 01/02Bielon/03N
├── ROZSZERZENIA-SKILLI.md    # mapa kategorii skilli + Tier 2
├── skills-lock.json          # lock instalacji zewnętrznych skilli
├── .gitignore                # m.in. ciężkie oryginały poza gitem
│
├── skills/                   # WŁASNE skille (źródło prawdy)
│   ├── reksio-fight-team/    # skill projektowy + references/FAKTY.md
│   ├── reksio-relacje-zdjeciowe/
│   ├── reksio-grafika-reklamowa/
│   ├── reksio-reels/
│   ├── reksio-video-animacja/
│   ├── reksio-animacje-2d/
│   └── strony-www/, motion-design/, browser-visual-testing/,
│       web-quality/, web-deploy/, tresci-z-internetu/
├── .claude/skills/           # zewnętrzne (kopie wg locka) + symlinki własnych
├── .agents/skills/           # symlinki aktywnych skilli (ścieżka agentów)
│
├── site/                     # KANONICZNA STRONA (docelowo kod www31 z repo 01)
│   ├── README.md
│   │                         # strona główna Pages: ../index.html, archiwum: ../plakaty.html
│   ├── index.html            # po przeniesieniu www31
│   ├── css/                  # arkusze strony (zero inline CSS)
│   ├── js/
│   │   └── data/club-data.js # JEDNO źródło danych strony
│   └── assets/               # kopie deploy (zoptymalizowane)
│       ├── images/           # .webp (+ .jpg/.png) do strony
│       ├── video/            # krótkie pliki wideo strony, jeśli potrzebne
│       ├── audio/            # dźwięk strony, jeśli potrzebny
│       └── fonts/            # fonty z polskimi znakami (po licencji)
│
├── projects/                 # PROJEKTY JEDNORAZOWE / KAMPANIE
│   ├── README.md
│   ├── _szablon/             # szablon nowej paczki projektu
│   │   ├── OPIS.md
│   │   ├── brief/
│   │   ├── zrodla/           # linki/ścieżki do mediów z media/ (bez duplikatów)
│   │   ├── robocze/          # źródła montażu, szkice, warianty
│   │   └── eksport/          # finalne pliki do publikacji/dystrybucji
│   └── <YYYY-MM-DD>_<slug>/  # np. 2026-01-18_nabor-zima/
│
└── media/                    # BIBLIOTEKA MULTIMEDIÓW (źródła i archiwum)
    ├── README.md
    ├── zdjecia/              # IMAGE — prawdziwe zdjęcia klubowe
    │   ├── _inbox/           # surowe paczki do selekcji (poza gitem po obróbce)
    │   ├── biblioteka/       # kadry wieloletnie: sala/, ring/, trenerzy/,
    │   │                     # grupy/, sprzet/, detale/
    │   ├── relacje/          # paczki wydarzeń (szablon poniżej)
    │   │   └── _szablon/     # szablon paczki relacji (00_originaly poza gitem)
    ├── grafika/              # GRAPHICS — logo, plakaty, social, tła
    │   ├── logo/             # koncepty/ + zatwierdzone/ + eksporty/
    │   ├── plakaty/
    │   ├── social/           # posty/, karuzele/, stories/
    │   ├── tla-i-tekstury/   # tła bez logo + ruchome/ (pętle MP4), galeria index.html
    │   └── szablony/         # źródła szablonów (HTML/SVG), nie same eksporty
    ├── audio/                # AUDIO — tylko legalne źródła
    │   ├── voiceover/        # lektoring PL (w tym eksporty TTS z planu z licencją)
    │   ├── muzyka/           # utwory z licencją; licencję opisuje OPIS paczki
    │   ├── sfx/
    │   └── podcasty/         # zmontowane nagrania dłuższe
    └── wideo/                # VIDEO — klipy, rolki, animacje, filmy
        ├── klipy-zrodlowe/   # surowe ujęcia z telefonu (poza gitem)
        ├── rolki/            # paczki rolek (szablon poniżej)
        │   └── _szablon/     # OPIS.md + src/ + opis-publikacji.md
        ├── animacje/         # eksporty/źródła animacji 2D i motion (Lottie/SVG)
        ├── filmy/            # dłuższe materiały klubowe (mastery po akceptacji)
        └── okladki/          # okładki/miniatury serii i filmów
```

## `site/` — kanoniczna strona

- Trzyma **kod deployowalny** strony (docelowo `www31`): HTML/CSS/JS,
  `js/data/club-data.js` jako jedyne źródło treści, zero inline CSS,
  zero duplikowania danych w sekcjach.
- `site/assets/` to **kopie publikacyjne** wybrane z `media/` (webp do www,
  przycięte kadry). Oryginały i pełne paczki zdjęć zostają w `media/zdjecia/`.
- Nowe wersje strony (`www32`, …) powstają jako gałęzie/praca w `site/`;
  gdy wersja przestaje być kanoniczna, jej kod trafia do archiwum
  projektowego poza tym repo albo w osobny katalog archiwalny uzgodniony
  w decyzjach repo — nie dublujemy dwóch żywych stron naraz.

## `media/zdjecia/` — IMAGE

Przepływ: `_inbox/` → selekcja → `biblioteka/` (kadry wieloletnie) lub
`relacje/<data>_<slug>/` (paczka wydarzenia). Paczka relacji:

```text
media/zdjecia/relacje/2026-01-18_turniej-ligowy/
├── OPIS.md            # brief, źródło, zgody, fakty/wyniki i ich źródła, QA
├── 00_originaly/      # poza gitem — kopia oryginałów fotografa/telefonu
├── 01_wybrane/        # po selekcji
├── 02_obrobka/        # kopie po korekcji/kadrowaniu
├── 03_montaze/        # źródła kolaży (HTML/SVG/projekt)
└── 04_eksport/        # finalne JPG/PNG pod kanały (te trafiają do repo/sociali)
```

`biblioteka/` to kadry bez daty wydarzenia, wielokrotnego użytku: sala,
ring, trenerzy, grupy, sprzęt, detale. Galerie strony kopiują wybrane kadry
do `site/assets/images/`; nazwy plików w `site/assets/` mogą być krótsze,
ale w `OPIS.md` paczki zapisz mapowanie źródło → kopia www.

## `media/grafika/` — GRAPHICS

- `logo/koncepty/` — propozycje (SVG/PNG), jawnie koncepty do akceptacji.
- `logo/zatwierdzone/` — tylko brand zaakceptowany przez klub + kit eksportów;
  do czasu akceptacji folder zostaje pusty, a na grafikach używamy napisu
  „REKSIO Fight Team” albo konceptu oznaczonego jako koncept.
- `logo/eksporty/` — warianty mono/reverse/favicon/app-icon z zatwierdzonego znaku.
- `plakaty/`, `social/` — finalne kreacje; źródła szablonów w `szablony/`,
  wygenerowane tła/tekstury w `tla-i-tekstury/` (AI tylko jawnie jako kreacja).
- Nazwy: `reksio_logo_<wariant>_<kolor>.svg`,
  `<data>_<slug>_plakat_<rozmiar>.jpg` (np. `2026-01-18_nabor_plakat_1080x1350.jpg`).

## `media/audio/` — AUDIO

- `voiceover/` — finalne lektoringi PL; przy TTS zewnętrznym zapisuj w `OPIS.md`
  plan/licencję narzędzia i datę generowania (finały tylko z planu z licencją
  komercyjną, jeśli publikacja jest komercyjna).
- `muzyka/` — wyłącznie utwory z licencją (biblioteka platformy, zakup,
  licencja klubu); `OPIS.md` paczki wskazuje tytuł, źródło i zakres licencji.
  Muzyki z YouTube/streamingów bez licencji nie archiwizujemy jako „naszych”.
- Nazwy: `<data>_<slug>_voiceover_v1.mp3`, `<data>_<slug>_muzyka_licencja.mp3`.

## `media/wideo/` — VIDEO

Paczka rolki:

```text
media/wideo/rolki/2026-12-19_nabor-kickboxing/
├── OPIS.md            # brief, źródła klipów, muzyka/licencja, zgody, QA
├── src/               # kompozycja Remotion/HyperFrames + źródła montażu;
│                      # surowe klipy tylko jako linki/ścieżki (poza gitem)
├── master_v1.mp4      # 1080x1920 po akceptacji
├── master_v1_pl.srt   # napisy PL (po korekcie nazwisk)
├── cover_v1.jpg       # okładka 1080x1920
└── opis-publikacji.md # opis FB/IG, CTA tylko z potwierdzonych danych
```

`klipy-zrodlowe/` jest inboxem wideo (poza gitem po montażu);
`animacje/` trzyma źródła/eksporty motion (Lottie JSON, SVG, sting logo);
`filmy/` i `okladki/` — dłuższe materiały i ich miniatury.

## `projects/` — projekty jednorazowe

Używaj `projects/`, gdy efekt nie jest ani kanoniczną stroną, ani pojedynczą
paczką mediów z `media/` — np. kampania naboru (plakat + rolka + post),
pakiet na wydarzenie, materiały dla partnera. Projekt **linkuje** źródła
z `media/` (sekcja w `OPIS.md`), a w `eksport/` trafiają finalne dostawy.
Nie kopiuj całych paczek z `media/` do projektu bez potrzeby.

Nowy projekt: skopiuj `_szablon/`, nazwij `<YYYY-MM-DD>_<slug>/`
i wypełnij `OPIS.md` przed produkcją (cel, kanały, źródła, licencje/zgody,
fakty, formaty, QA).

## Konwencje nazw

| Element | Wzorzec | Przykład |
| --- | --- | --- |
| Paczka wydarzenia/projektu | `YYYY-MM-DD_slug` (ASCII, myślniki) | `2026-01-18_turniej-ligowy` |
| Eksport zdjęcia/grafiki | `<data>_<slug>_<typ>_<rozmiar>.jpg` | `2026-01-18_turniej_hero-pasek_1080x1350.jpg` |
| Wideo master | `master_v<N>.mp4` (+ napisy `master_v<N>_pl.srt`) | `master_v1.mp4` |
| Audio | `<data>_<slug>_<rodzaj>_v<N>.mp3` | `2026-01-18_relacja_voiceover_v1.mp3` |
| Logo | `reksio_logo_<wariant>_<kolor>.svg` | `reksio_logo_primary_mono.svg` |

Wersje: `_v1`, `_v2` przy zmianach po akceptacji roboczej; `_final` tylko
gdy plik jest zamkniętą dostawą i nie planujemy już podmiany. Nie nadpisuj
opublikowanego eksportu — dodaj nową wersję i popraw `OPIS.md`.

## Co w Git, a co poza

W repo trzymamy: skille i dokumentację, kod `site/`, źródła montażu
(HTML/SVG/CSS/JS, kompozycje rolek), wybrane eksporty po akceptacji
(m.in. master rolki, finalne grafiki, kadry www), napisy i `OPIS.md`.
Poza repo trzymamy: oryginały RAW/pełne paczki z telefonu, surowe klipy,
pliki robocze programów graficznych, skany zgód z danymi osobowymi
(w repo tylko metadana zgody w `OPIS.md`), muzykę bez prawa do redystrybucji.
Duże pliki wideo powyżej potrzeb archiwalnych rozważaj przez osobne
archiwum klubowe albo Git LFS — decyzja osobno, nie z rozpędu.

## Checklist nowego materiału

1. Materiał trafia do `media/zdjecia/_inbox/` albo `media/wideo/klipy-zrodlowe/`.
2. Powstaje paczka docelowa (`relacje/`, `rolki/` albo `projects/`) z `OPIS.md`.
3. Selekcja i obróbka na kopiach; oryginały nietknięte poza gitem.
4. Fakty, zgody i licencje (muzyka/głos/logo) zapisane w `OPIS.md`.
5. Eksport pod kanał; kopia www (jeśli dotyczy) do `site/assets/`.
6. QA: telefon, glyph test PL, twarze/zgody, logo, dane z FAKTY.
7. Po publikacji dopisz w `OPIS.md` kanały i datę publikacji.
