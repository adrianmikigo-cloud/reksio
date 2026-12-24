# kinetic-typography — animowana typografia

Skill zewnętrzny (`iart-ai/kinetic-typography-skills`), zainstalowany przez
`npx skills add`. Plik `SKILL.md` jest jedynym źródłem prawdy — ten README jest
tylko spisem zawartości katalogu (był pusty, 0 B).

## Zawartość

| Plik | Co zawiera |
| --- | --- |
| [`SKILL.md`](SKILL.md) | kiedy używać, techniki reveal tekstu: CSS, GSAP SplitText, Framer Motion, Remotion + wyrażenia After Effects |
| [`references/reveal-recipes.md`](references/reveal-recipes.md) | gotowe przepisy na odsłanianie tekstu |

## Kiedy sięgać po ten skill

Gdy tekst ma się animować: nagłówek wjeżdżający po słowach albo znakach,
napis na ścieżce, zmiana wagi fontu, animowana plansza tytułowa, napisy do rolki.

Na stronach REKSIO zasady doboru ruchu i tokeny (czasy, krzywe, reduced-motion)
są w [`skills/motion-design`](../../../skills/motion-design/SKILL.md) — ten skill
ma rozszerzać tamten zestaw, nie tworzyć równoległego.

## Uwaga o aktualizacjach

To kopia zewnętrzna. `skills-lock.json` trzyma jej `computedHash`, więc zmiany
robimy upstream albo świadomie przeliczamy hash — inaczej `npx skills update`
zgłosi rozjazd.
