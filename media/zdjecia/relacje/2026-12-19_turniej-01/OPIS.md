# Relacja: turniej (paczka robocza 2026-12-19)

- Data paczki: 2026-12-19 (data obsługi/dodania zdjęć). Data i miejsce wydarzenia: **do potwierdzenia** (brak EXIF daty w plikach; na bannerach widać m.in. „Puchar Polski” i „Krajowe Zrzeszenie Ludowe Zespoły Sportowe” — nie wpisuję tego jako faktu wydarzenia bez źródła klubu).
- Źródło zdjęć: `media/zdjecia/01/` — 111 plików JPG dodanych przez użytkownika bezpośrednio do `media/zdjecia/`, przeniesionych do `01/` (commit 8ae58d1, PR #2).
- Kanały docelowe: FB/IG post i karuzela 1080x1350 (eksporty robocze).
- Zgody: **do potwierdzenia przed publikacją** — na kadrach są dzieci/młodzież; nie publikować bez zgód rodziców/opiekunów. Kadry z małym dzieckiem na podium celowo pominięto w głównym wyborze.
- Fakty do podpisu: brak potwierdzonych nazwisk/wyników/kategorii w tej paczce. Nie odczytuję wyników z fotografii — uzupełnić ze źródła klubu (protokół/komunikat) przed postem wynikowym.
- Logo: dostarczone przez użytkownika (`RTLogo.jpg`) — oryginał: `media/grafika/logo/zatwierdzone/RTLogo.jpg`; eksport transparentny: `media/grafika/logo/eksporty/reksio_logo_primary_transparent.png`. Loga organizatorów/federacji widoczne na bannerach zostają tylko jako element tła dokumentalnego.
- AI użyte: brak w zdjęciach. Eksporty złożono lokalnie (ImageMagick): przycięcia do formatów + pasek logo.

## Selekcja (`01_wybrane/` — kopie ze źródłowych UUID)

Podium:
- `podium_01_090fc2a9.jpg`, `podium_02_20c7bd12.jpg`, `podium_03_3280f06a.jpg`, `podium_04_9da2eaee.jpg`, `podium_05_c43fabfd.jpg`

Ogłaszanie wyników (podniesiona ręka zwycięzcy):
- `oglozenie_01_00787aa1.jpg`, `oglozenie_02_113e6487.jpg`, `oglozenie_03_27ad7837.jpg`, `oglozenie_04_40ae0a32.jpg`, `oglozenie_05_59fe168a.jpg`, `oglozenie_06_5ae125a1.jpg`, `oglozenie_07_92f3fbda.jpg`, `oglozenie_08_ebb57387.jpg`

Grupowe:
- `grupowe_01_0e46926f.jpg`, `grupowe_02_2c0d7737.jpg`, `grupowe_03_a2842365.jpg`, `grupowe_04_dab26779.jpg`

Detal:
- `detal_01_747472bc.jpg` (puchar z bliska)

Oryginały wszystkich 111 zdjęć zostają w `media/zdjecia/01/`; selekcja to kopie robocze.

## Eksporty (`04_eksport/`)

- `2026-12-19_turniej-01_podsumowanie_1080x1350.jpg` — kolaż główny: podium (hero) + 2 ogłoszenia + grupowe + pasek logo.
- `2026-12-19_turniej-01_podium_1080x1350.jpg` — pojedynczy kadr podium + pasek logo.
- `2026-12-19_turniej-01_ogloszenie_1080x1350.jpg` — pojedyncze ogłoszenie wyniku + pasek logo.
- `2026-12-19_turniej-01_grupowe_1080x1350.jpg` — pojedyncze grupowe + pasek logo.
- `podpis-propozycja.md` — propozycja podpisu bez nazwisk/wyników (do uzupełnienia po potwierdzeniu faktów).

## QA

- [x] Przejrzano próbkę i pełne arkusze kontaktowe 111 zdjęć; odrzucono techniczne duplikaty i kadry z małym dzieckiem z wyboru głównego.
- [ ] Podpis uzupełniony nazwą turnieju/datą/miejscem ze źródła klubu.
- [ ] Zgody na publikację twarzy dzieci potwierdzone.
- [ ] Wyniki/nazwiska (jeśli mają paść) potwierdzone protokołem/komunikatem.
- Opublikowano: [do uzupełnienia po publikacji]

## Plakaty (zrobione z tej paczki)

- `04_eksport/plakat_turniej_1080x1350.jpg` — plakat social 4:5: podium (hero) + ogłoszenie wyniku + grupowe + napis „EMOCJE NA MACIE I PODIUM” + logo klubu na białym badge'u. Kopia w `media/grafika/plakaty/`.
- `04_eksport/plakat_turniej_A4_2551x3579.jpg` — ten sam układ w proporcjach A4 ze spadem 3 mm (216x303 mm @300 dpi), RGB. Kopia w `media/grafika/plakaty/`. Uwaga: źródłowe logo ma 447 px, więc przy dużym druku znak będzie miękki; do druku profesjonalnego warto podmienić logo na SVG/wyższy eksport, gdy powstanie.
- Tekst plakatu jest ogólny (bez nazwy turnieju, daty, miejsca i wyników) — przed użyciem jako zapowiedzi wydarzenia uzupełnić prawdziwe dane ze źródła klubu.

## Propozycje efektów — podglądy (1080x1350, `04_eksport/`)

- `efekt_A_przenikanie_1080x1350.jpg` — **przenikanie bez dymu**: podium (góra) miękko przechodzi w kadry ogłaszania wyników, a dalej w zdjęcie grupowe (gradientowe przejścia między zdjęciami, efekt double-exposure w środkowym pasie).
- `efekt_B_podium_na_grupowym_z_dymem_1080x1350.jpg` — **z dymem (fight night)**: zdjęcie grupowe rozmyte i przyciemnione jako tło; kadrowane podium z zawodnikami na pierwszym planie z miękko wtapianą krawędzią (symulacja wycięcia); dym i iskry u podstawy podium; czerwona linia, pasek tytułowy i logo na białym badge’u.
- `efekt_C_podium_na_grupowym_bez_dymu_1080x1350.jpg` — ta sama kompozycja co B **bez dymu**: jaśniejsze, spokojne tło grupowe; wersja „czystego miksu”.

Uwaga techniczna: podglądy B/C symulują wycięcie postaci miękką krawędzią przenikania. Lokalne automatyczne wycinanie (grabCut, segmentacja MediaPipe) testowane na tym kadrze dało słabe krawędzie przy pełnych postaciach i nie nadaje się jako finał —prawdziwe ostre wycięcie alpha do wersji A4/druku wymaga ręcznego dopracowania (np. Photopea / remove.bg), a potem podmiany warstwy fg w układzie B/C. Efekt można miksować: np. B + „duch” ogłoszenia wyniku z A w tle za podium.

## Propozycje hollywoodzkie — 10 efektów (podglądy 1080x1350)

Pliki `04_eksport/hollywood_01_...`–`hollywood_10_...` + arkusz `hollywood_kontakt_10.jpg`:

1. **Bohater** — promienie światła za podium, duży tytuł, napisy końcowe (billing) i logo.
2. **Wybuch** — radialne smugi akcji + iskry za podium.
3. **Ukośny split** — diagonalne, poszarpane cięcie: podium (góra) / mata z ogłoszeniem (dół).
4. **Noir** — czarno-biały kadr, stożek reflektora, cień żaluzji; jedyna barwa to czerwień paska/logo.
5. **Retro** — sepia, kropki halftone i ziarno filmowe, tytuł w stylu retro.
6. **Neon** — czerwono-cyjanowa poświata konturów podium i świecąca siatka podłogi.
7. **Podwójna ekspozycja** — „duch” ogłoszenia wyniku i grupowego prześwituje za ostrym podium.
8. **Pop-art** — żółta gwiazda-wybuch, gruba biała obwódka postaci, komiksowy napis „WALKA!”.
9. **Teaser** — minimalizm: ciemne, rozmyte tło, małe podium na dole, dużo pustej przestrzeni, logo na dole.
10. **Epic sky** — dramatyczne niebo o zachodzie ze słońcem za podium, złoty tytuł serif, billing.

Uwagi: to podglądy kierunków (wycięcie podium symulowane miękką krawędzią, jak w propozycjach A/B/C). Po wyborze numeru/variantu robię wersję finalną: dopracowanie wycięcia, opcjonalny mix elementów (np. 7+2), A4 i 9:16.

## Kolejne efekty — napisy na obrazie (bez ramek) + nakładane wycięcia

Pliki `04_eksport/warstwy_01_...`–`warstwy_10_...` + arkusz `warstwy_kontakt_10.jpg`. Zasady tej serii: napisy i logo bezpośrednio na zdjęciu (bez pasków/ramek/badge’ów), wycięte sylwetki postaci nakładane warstwowo na inne zdjęcia.

1. **Podium na macie** — wycięte podium na tle zdjęcia z ogłoszenia; napis „DZIEŃ PODIUM” na górze kadru, logo na macie.
2. **Mistrzowie** — podium na grupowym tle; mniejsze wycięcie ogłoszenia w prawym górnym rogu; konturowy napis na górze.
3. **Trzy warstwy** — podium w tle + wycięcie ogłoszenia (lewy dół, lekki obrót) + grupowe (prawy dół); napis ukośnie przez środek.
4. **REKSIO outline** — wielki konturowy napis na zdjęciu podium (bez wycięć).
5. **Werdykt** — zdjęcie ogłoszenia + grupowe na dole; pionowy napis przy lewej krawędzi i napis u góry.
6. **Kolizja skal** — konturowe „WALKA” za podium, wycięcie ogłoszenia zachodzi na nogi zawodników.
7. **1 · 2 · 3** — przybliżenie mistrza w tle + wycięcie ogłoszenia z prawej; napis na dole zdjęcia.
8. **Jedna drużyna** — grupowe/podium z miękkim szwem po przekątnej; wycięty mistrz na szwie, napis na dole.
9. **Emocje foto-tekst** — litery „EMOCJE” wypełnione zdjęciem grupowym na tle podium + wycięcie ogłoszenia.
10. **Finał bez ramek** — miks: grupowe w tle, podium środek, ogłoszenie lewy dół, mistrz prawy górny róg; napisy na zdjęciu.

Uwaga: sylwetki wycięto maskami wielokątowymi (podglądy) — ostra krawędź alpha do finału/A4 wymaga dopracowania ręcznego, jak w poprzednich propozycjach.

## Kolejna seria (kolejne_01–10) — napisy na obrazie, warstwy, nowe motywy

Pliki `04_eksport/kolejne_01_...`–`kolejne_10_...` + arkusz `kolejne_kontakt_10.jpg`. Nadal: napisy i logo bezpośrednio na zdjęciu (bez ramek), wycięte sylwetki nakładane warstwowo.

1. **Gigant** — podium powiększone, przycięte krawędziami kadru, na tle ogłoszenia.
2. **Echa walki** — półprzezroczyste duchy ogłoszenia i grupowego za ostrym podium.
3. **Złoto** — napis wypełniony zdjęciem ogłoszenia na wielkim kadrze mistrza; małe podium w rogu.
4. **Taśma filmowa** — ukośne paski taśmy (ogłoszenie/góra, grupowe/dół) z podium pośrodku.
5. **Pojedynek** — mistrz (lewo), ogłoszenie (prawo) i podium (dół) w trzech warstwach.
6. **Ciemna gala** — ciemne tło grupowe, dym, poświata konturów podium, złoty napis serif na górze.
7. **Mozaika** — sześć kadrów z miękkimi szwami (bez ramek) + podium na środku.
8. **Pionowy napis** — litery R-E-K-S-I-O w pionie na zdjęciu podium + ogłoszenie na dole.
9. **Schody** — podium (góra-prawo), ogłoszenie (środek-lewo), grupowe (dół) schodkowo; napis po przekątnej.
10. **Finał mix 2** — duchy w tle, dym, podium i ogłoszenie warstwowo; napis „FIGHT TEAM” wypełniony zdjęciem na dole.

Jak poprzednio: podglądy z maskami sylwetek; finał wybranego wariantu = dopracowane wycięcie + A4/9:16 na życzenie.

## Seria „proms” — 10 grafik 1080×1920 w stylu galerii ReksioProms

Inspiracja (link od użytkownika): https://adrianmikigo-cloud.github.io/05/ReksioProms/ — galeria 52 grafik promocyjnych (ciemnogradowe tła, czerwień, dym, wielokrotne warstwy tych samych postaci w różnych skalach/opacity, duże napisy, logo u góry, warianty sponsorskie z dolnym panelem). Nowe grafiki wykonano od zera z fotografii turniejowych z tej paczki i logo klubu (`media/grafika/logo/`) — nie kopiowano plików z tamtej galerii.

Pliki `04_eksport/proms_01_...`–`proms_10_...` (1080×1920) + arkusz `proms_kontakt_10.jpg`:

1. **Siła. Charakter. Walka.** — podium jako duch w tle + ostre podium; napis schodkowy na dole.
2. **Podium** — konturowy napis XXL za wyciętym podium.
3. **Do końca** — ogłoszenie wyników duże u góry + podium na dole z lewej.
4. **Bez wymówek** — wersja czarno-biała (jak w galerii), kolorowe tylko logo i akcent napisu.
5. **Razem na macie** — duch podium u góry, podium środek, grupowe na dole.
6. **Zostań sponsorem** — styl sponsorski: dolne przyciemnienie, duży napis, oddziały (Skarszewy • Starogard Gdański) i zweryfikowany IG `@reksio_fight_team`; bez wymyślonych danych kontaktowych i logotypów sponsorów.
7. **Partnerstwo ma moc** — grupowe w tle + podium; napis sponsorski na dole (+ IG).
8. **Każda runda** — konturowe napisy za wycięciem ogłoszenia wyników.
9. **Hart ducha** — wielki wycięty mistrz przy lewej krawędzi na rozmytym ogłoszeniu, dym i iskry.
10. **Wspólna siła** — kolaż warstwowy (duch podium + ogłoszenie + grupowe na dole).

Format 9:16 jak w galerii referencyjnej. Sylwetki = maski podglądowe (finał/A4 po wyborze wariantu).

## Poprawa jakości — 3 testy po uwadze „słabe, nie wyszło dobrze”

Seria `proms_01–10` została odebrana jako słaba: napisy nachodziły na stopnie podium i nogi, sylwetki miały miękkie/poszarpane krawędzie, a warstw było za dużo naraz. Testy `poprawa_01–03` (1080×1920, arkusz `poprawa_kontakt_3.jpg`) stosują czystsze zasady:

1. **poprawa_01 Siła. Charakter. Walka.** — jedno ostre wycięcie podium z cieniem, ciemne tło, napis tylko w dolnej ciemnej strefie (bez nachodzenia na stopnie).
2. **poprawa_02 Zostań sponsorem** — pełne zdjęcie (bez wycinania), napis w dolnej przyciemnionej strefie pod stopniami.
3. **poprawa_03 Bez wymówek** — pełne zdjęcie czarno-białe, strefy tekstu u góry i na dole.

Po akceptacji kierunku seria „proms” zostanie przerobiona w tym standardzie i podmieniona na Pages; obecne pliki zostają w historii paczki.

## Seria „proms2” — przerobiona jakość (po uwadze użytkownika)

Pliki `04_eksport/proms2_01_...`–`proms2_10_...` (1080×1920) + arkusz `proms2_kontakt_10.jpg`. Ta sama dziesiątka haseł co seria „proms”, wykonana w standardzie testów „poprawa”: ostrzejsze sylwetki (blur 5) z cieniem i delikatną poświatą konturu, jeden bohater na grafikę, napisy wyłącznie w ciemnych strefach (bez nachodzenia na stopnie podium i twarze), pełne zdjęcia tam, gdzie wycięcie nie jest potrzebne. Po scaleniu zastępuje sekcję „proms” (v1) na stronie Pages; pliki v1 zostają w paczce jako historia.

1. Siła. Charakter. Walka. · 2. Podium (pełne zdjęcie) · 3. Do końca · 4. Bez wymówek (B&W) · 5. Razem na macie · 6. Zostań sponsorem (pełne zdjęcie) · 7. Partnerstwo ma moc (pełne zdjęcie grupowe) · 8. Każda runda · 9. Hart ducha · 10. Wspólna siła.
