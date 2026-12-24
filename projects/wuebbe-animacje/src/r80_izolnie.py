"""80 Izolinie: mapa warstwicowa — linie_svg z wygładzonego pola znaku rysują się
jak fale topograficzne od zewnątrz do środka, logo wyłania się z mapy. Finale: czysty znak."""
from silnik import *

import math

import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_korona_9x16.jpg') * .65
WIN = winieta(.5)
HF = rozmyj(KR, 14).astype('float32')              # wygładzone „wzniesienie" znaku
KOL_L = K.K_BIALY * .8 + K.K_CZERWONY * .4
KOL_W = np.array([.016, .024, .016], 'float32')    # wypełnienie wnętrza izolinij


def kompozyt(ob, t, thr, fade=1.):
    inside = np.clip((HF - thr) / .04, 0, 1)
    ob = ob * (1 - inside[..., None] * .5 * fade) + KOL_W * inside[..., None] * .5 * fade
    ph = HF * 16 + .3 * math.sin(2 * math.pi * t / SEK)
    g = np.abs(np.sin(math.pi * ph))
    line = np.clip(1 - g * 5., 0, 1) * inside
    ob += line[..., None] * KOL_L * .55 * fade
    front = np.clip(1 - np.abs(HF - thr) / .03, 0, 1)
    ob += front[..., None] * KOL_L * .5 * fade
    return ob


def klatka(t, i):
    ob = BG.copy()
    thr = -.06 + .98 * float(prog(.4, 4.6, t))
    pf = float(prog(4.6, 5.8, t))
    ob = kompozyt(ob, t, thr, 1 - .7 * pf)
    if pf > 0:
        ob = ob * (1 - KR[..., None] * pf) + kol * 1.15 * KR[..., None] * pf
        ob += kol * kr * (1.8 * gasnie(t, 5.1, .5, .06) * pf)
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(5.0, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    thr = .5 + .45 * math.sin(2 * math.pi * t / SEK)
    ob = kompozyt(ob, t, thr, .8)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('80-izolnie', klatka, SEK, 6.9, samo, 'izolnie')
