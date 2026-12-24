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
