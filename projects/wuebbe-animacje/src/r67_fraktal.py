"""67 Fraktal: rekurencyjne drzewo rośnie gałąź po gałęzi od dołu kadru, na końcach
gałęzi wyrastają liście, logo pojawia się w środku korony. Grafika proceduralna."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * .9
WIN = winieta(.5)
rg = np.random.default_rng(67)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
GLOW = np.exp(-((( _xx - 540) ** 2 + (_yy - 820) ** 2) / (500. ** 2)) * 2.0)
KOL_GLOW = K.K_BIALY * .5 + K.K_CZERWONY * .35

SEG, LIS = [], []


def rosnie(x0, y0, kat, dl, gleb, grub, t0):
    x1 = x0 + dl * math.cos(kat)
    y1 = y0 + dl * math.sin(kat)
    SEG.append((x0, y0, x1, y1, grub, t0))
    if dl < 15 or gleb >= 9:
        LIS.append((x1, y1, t0 + .45, rg.uniform(7, 14), float(rg.random())))
        return
    for sgn in (-1, 1):
        if rg.random() < .06:
            continue
        rosnie(x1, y1, kat + sgn * rg.uniform(.34, .62), dl * rg.uniform(.72, .82),
               gleb + 1, max(1, grub - 1), t0 + .30)


rosnie(540., 1700., -math.pi / 2, 255., 0, 16, .3)
print('fraktal: segmentów', len(SEG), 'liści', len(LIS))
BARK = (0.075, 0.064, 0.050)


def drzewo(t, ciem=1.):
    ov = np.zeros((H, W, 3), 'float32')
    am = np.zeros((H, W), 'float32')
    bc = tuple(v * ciem for v in BARK)
    for (x0, y0, x1, y1, grub, t0) in SEG:
        if t < t0:
            continue
        u = min(1., (t - t0) / .30)
        ex, ey = int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)
        cv2.line(ov, (int(x0), int(y0)), (ex, ey), bc, grub, cv2.LINE_AA)
        cv2.line(am, (int(x0), int(y0)), (ex, ey), (float(u),), grub, cv2.LINE_AA)
    for (lx, ly, lt0, lr, lk) in LIS:
        if t < lt0:
            continue
        u = min(1., (t - lt0) / .5)
        rr = max(1, int(lr * u))
        col = tuple(float(v) for v in (K.K_CZERWONY * (.65 + .6 * lk) + np.array([.015, .025, .015])) * ciem)
        cv2.circle(ov, (int(lx), int(ly)), rr, col, -1, cv2.LINE_AA)
        cv2.circle(am, (int(lx), int(ly)), rr, (float(u) * ciem,), -1, cv2.LINE_AA)
    return ov, am


def klatka(t, i):
    ob = BG.copy()
    p = float(prog(3.6, 5.6, t))
    ob += GLOW[..., None] * KOL_GLOW * (.05 + .20 * p + .06 * float(prog(.4, 3.0, t)))
    ov, am = drzewo(t, 1 - .45 * p)
    ob = ob * (1 - am[..., None]) + ov * am[..., None]
    ob += rozmyj(ov, 2) * .25 * (am[..., None] > 0)
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.12 * kr * p
        ob += kol * kr * (1.7 * gasnie(t, 5.2, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.045 - .02 * float(prog(3.4, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob += GLOW[..., None] * KOL_GLOW * .12
    ov, am = drzewo(t, 1.)
    ob = ob * (1 - am[..., None]) + ov * am[..., None]
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('67-fraktal', klatka, SEK, 6.9, samo, 'fraktal')
