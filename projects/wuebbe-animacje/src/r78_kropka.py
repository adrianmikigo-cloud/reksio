"""78 Halftone: siatka kropek (jak druk punktowy) narasta falą po skosie, układa się
w logo (kolor próbki z logo), na finale czysty znak. Parametry: konfig.py."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_deski_9x16.jpg') * .8
WIN = winieta(.5)
rg = np.random.default_rng(78)

_ys, _xs = np.where(KR > .03)
by0, by1, bx0, bx1 = _ys.min(), _ys.max(), _xs.min(), _xs.max()
STEP = 27
CELLS = []
for cy_ in range(by0 + STEP // 2, by1, STEP):
    for cx_ in range(bx0 + STEP // 2, bx1, STEP):
        a_ = float(KR[cy_, cx_])
        if a_ > .12:
            dly = ((cx_ - bx0) + (cy_ - by0)) / max((bx1 - bx0) + (by1 - by0), 1) * 2.0 + rg.uniform(0, .35)
            CELLS.append((cx_, cy_, a_, tuple(float(v) for v in kol[cy_, cx_] * 1.15), dly, float(rg.uniform(0, 6.28))))
print('kropka: komórek', len(CELLS))
RMAX = STEP * .58


def klatka(t, i):
    ob = BG.copy()
    for (cx_, cy_, a_, col, dly, ph) in CELLS:
        u = float(prog(.4 + dly, 1.15 + dly, t))
        if u <= .01:
            continue
        r_ = RMAX * (a_ ** .65) * u
        if u >= 1:
            r_ *= 1 + .05 * math.sin(t * 2 + ph)
        cv2.circle(ob, (cx_, cy_), max(1, int(round(r_))), col, -1, cv2.LINE_AA)
    p = float(prog(5.2, 6.3, t))
    if p > 0:
        ob = ob * (1 - KR[..., None] * p) + kol * 1.15 * KR[..., None] * p
        ob += kol * kr * (1.7 * gasnie(t, 5.3, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(5.2, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .04 * math.sin(2 * math.pi * t / 6), 12 * math.sin(2 * math.pi * t / 6 + 1), cy=850)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('78-kropka', klatka, SEK, 6.9, samo, 'kropka')
