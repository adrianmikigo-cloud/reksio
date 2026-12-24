# Reksio — jakie jeszcze efekty? (pomysły 41–60, niewyrenderowane)

- Data: 2026-12-24 · Status: **41–50 wyrenderowane 2026-12-24** (tabela: `OPIS.md`,
  arkusz kontaktowy: `arkusz-41-50.jpg`); 51–60 wyrenderowane 2026-12-24 jako szablony uniwersalne (schemat: `projects/szablony-animacji/SCHEMAT-ANIMACJI.md`); formaty T1–T5 nadal propozycje.
- Format docelowy bez zmian: 1080×1920 (9:16), 30 kl./s, logo czytelne na końcu,
  środek kadru wolny od przycisków FB/IG, bez dźwięku (muzykę dokłada aplikacja).

## Najpierw sprostowanie liczb

„30 rolek” to najpewniej pierwsze trzy dziesiątki paczki — w repo jest ich
**40** (`reksio_rolka-01-neon_v1.mp4` … `-40-kulki_v1.mp4`, silnik:
`src/silnik.py` + `src/r01_*.py` … `r40_*.py`). Osobno strona główna pokazuje
starszą paczkę **20 rolek** (`site/js/data/club-data.js`, `projects/rolki-logo/
render.py` — m.in. Glitch Impact, Laser Scan, Bounce In, Orbit 3D). Te dwie
paczki częściowo się dublują tematycznie, więc lista niżej jest różnicowana
względem **obu**.

## Co już jest (żeby nie powtarzać)

| Rodzina | Już zrobione |
| --- | --- |
| Światło | 01 neon, 02 sygnał/reflektor, 03 pas mistrzowski, 06 światła ringu, 23 hologram, 37 witraż |
| Natura/żywioły | 04 burza, 14 dym, 15 kałuża, 17 ogień, 20 mróz, 22 galaktyka, 26 głębina (ryby), 27 lawa, 34 piasek |
| Materiał/logo się buduje | 05 stal/iskry, 08 haft, 13 płynny metal, 16 pędzel, 21 szkło, 24 wycinanka, 25 graffiti, 31 owijki, 35 tatuaż, 38 magnes (ferrofluid), 39 zębatki, 40 kulki |
| Sport/uderzenie | 07 ciosy w beton, 18 worek bokserski, 19 gra (Runda 1/K.O.), 32 rentgen pięści |
| Cyfrowe | 09 trybuny LED, 10 tętno EKG, 33 tablica klapkowa, 36 stary film |
| Tekst/sezon | 11 święta, 12 Nowy Rok, 29 komiks (BACH!/ŁUP!), 28 flaga |
| Ruch/rozpad | 30 domino |

**Wniosek:** słabo pokryte są: (a) hooki typograficzne/sportowe inne niż gra
i komiks, (b) lokalny/sezonowy użytek klubowy, (c) formaty treści
(z prawdziwym materiałem), a nie tylko logo-stingi, (d) krótkie/loopowane
wersje użytkowe. Na tym skupiają się propozycje niżej — każdy numer to nowa
**mechanika**, a nie tylko nowe tło dla tej samej mechaniki.

## ⭐ Rolki 41–50 — wyrenderowane 2026-12-24

| Nr | Pomysł (slug) | Hook w pierwszych 2 s | Mechanika w `silnik.py` | Użytek | Nakład |
| --- | --- | --- | --- | --- | --- |
| 41 | **Combo Counter** (`combo`) | Cios nr 1 dokłada pierwszą warstwę logo, licznik leci x1→x3 | warstwy `maski()` (BIA/CZE/CZA) dokładane per „cios” + jednoliterowy/liczbowy napis kinetyczny (Oswald, jak w 33/36) + wstrząs `kamera()` | intro serii technik, energia walki | niski |
| 42 | **Pryzmat** (`pryzmat`) | Biały promień rozdziela się w tęczę i zapala znak | pasma kolorów z transformacji odległości (`odl()`), logo-pryzmat na czarnym, rysowane w kodzie | „czysty” share’owy sting, festyn/nabór | średni |
| 43 | **Termowizja** (`termowizja`) | Ciemny kadr „ociepla się”: żółty środek = logo | `rozmyj()` + gradient termiczny na progach maski, powolny bloom ciepła | wyróżnik feedu, nocne grafiki | niski |
| 44 | **Sito-druk** (`sito-druk`) | Rakla przejeżdża po kadrze, farba zostawia logo | przejeżdżająca maska-wipe (`tor()`/`prog()`) + siatka sita | **merch/koszulki**, nabór (pakiet startowy) | średni |
| 45 | **Mapa / pin** (`mapa-pin`) | Pinezka spada, pierścienie falują, w główce logo | siatka ulic rysowana w kodzie + puls (`gasnie()`); nazwy miast tylko ze zweryfikowanych `FAKTY.md` (Skarszewy, Starogard Gdański) | „gdzie trenujemy” — lokalny zasięg | średni |
| 46 | **Wireframe** (`wireframe`) | Węzły łączą się liniami, siatka rysuje kontur i wypełnia znak | punkty `punkty_w()` + linie po `obrys()`/konturach, potem fill warstwami `maski()` | digital/tech, różnica vs „Outline Draw” ze strony | średni |
| 47 | **Śnieg / zaspa** (`snieg`) | Płatki osiadają od górnych krawędzi, logo wyłania się z zaspy | próg na szumie (`szum()`) rosnący w czasie + pady; uwaga na QA migotania | zima (gru–sty), odwołania zajęć pogodowych* | niski |
| 48 | **Aurora** (`aurora`) | Fale światła tańczą nad ciemnym niebem, logo odbija się poniżej | `plyn()`+`szum()` na sine’ach zasłon, gwiazdy `punkty()` | nocne, bardzo „share’owe” tło też jako ruchome tło | średni |
| 49 | **Broadcast** (`broadcast`) | Czerwony pasek telewizyjny wjeżdża jak w transmisji sportowej | prostokątne belki + napis kinetyczny + mini-logo w rogu (poza strefą przycisków) | **szkielet pod relacje z turniejów** (z prawdziwym materiałem) | średni |
| 50 | **Sting 3 s + pętla** (`sting-loop`) | Najlepszy moment (np. 01/04/07) ścięty do 3 s, idealna pętla | kadrowanie czasu + przejście pętli jak w `tlo_film()` (`_tlo_jedna`) | intro/outro każdej rolki klubowej — najwyższa użyteczność | niski |

\* Śnieg jako sam efekt jest neutralny; komunikat o odwołanych zajęciach
wymaga najpierw potwierdzenia w `FAKTY.md` (grafik) — nie wymyślać.

## Rezerwa: rolki 51–60 (gdy pierwsze 10 się sprawdzi)

| Nr | Pomysł | Czym różni się od istniejących | Użytek / ryzyko |
| --- | --- | --- | --- |
| 51 | **Odlew w formie** | Strumień metalu wlewany do negatywowej formy (≠ krople chromu 13) | „odlewniczy” premium; iskry z `iskry()` |
| 52 | **Origami** | Składanie płaszczyzn papieru w znak (≠ warstwy wycinanki 24) | dziecięce grupy, warsztaty |
| 53 | **Puzzle** | Elementy zatrzaskują się z klikiem wizualnym (≠ odłamki szkła 21) | „ułóż sezon” / nabór; sporo pracy z podziałem maski |
| 54 | **Kreda taktyczna** | Strzałki i kropki trenera rysują akcję → logo (≠ klapki 33) | rolki „technika dnia” |
| 55 | **Bańki pod wodą** | Rosnące pęcherze łączą się w znak (≠ ławica ryb 26) | lato/obóz; spokojne tempo |
| 56 | **Dynia Halloween** | Wycinana dynia żarzy logo od środka | sezon październik; **powolne migotanie** (reguła QA z OPIS) |
| 57 | **Kreda chodnikowa** | Tęczowe kredy rysują logo na asfalcie | Dzień Dziecka (1.06) — grupy dziecięce z FAKTY |
| 58 | **Szkicownik (wrzesień)** | Długopis + linie zeszytu (≠ pędzel 16) | powrót do szkoły / nabór wrześniowy |
| 59 | **VHS tracking** | Pas zakłóceń na starcie stabilizuje się do czystego logo | klimat kaset walk z lat 90. (≠ kronika 36); ostrożnie z głębią glitcha |
| 60 | **Moneta / medal** | Obrót monetą, krawędź → awers = logo | wyniki/medale turniejów; prosty `kamera()`-obrót |

## Poza logo-stingami: formaty treści (ważniejsze niż kolejne „41”)

Kolejne 10 logo-animacji ma malejącą wartość. Realny zasięg dadzą formaty
z **prawdziwym materiałem klubowym** (specyfikacja: `skills/reksio-reels/
references/SPECS-ROLEK.md`, techniki: `skills/reksio-video-animacja/
references/TECHNIKI-I-SHOTLISTA.md`). Proponowane szablony (dane tylko
z `FAKTY.md`, brak = miejsce puste do uzupełnienia przez klub):

| Szablon | Co pokazuje | Czego wymaga od klubu |
| --- | --- | --- |
| T1 **Highlight beat-sync** | Cięcia treningowe/turniejowe w rytm muzyki + sting 50 na końcu | klipy z sali/wyjazdów, zgody (zwł. dzieci) |
| T2 **Technika krok po kroku** | Kinetic/whiteboard: 3 kroki akcji (kreda 54 jako tło) | scenariusz trenera, poprawne nazwy technik |
| T3 **Zapowiedź (VS / odliczanie)** | Rama broadcast 49 + data/miejsce | **potwierdzona data i przeciwnik** — dziś brak w FAKTY |
| T4 **Wynik końcowy** | Stamp wyniku + medal 60 / logo | **zweryfikowany wynik** — dziś brak wpisów |
| T5 **Nabór — end-card CTA** | Sting + tekst końcowy (grafik/kontakt) | **potwierdzony grafik i kontakt** — dziś „do potwierdzenia” |

## Szybkie wygrane bez nowych efektów

1. Wersje **3 s loop** najlepszych obecnych rolek (→ propozycja 50).
2. Wersja **mono czarno-biała** wybranych rolek (druk, awatary, naklejki).
3. **End-card** z logo + pustym polem CTA do złożenia w aplikacji
   (nie wpisywać dziś adresów/godzin/cen — patrz `FAKTY.md`).
4. Osobne **ruchome tła** dla 41–50 jak dla 21–40 (`python rNN_*.py tlo`).

## Zasady doboru i QA (jak przy 01–40)

- Nowy numer = nowa mechanika albo nowy użytek klubowy; sama zmiana tła
  to wariant, nie nowa rolka.
- Hook ≤ 2 s, logo czytelne na ostatniej klatce, strefa bezpieczna FB/IG.
- **Migotanie:** żadna ćwierć kadru nie błyska 3× w ciągu sekundy
  (dotyczy zwłaszcza 56 dyni i 59 VHS).
- Napisy po polsku: test glifów ąęłńśźż w docelowym kroju przed renderem
  (wzór: `skills/reksio-grafika-reklamowa/references/EFEKTY-I-TYPOGRAFIA.md`).
- Zero wymyślonych dat, wyników, cen i godzin — pola z `FAKTY.md`
  oznaczone „do potwierdzenia” zostają puste.
- Logo końcowe w kolorach klubu; wersje „z materiału sceny” oznaczać
  w `OPIS.md` jako kreacje, nie nowy znak (jak przy 01–40).

## Proponowany następny krok

1. Obejrzeć 41–50 w galerii (`index.html`) i wybrać te do publikacji.
2. Ewentualne poprawki: zmiana numeru w pliku `src/rNN_*.py` i ponowny render
   (arkusz próbny przed pełnym renderem: `python rNN_nazwa.py 0.5 2 4`).
3. Kolejne pomysły (51–60, formaty T1–T5) realizować dopiero po akceptacji klubu.
