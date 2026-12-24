"""81 Odbicie: logo nad taflą wody o zmierzchu; jego odbicie faluje od fal po kroplach
deszczu (przesunięcie remap), na finale tafla się uspokaja. Parametry: konfig.py."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
WIN = winieta(.5)
HY = 1330.                                        # linia horyzontu/wody
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
GRAD = np.zeros((H, W, 3), 'float32')
_t = (np.arange(H, dtype='float32') / H)[:, None, None]
GRAD[:] = (np.array([.035, .045, .035], 'float32')[None, None, :] * (1 - _t) +
           np.array([.006, .010, .008], 'float32')[None, None, :] * _t)
SKY = tlo('tlo_korona_9x16.jpg') * .5
MIX = np.clip((_yy - (HY - 50)) / 100., 0, 1)
MIX = MIX * MIX * (3 - 2 * MIX)
OBRAZ = SKY * (1 - MIX[..., None]) + GRAD * MIX[..., None]

# przycięte logo do odbicia
_ys, _xs = np.where(kr[..., 0] > .02)
by0, by1, bx0, bx1 = _ys.min(), _ys.max(), _xs.min(), _xs.max()
KOLC = kol[by0:by1 + 1, bx0:bx1 + 1].copy()
KRC = kr[by0:by1 + 1, bx0:bx1 + 1, 0].copy()
BH, BW = KRC.shape
REFL_RGB = np.flipud(KOLC)
REFL_A = np.flipud(KRC)
RY0 = int(HY + 16)                                # góra odbicia w kadrze
RXV = np.tile(np.arange(BW, dtype='float32')[None, :], (BH, 1))
RYV = np.tile(np.arange(BH, dtype='float32')[:, None], (1, BW))
ROWFADE = (1 - .55 * np.linspace(0, 1, BH, dtype='float32'))[:, None]

rg = np.random.default_rng(81)
ND = 7
D_X = rg.uniform(120, W - 120, ND)
D_Y = rg.uniform(HY + 60, H - 160, ND)
D_T0 = rg.uniform(.5, 4.3, ND)


def odbicie(t):
    DX = np.zeros((BH, BW), 'float32')
    DY = np.zeros((BH, BW), 'float32')
    FX = RXV + bx0
    FY = RYV + RY0
    for j in range(ND):
        age = t - D_T0[j]
        if age < 0 or age > 2.8:
            continue
        rr = 250 * age
        d = np.sqrt((FX - D_X[j]) ** 2 + (FY - D_Y[j]) ** 2)
        wv = np.sin(d * .13 - age * 11) * np.exp(-(((d - rr) / 85.) ** 2)) * math.exp(-age * .9) * 10.
        DY += wv * .8
        DX += wv * .45
    mx = (RXV + DX).astype('float32')
    my = (RYV + DY).astype('float32')
    rgb = cv2.remap(REFL_RGB, mx, my, cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    a = cv2.remap(REFL_A, mx, my, cv2.INTER_LINEAR, borderValue=0)
    return rgb, a * .5 * ROWFADE


def klatka(t, i):
    ob = OBRAZ.copy()
    p = float(prog(.7, 2.1, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.12 * kr * p
    rgb, ra = odbicie(t)
    fa = float(prog(.7, 2.1, t)) * (1 - .25 * float(prog(5.0, 6.6, t)))
    ah = ra * fa
    yb = min(RY0 + BH, H)
    hh = yb - RY0
    if hh > 0:
        a3 = ah[:hh][..., None]
        ob[RY0:yb, bx0:bx1 + 1] = ob[RY0:yb, bx0:bx1 + 1] * (1 - a3) + rgb[:hh] * a3
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .015 * float(prog(2.1, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = OBRAZ.copy()
    for j in range(ND):
        age = (t - D_T0[j]) % SEK
        if age < 2.6:
            cv2.circle(ob, (int(D_X[j]), int(D_Y[j])), max(2, int(120 * age)),
                       tuple(float(v) for v in (K.K_BIALY * .5 + .05) * (1 - age / 2.6) * .5), 2, cv2.LINE_AA)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('81-odbicie', klatka, SEK, 6.9, samo, 'odbicie')
