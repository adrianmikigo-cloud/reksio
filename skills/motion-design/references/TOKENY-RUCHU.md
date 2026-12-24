# Tokeny ruchu — jedno źródło prawdy

Kanoniczny zestaw tokenów ruchu dla stron REKSIO. **Źródło w kodzie:**
[`site/css/reels.css`](../../../site/css/reels.css) (blok `/* TOKENY RUCHU */`
w `:root`). Ten plik opisuje, co który token znaczy i jak dodawać nowe — nie
duplikuj tu wartości, zmianę rób w CSS i zaktualizuj opis poniżej.

## Zestaw (stan na 2026-12-24)

| Token | Wartość | Do czego |
| --- | --- | --- |
| `--ease-out` | `cubic-bezier(.23,1,.32,1)` | wejścia, hover, press — start szybki, wyhamowanie |
| `--ease-in-out` | `cubic-bezier(.77,0,.175,1)` | przejścia stanów w obie strony (rozwijanie, zwijanie) |
| `--dur-fast` | `200ms` | mikrointerakcje: kolor, obramowanie, tło, press |
| `--dur-base` | `250ms` | karty i listy (hover całej karty) |
| `--dur-slow` | `280ms` | elementy hero (duże powierzchnie) |
| `--dur-image` | `350ms` | powiększenie zdjęć w kartach |
| `--dur-enter` | `300ms` | wejście nowych kart do siatki (`card-in`) |
| `--dur-marquee` | `38s` | pętla dekoracyjna — pasek przewijany |
| `--dur-reveal` | `420ms` | wejście większych bloków: hero, nagłówki sekcji, odsłanianie przy scrollu |
| `--stagger` | `70ms` | odstęp między kolejnymi elementami grupy (kaskada wejścia) |

Wartości krzywych pochodzą ze skilla `animate` (Emil Kowalski) i nie są
przybliżone — nie zamieniaj ich na „podobne".

## Jak używać

```css
/* źle — czas i krzywa wpisane na sztywno */
.filter { transition: color .2s; }

/* dobrze — token z :root */
.filter { transition: color var(--dur-fast) var(--ease-out); }
```

Wiele właściwości w jednej regule — każda dostaje ten sam token, nie skracaj
do `transition: all`:

```css
.button {
  transition: background var(--dur-fast) var(--ease-out),
              border-color var(--dur-fast) var(--ease-out),
              transform var(--dur-fast) var(--ease-out);
}
```

## Jak dodać nowy token

1. Sprawdź, czy któryś istniejący pasuje — w 90% przypadków tak.
2. Jeśli naprawdę nie: dodaj w `:root` w `site/css/reels.css` obok pozostałych,
   z nazwą mówiącą, **do czego** służy (`--dur-drawer`, nie `--dur-7`).
3. Dopisz wiersz w tabeli powyżej.
4. Użyj w regule. Zero wartości wpisanych na sztywno.

## Wzorce użycia (sprawdzone na stronie głównej)

### Wejście strony — kaskada bez konfliktu z RWD

Animujemy dzieci `.hero-copy` (`transform` + `opacity`), ale **nie** `.hero-art`
— ten element ma własne `transform` w breakpointach (`translate(5px,0) scale(.92)`),
więc klatki kluczowe z `transform: none` skasowałyby układ na telefonie. Dla
takich elementów używaj samego `opacity`.

 Przy okazji: opóźnienia kaskady muszą pokryć **wszystkie** dzieci. `.hero-copy`
ma ich 5, więc reguły `:nth-child(1..5)` + `:nth-child(n+6)` — inaczej ostatni
element wjeżdża pierwszy.

### Odsłanianie sekcji — bez ryzyka ukrycia treści

```css
.motion-on [data-reveal]{opacity:0;transform:translate3d(0,16px,0)}
.motion-on [data-reveal].is-revealed{opacity:1;transform:none}
.motion-on [data-reveal]:focus-within{opacity:1;transform:none;transition:none}
```

Klasę `.motion-on` dokłada JS **dopiero** po sprawdzeniu
`prefers-reduced-motion` i obecności `IntersectionObserver`. Bez JS albo przy
ograniczonym ruchu nic nie jest ukryte. `:focus-within` pilnuje, żeby element
odsłaniany nie był niewidoczny dla klawiatury.

### Pętla dekoracyjna musi dać się zatrzymać (WCAG 2.2.2)

Pasek przewijany chodzi w nieskończoność, więc ma przycisk pauzy
(`#tickerToggle`, `aria-pressed`) i zatrzymuje się sam: na `:hover`, przy
`:focus-within` i gdy zjedzie poza ekran (IntersectionObserver → `.is-offscreen`).
Przy `prefers-reduced-motion` przycisk jest ukrywany, bo animacji wtedy nie ma.

## Ograniczony ruch (reduced-motion)

W `site/css/reels.css` blok `@media (prefers-reduced-motion: reduce)`:

- `animation-duration: .01ms` + `transition-duration: .01ms` — stany zmieniają
  się **natychmiast**, ale nic nie znika i nie zostaje w połowie animacji;
- `.ticker-track` — pętla dekoracyjna zatrzymana wprost (`animation:none`).

Nie zastępuj tego `animation: none !important` na wszystkim bez zastanowienia:
przy animacjach z `fill: both` potrafi to zostawić element w stanie startowym
(niewidocznym). Wzorzec „prawie zero zamiast zero" jest bezpieczniejszy.

## Gdzie jeszcze obowiązują te tokeny

- Nowe strony w `site/` (docelowy kod `www31`) — kopiuj cały blok `:root`.
- Strony klubowe i projekty w `projects/`, jeśli używają CSS-a strony głównej.
- Skille, które proponują animacje (`animate`, `choreograph`, `gsap-scrolltrigger`)
  — mają **rozszerzać** ten zestaw, nie tworzyć równoległego.
