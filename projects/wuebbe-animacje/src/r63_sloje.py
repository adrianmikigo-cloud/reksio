"""63 Słoje: pierścienie przyrostu drewna rosną spod środka kadru, logo najpierw
„wypalone/wycięte" w drewnie, potem wypełnia się kolorem marki. Parametry: konfig.py."""
from silnik import *

import math

import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_sloje_9x16.jpg') * .5
WIN = winieta(.5)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.sqrt((_xx - 540) ** 2 + (_yy - 830) ** 2).astype('float32')
_ang = np.arctan2(_yy - 830, _xx - 540)
WOB = (13 * np.sin(3 * _ang + 1.3) + 8 * np.sin(7 * _ang + .5) + 5 * np.sin(13 * _ang + 2.1)).astype('float32')
F = RAD + WOB
ODLEG = (1 - .5 * np.clip(RAD / 1200., 0, 1)).astype('float32')
SRODEK = (.22 + .78 * np.clip((RAD - 120) / 320., 0, 1)).astype('float32')
KOL_C = np.array([.045, .052, .042], 'float32')
KOL_J = np.array([.19, .205, .165], 'float32')


def pierscienie(t):
    faza = F / 56. - t * .5
    b = (.5 + .5 * np.sin(faza * 2 * np.pi)) ** 2.2
    ob = KOL_C[None, None, :] * (1 - b[..., None]) + KOL_J[None, None, :] * b[..., None]
    ob = ob * (ODLEG * SRODEK)[..., None]
    for tk in (1.2, 3.4):                        # jasne impulsy pierścienia
        dt = t - tk
        if 0 < dt < 2.4:
            pas = np.exp(-((RAD - 340 * dt) / 24.) ** 2) * (1 - dt / 2.4)
            ob += pas[..., None] * (K.K_CZERWONY * .32 + K.K_BIALY * .20)
    return ob


def klatka(t, i):
    ob = pierscienie(t) + BG * .3
    ob *= 1 - .62 * float(prog(5.0, 6.6, t))     # przygaszenie pod finałem
    p1 = float(prog(2.0, 4.2, t))                # faza: wycięte/wypalone logo
    if p1 > 0:
        ob = ob * (1 - kr * p1) + (kol * .30) * kr * p1
    pf = float(prog(4.2, 5.9, t))                # faza: wypełnienie kolorem od środka
    if pf > 0:
        granica = -120 + 1750 * pf
        vis = np.clip((granica - RAD) / 90. + .5, 0, 1)
        vis = vis * vis * (3 - 2 * vis)
        film = KR * vis * pf
        ob = ob * (1 - film[..., None]) + kol * film[..., None] * 1.18
    ob += kol * kr * (1.8 * gasnie(t, 5.3, .45, .06) * pf)
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .015 * float(prog(5.0, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = pierscienie(t) + BG * .3
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('63-sloje', klatka, SEK, 6.9, samo, 'sloje')
