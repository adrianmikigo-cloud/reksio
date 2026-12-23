# Logo wektorowe REKSIO Fight Team

- Data: 2026-12-23
- Status: **do akceptacji klubu**. Po akceptacji komplet można przenieść do `zatwierdzone/`.
- Źródło: `../anton-overlay/ReksioLogo-source.jpg` (1290×1291 px), napis FIGHT TEAM
  według `../anton-overlay/ReksioLogo-FIGHT-TEAM-Anton.png`.
- Metoda: przerysowanie na krzywe w kodzie, bez generowania obrazu przez AI.
- Font: FIGHT TEAM to Anton (SIL OFL 1.1, `../LICENSE-anton-font.txt`), zamieniony na
  ścieżki. Napis REKSIO jest odrysowany ze źródła, jego krój nie został ustalony.
- Podgląd: `index.html`.

## Którego pliku użyć

| Zastosowanie | Plik |
| --- | --- |
| Plakat, baner, strona na jasnym tle | `reksio_logo_primary_kolor` |
| Czarna koszulka, ciemna grafika | `reksio_logo_primary_ciemne-tlo` |
| Folia, naklejka, sitodruk | `reksio_logo_czyste_kolor`, `reksio_logo_czyste_ciemne-tlo` |
| Pieczątka, grawer, druk jednym kolorem | `reksio_logo_mono_czarny`, `reksio_logo_mono_bialy` |
| Sama tarcza, gdy nazwa stoi obok | `reksio_logo_znak_kolor`, `reksio_logo_znak_ciemne-tlo` |
| Profil FB/IG | `ikony/avatar-jasny-1080.png`, `ikony/avatar-ciemny-1080.png` |
| Karta przeglądarki, skrót na telefonie | `ikony/favicon.*`, `ikony/apple-touch-icon-180.png`, `ikony/ikona-*.png` |

Do drukarni wysyłaj PDF lub SVG, do internetu PNG lub SVG.

## Zasady użycia

- Kolory: czerwony `#DA2E2E`, czarny `#1B1B1B`, biały `#FFFFFF`. To wartości odczytane
  ze źródła, a nie potwierdzona paleta klubu. Pliki są w RGB; odpowiedniki CMYK/Pantone
  trzeba ustalić z drukarnią.
- Wersje kolorowe na jasne tło: od 200 px szerokości. Poniżej biały napis FIGHT TEAM
  z cienkim obrysem przestaje być czytelny.
- Od 64 do 200 px: wersja mono albo sam znak. Poniżej 64 px: favicon.
- Haft: przy logo o szerokości 10 cm obrys FIGHT TEAM ma ok. 0,3 mm, a linie palców
  są podobnie cienkie. Hafciarnia musi je pogrubić albo trzeba przygotować osobną wersję.
- Nie rozciągać, nie zmieniać kolorów, nie dodawać cienia ani drugiego obrysu.

## Różnice względem źródła

- Pominięte: szare paski na bokach zrzutu, kremowa poświata wokół tarczy i prawie
  niewidoczny stary napis FIGHT TEAM.
- Najdrobniejsze, blade kropki faktury ringu nie zostały odtworzone.
- Obrys ringu i boki tarczy są idealnie symetryczne (w źródle różniły się o ułamki piksela).
- Favicon ma pogrubioną kreskę i uproszczone palce, bo oryginalny rysunek znika
  w małym rozmiarze.

## QA

- [x] SVG i PDF bez bitmap i bez tekstu wymagającego fontu
- [x] Zgodność z obrazem źródłowym (tarcza, ring, REKSIO): 99,2% pikseli tej samej barwy
- [x] PDF zgodny z SVG we wszystkich ośmiu wersjach
- [x] Test favicony 16/32/48 px, wersji mono i głównej 64/120/200 px
- [x] Avatary mieszczą się w kole przycinanym przez FB/IG
- [ ] Akceptacja klubu
- [ ] Próbny wydruk lub haft
- [ ] Prawa do pierwotnego znaku potwierdzone przez klub
