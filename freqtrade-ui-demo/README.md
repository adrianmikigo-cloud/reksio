# Freqtrade UI — Demo (prawdziwy podgląd rynku + osobna symulacja)

Statyczny panel edukacyjny na GitHub Pages. **Nie uruchamia bota i nie składa zleceń.** Zakładka **Dane live** pobiera publiczne, tylko do odczytu notowania spot z Binance; pozostałe elementy handlu i backtestu są osobną symulacją.

Interfejs otrzymał nowy styl Market Lab (ciemny grafit + limonkowy akcent, układ responsywny, dopracowane stany focus/hover/press). GSAP odpowiada progresywnie za krótkie wejście i przejścia między zakładkami; przy `prefers-reduced-motion` albo niedostępności CDN animacje są pomijane, a funkcje pozostają dostępne.

## Zakładki (15)

| Zakładka | Zawartość |
|---|---|
| **Dashboard** | Wirtualne saldo, P&L, historia, dziennik, panel ryzyka |
| **Handel** | Symulowane LONG/SHORT, SL/TP, alerty i historia |
| **Backtest** | 9 uproszczonych strategii na syntetycznych danych |
| **Strategie** | Opisy funkcji Freqtrade i przykładowe strategie |
| **Snapshot** | Historyczny snapshot i tabela cen symulowanych — nie notowania live |
| **Dane live** | Publiczne tickery Binance Spot, 24h high/low/volume oraz świece OHLCV |
| **Wykresy** | Świece i wskaźniki z cen symulowanych |
| **Hyperopt/AI** | Demonstracyjne wyszukiwanie parametrów i FreqAI |
| **Logi/Telegram** | Strumień przykładowych logów i chat komend demo |
| **Przewodnik** | Interaktywny spacer po symulacji |
| **Scenariusze** | Wzrost, spadek, konsolidacja i szok cenowy w symulatorze |
| **Grid/DCA** | Grid, symulacja DCA i kalkulator ryzyka |
| **Biblioteka** | Presety strategii, JSON, przykładowy kod i alokacja portfela |
| **Ustawienia** | Parametry symulacji i dane zapisane lokalnie |
| **Pomoc** | Słownik i opis funkcji Freqtrade |

## Dane z giełdy — osobna zakładka

- Źródłem jest **Binance Spot Public REST API** (`api.binance.com` z zapasowymi hostami API Binance).
- Pobieramy publiczne notowania ticker dla ośmiu par USDT oraz 48 świec OHLCV dla wybranej pary/interwału.
- Tabela odświeża się co 15 sekund, a świece co 60 sekund **tylko kiedy otwarta jest zakładka Dane live**. Można też odświeżyć ręcznie.
- Nie są wymagane klucze API. Strona nie ma uprawnień do konta ani składania zleceń.
- Jeśli API, sieć lub CORS nie pozwalają pobrać danych, panel pokaże błąd i **nie zastąpi danych cenami symulowanymi**.
- Live dane są odseparowane: nie zmieniają cen używanych w wirtualnym handlu, backtestach, Grid/DCA ani scenariuszach.

## Symulacja pozostaje oddzielna

Dashboard, Handel, Snapshot (tabela demo), Wykresy, Grid/DCA, Backtest i Scenariusze nadal używają danych syntetycznych. Symulowane pieniądze i wyniki nie są połączone z Binance. Grid, DCA, FreqAI i Hyperopt w tym panelu są demonstracjami koncepcji, a nie silnikiem Freqtrade.

## Pozostałe funkcje

- Przewodnik: wybór pary → pozycja wirtualna → ocena ryzyka → zamknięcie.
- Scenariusze syntetyczne: wzrost, spadek, konsolidacja, nagły szok; stop i reset.
- Panel ryzyka: ekspozycja, drawdown, ryzyko według SL i ostrzeżenia.
- PL/EN, tryb jasny/ciemny, eksport CSV/JSON i lokalny dziennik.

## Ograniczenia i bezpieczeństwo

- Publiczne API może mieć limity, przerwy techniczne lub ograniczenia dostępu w przeglądarce. Odczyt cen nie oznacza połączenia z kontem.
- Brak kluczy i backendu jest celowy. **Nie dodawaj sekretów API do pliku ani do GitHub Pages.**
- Dane giełdowe mogą być opóźnione i nie powinny być używane jako jedyne źródło do decyzji handlowych.
- Demo nie jest poradą inwestycyjną.

## GitHub Pages

W repo aplikacja jest publikowana jako folder `freqtrade-ui-demo/` pod adresem:

`https://adrianmikigo-cloud.github.io/reksio/freqtrade-ui-demo/`

Aby użyć w innym repo: skopiuj folder do repo z Pages lub `index.html` do katalogu publikowanego jako root.
