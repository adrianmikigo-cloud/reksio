"""77 Kalejdoskop: tekstura korony zwija się w 6-klinową mandalę (remap polarny),
środek przygaszony dla czystego logo. Powolny kołyszący obrót (pętla bezszwowa)."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
SRC = tlo('tlo_korona_9x16.jpg') * 1.18
WIN = winieta(.5)
CX, CY = 540., 880.
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.sqrt((_xx - CX) ** 2 + (_yy - CY) ** 2).astype('float32')
ANG = np.arctan2(_yy - CY, _xx - CX).astype('float32')
WED = math.pi / 3
CENT = np.exp(-((( _xx - 540) ** 2 + (_yy - 855) ** 2) / (470. ** 2)) * 2.0).astype('float32')


def kaleido(t):
    rot = .55 * math.sin(2 * math.pi * t / SEK)
    z = 1 + .05 * math.sin(2 * math.pi * t / SEK + 1.)
    a = np.mod(ANG - rot, 2 * WED)
    a = np.where(a > WED, 2 * WED - a, a) + rot * .25
    sr = RAD * z
    mx = (CX + sr * np.cos(a)).astype('float32')
    my = (CY + sr * np.sin(a)).astype('float32')
    return cv2.remap(SRC, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def klatka(t, i):
    ob = kaleido(t)
    ob *= (1 - .42 * CENT[..., None])          # spokojne okno dla znaku
    p = float(prog(1.4, 3.2, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        ob += kol * kr * (1.7 * gasnie(t, 3.1, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(3.2, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = kaleido(t)
    ob = ob * WIN
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    start('77-kalejdoskop', klatka, SEK, 6.9, samo, 'kalejdoskop')
