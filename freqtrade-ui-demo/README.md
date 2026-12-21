# Freqtrade UI — Full Demo MAX+ (bez bota i backendu)

Rozbudowane, statyczne demo edukacyjne w stylu FreqUI. Działa w przeglądarce i może być opublikowane na **GitHub Pages** — bez serwera, bota, kluczy API i połączenia z giełdą. Ceny i transakcje są syntetyczne. **To nie jest handel ani porada inwestycyjna.**

## Zakładki (14)

| Zakładka | Funkcje demo |
|---|---|
| **Dashboard** | Equity, P&L, historia, dziennik lokalny i eksport CSV |
| **Handel** | Wirtualne LONG/SHORT, dźwignia, SL/TP, alerty i historia |
| **Backtest** | 9 uproszczonych strategii, parametry, wyniki i CSV |
| **Strategie** | Opis funkcji i przykładowa ścieżka pracy |
| **Rynek** | Statyczny snapshot z 21.12.2026 oraz syntetyczne ceny demo |
| **Wykresy** | Świece OHLC i wskaźniki z cen symulowanych |
| **Hyperopt/AI** | Demonstracyjne wyszukiwanie parametrów i FreqAI |
| **Logi/Telegram** | Strumień przykładowych logów i chat komend demo |
| **Przewodnik** | Interaktywny spacer: para → rozmiar/SL → wirtualna pozycja → ryzyko → zamknięcie |
| **Scenariusze** | Wzrost, spadek, konsolidacja i szok; zatrzymanie oraz reset cen |
| **Grid/DCA** | Siatka zleceń, cykle/zysk, symulacja DCA i kalkulator ryzyka |
| **Biblioteka** | 6 presetów, import/eksport JSON, przykładowy kod i alokacja portfela |
| **Ustawienia** | Kapitał, prowizja, poślizg, mock config i zarządzanie lokalnymi danymi |
| **Pomoc** | Opisy funkcji Freqtrade, słownik i ścieżka demo → Dry-Run |

Wspólne: tryb jasny/ciemny, przełącznik PL/EN, stan lokalny w przeglądarce. Przełącznik języka obejmuje nawigację, większość etykiet i nowe moduły; część dłuższych opisów oraz niektóre dynamiczne komunikaty może pozostać po polsku.

## Co nowego w tym rozszerzeniu

- **Przewodnik:** pięć kroków, wskazuje elementy interfejsu i pozwala przechodzić dalej/cofać bez automatycznego otwierania transakcji.
- **Scenariusze syntetyczne:** cztery reżimy cenowe na ograniczony czas. „Nagły szok” zaczyna się jednorazowym ruchem w dół; reset cen ostrzega, gdy są otwarte pozycje.
- **Panel ryzyka:** nominalna ekspozycja, spadek equity od lokalnego szczytu, ryzyko wg SL, ostrzeżenie o pozycjach bez SL/wysokiej ekspozycji i konfigurowalny próg drawdown.
- **PL/EN:** przycisk w nagłówku; wybór języka działa lokalnie w przeglądarce.

## Ważne ograniczenia

- Wszystkie dane rynkowe, sygnały i wyniki są generowane lokalnie, a nie pobierane z giełdy.
- Grid, DCA, FreqAI, Hyperopt i backtest są uproszczonymi demonstracjami koncepcji, a nie implementacją silnika Freqtrade.
- Kody strategii w bibliotece są przykładami edukacyjnymi, nie gotowymi strategiami do wdrożenia.
- Nie przechowuj sekretów/API w tej stronie. Nie podłączaj jej bezpośrednio do konta giełdowego.

## Wdrożenie na GitHub Pages

### Opcja A — podfolder w repo
1. Skopiuj `freqtrade-ui-demo/index.html` do `docs/freqtrade-ui-demo/index.html` (utwórz katalogi, jeśli trzeba) i opublikuj zmiany.
2. **Settings → Pages → Deploy from a branch** → wybierz branch i folder `/docs`.
3. Adres będzie w formacie `https://<user>.github.io/<repo>/freqtrade-ui-demo/`.

### Opcja B — osobne repo
Skopiuj `index.html` do roota osobnego repo i włącz Pages dla `main / (root)`. README można skopiować obok pliku.

## Pliki

- `index.html` — cały panel HTML/CSS/JS, bez zewnętrznych zależności.
- `README.md` — opis funkcji i wdrożenia.
