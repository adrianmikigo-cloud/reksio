"""73 Strumień: smugi cząstek wirują po spirali pola przepływu i osiadają w logo
(każda smuga ląduje w swoim punkcie znaku). Grafika proceduralna, linie ruchu."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * 1.0
WIN = winieta(.5)
rg = np.random.default_rng(73)
CX, CY = 540., 855.

NP_ = 320
TGT = punkty_w(kr[..., 0], NP_, rg, kraw=6., kr=1.1)
A0 = rg.uniform(0, 2 * math.pi, NP_)
WD = rg.uniform(.55, 1.15, NP_) * rg.choice([-1, 1], NP_)
R0 = rg.uniform(430, 1010, NP_)
T0 = rg.uniform(0, .9, NP_)
TRW = rg.uniform(2.2, 3.6, NP_)
KOLP = np.where(rg.random((NP_, 1)) < .55, K.K_CZERWONY, K.K_BIALY * .8) * rg.uniform(.7, 1.5, (NP_, 1))
FAZA = rg.uniform(0, 6.28, NP_)


def poz(j, t, u):
    ang = A0[j] + WD[j] * t
    rad = R0[j] * (1 - u)
    return (TGT[j, 0] + rad * math.cos(ang), TGT[j, 1] + rad * math.sin(ang) * .8)


def smugi(ob, t, tryb='zbieg'):
    ov = np.zeros((H, W, 3), 'float32')
    for j in range(NP_):
        if tryb == 'zbieg':
            u = float(prog(T0[j], T0[j] + TRW[j], t))
            ain = min(1., max(0., (t - T0[j]) / .5))
        else:
            u = .5 + .48 * math.sin(2 * math.pi * t / SEK + FAZA[j])
            ain = 1.
        if u >= .995:
            continue
        p1 = poz(j, t, u)
        p0 = poz(j, t - .045, u)
        fade = ain * (1 - .55 * u)
        if fade <= .01:
            continue
        th = 3 if R0[j] * (1 - u) < 420 else 2
        col = tuple(float(v) for v in KOLP[j] * fade)
        cv2.line(ov, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), col, th, cv2.LINE_AA)
    ob += ov + rozmyj(ov, 2) * .35
    return ob


def klatka(t, i):
    ob = BG.copy()
    ob = smugi(ob, t)
    p = float(prog(3.2, 5.2, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        ob += kol * kr * (1.7 * gasnie(t, 5.0, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 - .02 * float(prog(3.2, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob = smugi(ob, t, tryb='wir')
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('73-strumien', klatka, SEK, 6.9, samo, 'strumien')
