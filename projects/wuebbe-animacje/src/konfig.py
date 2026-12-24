"""Konfiguracja projektu WUEBBE dla szablonów 51-60 (analogicznie do konfig.py REKSIO — tamten bez zmian).

Źródło logo: ../logo/Logo_Wuebbe.svg (repo adrianmikigo-cloud/LL, wuebbe/img/),
znormalizowane do płótna 1180x1046 przez normalizuj_logo.py -> logo_wuebbe_1180x1046.svg.
Kolory marki ze SVG: zieleń #94C11F, ciemna szarość #575656, jasna szarość #9D9D9C
(wartości poniżej to linearyzacja (sRGB/255)^2.2). Teksty demo biorą słowa z samego
logo („FORST UND LANDSCHAFTSPFLEGE”) — bez wymyślonych danych firmy; etykiety map
puste do czasu podania siedziby przez właściciela.
"""
from pathlib import Path

import numpy as np

LOGO_PELNE = 'logo_wuebbe_1180x1046'

K_BIALY = np.array([.50, .53, .50], 'float32')        # jasna szarość marki (teksty/akcenty świetlne)
K_CZERWONY = np.array([.302, .542, .010], 'float32')  # akcent marki: zieleń #94C11F (nazwa pola jak w silniku REKSIO)
K_CZARNY = np.array([.094, .094, .093], 'float32')    # ciemna szarość #575656
KOLORY_WIDMA = [
    np.array([.020, .024, .020], 'float32'),
    K_CZERWONY * .55,
    K_BIALY * .8,
    K_CZERWONY * .55,
    np.array([.020, .024, .020], 'float32'),
]

# parents: [0]=src, [1]=wuebbe-animacje, [2]=projects, [3]=root repo
FONT_BOLD = str(Path(__file__).resolve().parents[3] / 'site/assets/fonts/Oswald-Bold.ttf')

TEKST_HASLO = ['FORST', 'UND', 'LANDSCHAFTSPFLEGE']  # 54: słowa z logo (tagline)
TEKST_STAMP = 'WÜBBE'                                # 53: placeholder pola pieczęci (np. wynik/wydarzenie)
TEKST_VS = 'VS'                                      # 52
ETYKIETA_MAPA = 'WINSEN (LUHE)'                      # 59: siedziba — wuebbe-forst.de/kontakt (Standort: 21423 Winsen (Luhe))
ETYKIETA_MAPA2 = ''                                  # 59: druga lokalizacja / wyłączone (brak danych o kolejnych)
