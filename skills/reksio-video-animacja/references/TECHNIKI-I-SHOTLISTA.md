# Techniki animowanego wideo + szablon shotlisty

## Mapa technik → skill → kiedy

| Technika | Skill | Kiedy w Reksio |
| --- | --- | --- |
| Storyboard / timeline pod BPM | `storyboard-timeline-director` | każdy film: kadry i cięcia przed produkcją |
| Ken Burns / slideshow ze zdjęć | `slideshow`, `media-use` | galeria turnieju, „tydzień na sali" |
| Kinetic typography | `kinetic-typography`, `remotion-captions` | hasła, napisy słowo-po-słowie w rolce |
| Explainer | `explainer-video` | „jak zapisać dziecko na zajęcia", zasady sali |
| Whiteboard (rysowanie) | `whiteboard-animation` | taktyka/combo krok po kroku, podpis trenera |
| Canvas film z foto | `javascript-animation` | foto-opowieść (np. droga młodego zawodnika) |
| Beat-sync cięcia | `beat-sync-editing` | klipy treningowe pod muzykę |
| Logo sting/animgrafika znaku | `logo-animation`, SVG draw-on | intro/outro serii rolek |
| Kadrowanie ujęć | `shot-composition` | plan przed montażem (9:16 center-safe) |
| Sprężyny zamiast zgadywanych ease | `physics-spring-choreography` | pop napisów/elementów, „żywe" wejścia |
| Proceduralny Lottie/morph | `svg-lottie-morph`, `text-to-lottie`, `lottie-animations` | ikony dyscyplin, loadingi, naklejki w ruchu |
| Voiceover TTS | `text-to-speech` (ElevenLabs, API) | lektor bez nagrywania; PL sprawdź wymowę nazwisk |
| Transkrypcja do napisów | `speech-to-text` | surowe `.srt` → korekta człowieka |
| SFX | `sound-effects` | whoosh przejść, stłumione uderzenia (nie przesada) |
| Mastering głosu z telefonu | `podcast-audio-master` | szum sali, pogłos → czysta mowa |
| Analiza referencji | `reverse-any-video`, `style-sampling` | rozpracowanie rytmu/struktury cudzej rolki (tylko struktura!) |
| QA eksportu | `broadcast-export-qa` + SPECS-ROLEK | głośność, kodeki, napisy, podgląd tel. |

## Szablon shotlisty (przykład: 20 s rolka „Nabór")

| # | Timecode | Ujęcie/technika | Tekst na ekranie | Audio | Źródło |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,0–1,5 | Hook: najlepszy klip treningu (beat-sync) | „KICKBOXING W SKARSZEWACH" | muzyka od uderzenia + SFX hit | klip klubowy |
| 2 | 1,5–6 | Ken Burns foto sali | „Dzieci • młodzież • dorośli" | voiceover start | zdjęcia www03 |
| 3 | 6–12 | Whiteboard: 3 kroki zapisu | 1. przyjdź na salę 2. … 3. … | lektor te kroki | dane z FAKTY |
| 4 | 12–17 | Kinetic: grafik miasta | konkretny dzień/godzina (tylko z FAKTY!) | muzyka ciszej (ducking) | grafik klubowy |
| 5 | 17–20 | Logo sting + CTA | „Zapisy: [kontakt z FAKTY]" | sting + fade muzyki | `logo-animation` |

Reguły: jeden przekaz na wiersz; tekst ekranowy czytelny w < cięciu;
każdy wiersz ma źródło (klip/zdjęcie/dane) — brak źródła = wiersz do usunięcia.

## Animatic przed produkcją

Złóż same ramki/klipy w czasie z tempem głosu lub metronomem BPM.
Test: osoba z klubu po jednym obejrzeniu powtarza przekaz i CTA.
Dopiero gdy animatic przechodzi, wydajesz czas na sceny i render.
