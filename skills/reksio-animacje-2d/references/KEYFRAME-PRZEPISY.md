# Przepisy keyframe — proste animacje 2D

Minimalne, działające przepisy. Dostrajaj czasy/easing do materiału,
nie kopiuj czasów 1:1 między rolką (24/30 fps) a webem (CSS ms).

## 1) CSS: fade-up i pop (web)

```css
@keyframes rks-fade-up {           /* wejście sekcji/napisu */
  from { opacity: 0; transform: translateY(18px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes rks-pop {               /* akcent/ikona */
  0%   { transform: scale(.92); }
  60%  { transform: scale(1.05); }
  100% { transform: scale(1); }
}
section-in { animation: rks-fade-up .6s cubic-bezier(.22,.61,.36,1) both; }
@media (prefers-reduced-motion: reduce) {
  section-in { animation: none; }   /* stan końcowy od razu */
}
```

## 2) GSAP: stagger liter/słów i timeline

```js
gsap.from('.tytul .słowo', { yPercent: 110, opacity: 0, duration: .7,
  ease: 'power3.out', stagger: .06 });                 // kinetic na web
gsap.timeline()
  .to('#znak', { strokeDashoffset: 0, duration: .9, ease: 'power2.inOut' })
  .from('#klub-nazwa', { y: 14, opacity: 0, duration: .45 }, '-=0.25')
  .from('#klub-podpis', { opacity: 0, duration: .4 }, '-=0.2');
```

## 3) SVG draw-on (logo sting)

Ustaw `pathLength="100"`; rysowanie = `stroke-dasharray: 100` i animacja
`stroke-dashoffset` 100 → 0. Działa w CSS, GSAP i (jako klatki) w Remotion.

```css
.obrys { stroke-dasharray: 100; stroke-dashoffset: 100;
         animation: rysuj .9s ease-in-out forwards; }
@keyframes rysuj { to { stroke-dashoffset: 0; } }
```

## 4) Lottie: szkielet keyframe (JSON)

Plik `.json` (Bodymovin): pola `fr` (fps), `ip/op` (klatki start/end),
`w/h`; warstwa kształtu `ty:4`; **każdy prymityw w grupie `ty:"gr"` kończącej
się transformem `tr`** (bez tego canvas bywa pusty bez błędu); kolory 0–1 RGBA;
keyframe: `{ "t": klatka, "s": [start], "e": [end], "i"/"o": easing handles }`.
Animuj transform warstwy (`p` pozycja, `s` skala %, `r` rotacja, `o` krycie).
Weryfikuj eksportem klatek start/mid/end — pusty kadr = błąd grupowania.
Skill: `lottie-animations`; tylko na licencjach — cudze Lottie nie do repo bez praw.

## 5) Remotion: napisy i sting (rolki)

- `useCurrentFrame()` + `interpolate` (liniowy zakres) lub `spring`
  (fizyka pop dla napisu/logo) — przepis na klatkę: każde wejście ma
  `frame < start`, `start..start+dur`, `> koniec` (stan końcowy zostaje).
- Kinetic captions: bieżące słowo podświetlone, reszta przygaszona;
  zmiana słowa co frazę z transkrypcji, nie co znak (szybsze = nieczytelne).
- Sting: 0–18 kl. draw/pop znaku (spring), napis fade-up od kl. 14,
  trzymaj ostatnie ≥12 kl. na spokojnym kadrze (okładka rolki).

## 6) Pętle i rytm

- pętla: ostatnia klatka = pierwsza (te same wartości) albo jawne `loop`
  z crossfade 4–6 klatek; loader 1–1,5 s.
- beat rolki trzymaj w `reksio-reels` (hook 1–2 s); animowane napisy
  nie mogą wyprzedzać mowy widza — max ±2 klatki względem słowa.

## Checklist

- [ ] storyboard: pozy kl./czasy wypisane przed kodem/JSON-em
- [ ] easing celowy (wejście/mid/akcent), stagger ≤ 80 ms
- [ ] tylko transform/opacity/stroke (web); brak layout-thrash
- [ ] klatki start/mid/end obejrzane; zatrzymany kadr działa jak plakat
- [ ] `prefers-reduced-motion` (web) / brak strobo (rolki)
- [ ] fonty napisów z PL znakami; dane z FAKTY.md
