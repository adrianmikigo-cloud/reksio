"""Konfiguracja projektu dla szablonów 51-60 (parametryzacja pod inne projekty).

Szablony 51-60 NIE używają części maski logo (maski() z nazwami ścieżek Reksia) —
korzystają tylko z logo(plik) + alfa, kolorów i tekstów stąd. Nowy projekt =
zmiana wartości poniżej + podmienienie plików SVG logo w
media/grafika/logo/eksporty/wektor/svg/ (nazwa w LOGO_PELNE) — bez ruszania
szablonów. Domyślne wartości = demo REKSIO (naoliwione danymi z FAKTY.md).
"""
from pathlib import Path

import numpy as np

# plik SVG pełnego logo (bez rozszerzenia), format jak reksio_logo_primary_*
LOGO_PELNE = 'reksio_logo_primary_ciemne-tlo'

# kolory światła liniowego (przybliżenie sRGB po linearyzacji silnika)
K_BIALY = np.array([.80, .82, .85], 'float32')
K_CZERWONY = np.array([.85, .012, .012], 'float32')
K_CZARNY = np.array([.012, .012, .014], 'float32')
KOLORY_WIDMA = [  # ścieżka gradientu dla fali pryzmatu (57): ciemny -> marka -> jasny
    np.array([.010, .010, .014], 'float32'),
    K_CZERWONY * .65,
    K_BIALY * .45,
    K_CZERWONY * .65,
    np.array([.010, .010, .014], 'float32'),
]

FONT_BOLD = str(Path(__file__).resolve().parents[5] / 'site/assets/fonts/Oswald-Bold.ttf')

# teksty szablonów (puste/None = element pomijany; brak danych klubowych = nie wymyślać)
TEKST_HASLO = ['SIŁA', 'SZYBKOŚĆ', 'CHARAKTER']   # 54 kinetic: trzy uderzenia słów
TEKST_STAMP = 'WYNIK'                              # 53 stamp (konkretny wynik wpisuje projekt)
TEKST_VS = 'VS'                                    # 52
ETYKIETA_MAPA = 'SKARSZEWY'                        # 59 pin główny (FAKTY.md)
ETYKIETA_MAPA2 = 'STAROGARD GDAŃSKI'               # 59 pin drugi (FAKTY.md), '' wyłącza
