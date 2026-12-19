# Specyfikacja rolek FB/IG — REKSIO (9:16)

Jeden master działa na Facebook Reels i Instagram Reels. Interfejs aplikacji
zmienia się — wartości stref bezpiecznych traktuj jako conservative-artistic
i zawsze potwierdź podglądem na telefonie w obu aplikacjach.

## Master i eksport

| Parametr | Wartość |
| --- | --- |
| Rozdzielczość | 1080×1920 (9:16) |
| Kodek / kontener | MP4, H.264, yuv420p |
| FPS | tyle co materiał źródłowy (zwykle 25 lub 30); nie konwertuj „bo tak" |
| Bitrate wideo | ok. 10–16 Mb/s (VBR) — master archiwalny bez stratnej kompresji dodatkowej |
| Audio | AAC 48 kHz, 128–192 kb/s; mowa bez przesteru, szczyty < −1 dBTP |
| Napisy | wypalone (PL, ąęłńśźż) + osobny plik `.srt` o tej samej nazwie |
| Okładka | 1080×1920 JPG/PNG (klatka z filmu lub projekt `canvas-design`) |

## Strefy ekranu (schemat)

```text
1080×1920
┌──────────────────────────────┐ 0
│  GÓRA: UI aplikacji          │ ← tu nie dawaj tekstu/CTA
│ ┌──────────────────────────┐ │
│ │                          │ │ ~150–250 px od góry: bezpieczny start
│ │   STREFA GŁÓWNA          │ │
│ │   twarz / akcja / napis  │ │ środek ekranu = najważniejsze
│ │                          │ │
│ └──────────────────────────┘ │
│  DÓŁ: opis, muzyka, przyciski│ ← ostatnie ~250–350 px: nie zasłaniaj
└──────────────────────────────┘ 1920
```

Zasady praktyczne:

- napis/hasło główne trzymaj w środkowych 60% wysokości; CTA („grafik w BIO",
  „zapisy") powtarzaj też głosowo/w napisach środkowych, nie tylko na dole;
- przyciski po prawej (IG) i pasek opisu na dole — twarze i sprzęt z dala od
  prawej krawędzi, gdy to możliwe;
- okładka profilu pokazuje środek kadru — tytuł okładki ustaw w środkowej
  części klatki.

## Napisy PL

- maks. 2 linie, krótkie frazy, podział po sensie; zdanie na ekranie ≤ ok. 42 znaki/linię przy 1080 px;
- font bold z polskim latin-ext; sprawdzaj znaki ą ę ł ń ś ź ż na podglądzie
  (brak glyphów = „krzaczki" dopiero po eksporcie);
- kontrast: jasny napis + ciemny obrys/cienka półprzezroczysta belka pod
  tekstem dynamicznym; nie stawiaj białego napisu na jasnej macie;
- mówione słowo klubu/transkrypcja: pilnowanie ortografii nazwisk
  (np. Rekowski, Soczek) i nazw turniejów — tylko jak w FAKTY.md.

## Muzyka i dźwięk

- wolno: natywna biblioteka audio w aplikacji FB/IG, muzyka własna klubu,
  utwory licencjonowane (licencja na social/video), dźwięk oryginalny klipu;
- nie wolno: zgrywanie muzyki z YouTube/streamingów bez licencji, cudzych
  lektoringów; komercyjne konta dostają czasem podmieniony/ wyciszony dźwięk —
  sprawdź podgląd po publikacji i reaguj podmianą na utwór z biblioteki.

## Nazewnictwo i archiwum projektu

W repo produkcyjnym (np. przyszłym `site/` lub osobnym folderze rolek):

```text
reels/2026-12-19_nabor-kickboxing-9x16/
├── master_v1.mp4            # 1080x1920
├── master_v1_pl.srt         # napisy PL
├── cover_v1.jpg             # okładka 1080x1920
├── opis-publikacji.md       # opis FB/IG, hashtags, data i miejsce publikacji
└── src/                     # kompozycja Remotion/HyperFrames + surowe klipy (linki/oryginały poza git)
```

Surowe klipy z telefonu trzymaj poza gitem (oryginały klubowe), w repo
zostają: kompozycje, master po akceptacji, napisy i opis.

## Checklist przed publikacją

- [ ] podgląd na telefonie: FB **i** IG (strefy, napisy, okładka, GIF/pierwsza klatka)
- [ ] hook w 1–2 s, brak pustych czołówek i długich ciemnych przejść
- [ ] napisy PL bez błędów; nazwiska i dane zgodne z `FAKTY.md`
- [ ] muzyka z legalnego źródła; audio bez przesteru i zerwań
- [ ] twarze dzieci tylko ze zgodą; brak cudzych klipów bez prawa
- [ ] opis z CTA (grafik/zapisy tylko z potwierdzonych danych), okładka ustawiona
- [ ] archiwum: `master + .srt + cover + src` w jednym folderze
