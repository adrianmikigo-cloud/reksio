# Workflow relacji zdjęciowej REKSIO — paczki, selekcja, montaże, eksport

Detale do skilla [`reksio-relacje-zdjeciowe`](../SKILL.md). Założenie bazowe:
tylko prawdziwe zdjęcia klubowe; fakty i zgody jak w
[`reksio-fight-team`](../../reksio-fight-team/SKILL.md), logo/typografia jak
w [`reksio-grafika-reklamowa`](../../reksio-grafika-reklamowa/SKILL.md).

## 1. Szablon paczki

```text
media/zdjecia/relacje/2026-01-18_turniej-ligowy/
├── OPIS.md              # brief, źródło, zgody, wyniki, QA — wypełniaj na bieżąco
├── 00_originaly/        # kopia zapasowa oryginałów, tylko do odczytu
├── 01_wybrane/          # po selekcji, nazwy: nr_sekwencji_opis.jpg
├── 02_obrobka/          # kopie po korekcji/kadrowaniu (nieniszcząco)
├── 03_montaze/          # pliki źródłowe kolaży (HTML/SVG/projekt)
└── 04_eksport/          # finalne JPG/PNG pod kanały
```

Nazwy eksportów: `<data>_<slug>_<przepis>_<rozmiar>.jpg`, np.
`2026-01-18_turniej-ligowy_hero-pasek_1080x1350.jpg`. Bez polskich znaków
i spacji w nazwach plików; polskie znaki zostają w podpisach i napisach.

## 2. Selekcja — punktacja kadru

Ocen każdy kandydat w skali 0–2:

| Kryterium | 2 | 1 | 0 |
| --- | --- | --- | --- |
| Ostrość głównego podmiotu | ostra sylwetka/twarz | lekko miękka, akceptowalna | rozmazana akcja |
| Emocja / historia | widać sens zdarzenia | klimat bez akcji | przypadkowy kadr |
| Kompozycja | miejsce na napis, tło czyste | napis możliwy na polu | twarz w miejscu napisu |
| Różnorodność paczki | wnosi nowy element relacji | powtarza inny kadr | duplikat ujęcia |
| Zgody / bezpieczeństwo | wszystkie osoby OK | do docięcia/exkluzji fragmentu | osoba bez zgody w centrum |

Do publikacji bierz głównie dwójki; jedynki tylko jako kadry dowodowe
(trener, sprzęt, atmosfera), jeśli nie da się ich zastąpić.

### Shotlisty minimum

- **Turniej:** 1 szczyt akcji z ringu/maty, 1 reakcja/emocja, 1 trener
  w narożniku lub przy zawodniku, 1 detal (rękawice, pas, medal — tylko real),
  1 grupa/drużyna, 1 klimat sali/publiczności.
- **Wyjazd:** grupa w drodze lub przed halą (bez adresów wrażliwych),
  rozgrzewka, 2 kadry relacji właściwej, 1 detal miejsca, 1 zdjęcie grupowe.
- **Sala/trening:** sekwencja techniki (start → wykonanie → finał),
  korekta trenera ręką/głosem, sprzęt w użyciu, para ćwicząca bezpiecznie,
  ogólny plan sali z kilkoma grupami.
- **Ring:** wejście/ustawianie, wymiana ciosów, obrona/blok, reakcja
  narożnika/publiczności, podniesiona ręka tylko gdy wynik jest udokumentowany.
- **Grupowe:** ustawienie w 2 rzędach (stojący siedzący), 3 serie tego samego
  ustawienia, sprawdzenie każdego rzędu w powiększeniu 100%, osoby z tyłu
  widoczne nad ramionami poprzedniego rzędu.

## 3. Obróbka paczki (batch)

1. **Korekta globalna paczki:** ten sam balans bieli i profil kontrastu dla
   wszystkich kadrów z jednego miejsca/czasu; potem korekty jednostkowe.
2. **Kadrowanie:** najpierw docelowa proporcja (4:5 feed, 1:1 kwadrat,
   9:16 story/okładka, 3:2 lub 16:9 www), potem przesunięcie okna kadru —
   oczy/głowy nigdy przy samej krawędzi, stopy i ręce ciosu świadomie w/poza kadrze.
3. **Retusz minimalny:** kurz na obiektywie, drobne rozpraszacze na krawędzi;
   bez modelowania sylwetek, bez usuwania ludzi/sędziów/sprzętu ochronnego.
4. **Kolor:** umiarkowane nasycenie; skóra w odcieniach naturalnych także
   w świetle mieszanym sali; identyczny grade na kolażu (nie każdy kadr inny).
5. **Metadane:** kopie publiczne bez GPS; oryginały archiwalne zachowują EXIF.
6. **Ostrość:** wyostrzanie tylko na eksporcie docelowym; podgląd 100% na
   jednym kadrze akcji i jednym portrecie przed paczką.

## 4. Przepisy montażu z wielu zdjęć

Wspólne reguły: maks. 1 dominanta; równy gutter (przy 1080 px: 24–40 px);
promień rogów 0 lub mały, konsekwentnie; napis na przyciemnionym polu albo po nałożeniu gradient mapy;
logo poza twarzami; całość testowana w rozmiarze telefonu.

| Przepis | Użycie | Siatka | Uwaga |
| --- | --- | --- | --- |
| A. Hero + pasek | post po turnieju, plakat-wynik | góra 65% jedno zdjęcie akcji, dół pasek 3 małych (detal/trener/grupa) | małe kadry nadal ostre od 360 px szerokości |
| B. Podsumowanie 2×2 | szybka relacja FB/IG | akcja, emocja, trener, grupa | równe pola, podpis pod całością |
| C. Mozaika 6–9 | wyjazd, obóz, turniej całodniowy | 1 kadr ×2 pola + reszta równa | unikaj 9 twarzy dzieci bez zgód |
| D. Kronika pionowa | relacja story/karuzela 9:16 | 3 kadry w pionie + etykiety czasu/miejsca (tylko prawdziwe) | etykiety krótkie, bez adresów wrażliwych |
| E. Plakat zapowiedzi | nabór/zawody | cutout bohatera + 2 zdjęcia w ramkach, duży tytuł | dane tylko z FAKTY.md; maks. 2 efekty |
| F. Karuzela narracyjna | album IG | slide 1 hero, potem sekwencja techniki/akcji, ostatni grupa + CTA | kolejność = chronologia lub technika, nie przypadek |

Budowa: HTML/CSS/SVG (skalowalne, łatwa podmiana zdjęć) albo `canvas-design`
dla plakatu. Przy cutoucie: krawędzie maski sprawdź w powiększeniu, cień
zgodny ze światłem tła, brak aureoli na włosach.

## 5. Podpisy i alt texty — szablony robocze

Podpis buduj z faktów zapisanych w `OPIS.md`; puste miejsca uzupełnia tylko
osoba z dostępem do źródła. Nie publikuj szablonu z nawiasami.

```text
[Trening/zawody] w [miejsce potwierdzone] za nami.
Najpierw praca nad techniką, potem wspólne zakończenie zajęć.
[CTA tylko jeśli prawdziwe: np. „Zapraszamy na zajęcia — aktualny grafik w FAKTY/na stronie".]
#REKSIOFightTeam [maks. 2–3 dodatkowe, prawdziwe tagi]
```

Alt text (dla każdego eksportu): kto/co widać, co robi, kontekst miejsca;
bez wymyślania nazwisk. Przykład: „Zawodniczka REKSIO wykonuje kopnięcie
na treningu w sali; trener obserwuje z boku”.

Wyniki wpisuj tylko w formacie udokumentowanym, np. kategoria i miejsce
ze źródła; nie zamieniaj udziału w „medal”, nie dopisuj nazwisk rywali
spoza źródła.

## 6. Macierz eksportu

| Kanał | Rozmiar | Format | Uwaga |
| --- | --- | --- | --- |
| FB/IG post | 1080×1350 (4:5) | JPG sRGB | główny montaż relacji |
| FB/IG kwadrat | 1080×1080 | JPG sRGB | gdy kadr szeroki i pozwala na to kompozycja |
| Story / okładka rolki | 1080×1920 | JPG sRGB | strefa bezpieczna jak w `reksio-reels` |
| Karuzela IG | 1080×1350 każdy slide | JPG sRGB | spójny gutter i numeracja kadrów |
| WWW galeria | dł. bok 1600 px | JPG/WebP wg strony | oryginały poza repo strony |
| Druk A4 | proporcje A4, spad 3 mm z każdej strony | plik wg drukarni | nie obiecuj CMYK przy pipeline RGB |

## 7. QA przed publikacją (checklist)

- [ ] Każda osoba rozpoznawalna ma zgodę; dzieci — zgoda rodzica/opiekuna.
- [ ] Fakty w podpisie i na grafice zgodne z `OPIS.md` i FAKTY.md.
- [ ] Brak uciętej głowy/stopy kluczowe dla akcji; brak napisu na twarzy.
- [ ] Logo: potwierdzone albo jawny napis/koncept; cudze logo tylko z prawem.
- [ ] Glyph test: `Zażółć gęślą jaźń` w kroju/grafice napisu.
- [ ] Podgląd na telefonie (1× i z daleka) — tytuł czytelny w 2 s.
- [ ] Spójny kolor paczki; brak „innego” filtra na co drugim zdjęciu.
- [ ] Kopie publiczne bez GPS; nazwy plików bez polskich znaków/spacji.
- [ ] `OPIS.md` uzupełniony: źródło, fotograf, zgody, źródła wyników, narzędzia.

## 8. Szablon `OPIS.md` paczki

```markdown
# Relacja: <nazwa wydarzenia/treningu>
- Data i miejsce (tylko potwierdzone):
- Źródło zdjęć / fotograf / właściciel praw:
- Kanały i formaty:
- Zgody: [zakres; osoby wykluczone]
- Fakty do podpisu i ich źródło (zawodnicy, wyniki, kategorie):
- Logo: [potwierdzone / napis tymczasowy / koncept oznaczony jako koncept]
- AI użyte: [brak / tylko tło-stylizacja kreacji, opis]
- Wybrane kadry: [numery plików wg 01_wybrane]
- Montaż: [przepis A–F, plik źródłowy w 03_montaze]
- Eksporty: [lista w 04_eksport]
- QA: [data, kto sprawdził, uwagi]
```
