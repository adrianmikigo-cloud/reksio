"""71 Atrament: zielony tusz rozkwita promieniście (pole szumu kątowego z mackami),
logo wyłania się z plamy, na finale plama przygasa pod czystym znakiem."""
from silnik import *

import math

import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * .55
WIN = winieta(.5)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.sqrt((_xx - 540) ** 2 + (_yy - 860) ** 2).astype('float32')
ANG = np.arctan2(_yy - 860, _xx - 540).astype('float32')
KOL_INK = K.K_CZERWONY * .055 + np.array([.002, .004, .001], 'float32')
KOL_RIM = K.K_BIALY * .6 + K.K_CZERWONY * .5


def pole(t):
    ph1 = 1.3 + .35 * math.sin(2 * math.pi * t / SEK)
    ph2 = .5 + .5 * math.sin(2 * math.pi * t / SEK + 1.1)
    ph3 = 2.1 - .4 * math.sin(2 * math.pi * t / SEK + 2.2)
    return RAD + 105 * np.sin(3 * ANG + ph1) + 64 * np.sin(7 * ANG + ph2) + 32 * np.sin(13 * ANG + ph3)


def klatka(t, i):
    ob = BG.copy()
    F = pole(t)
    Rink = 905 * float(prog(.4, 3.4, t))
    ink = np.clip((Rink - F) / 110., 0, 1)
    ink = ink * ink * (3 - 2 * ink)
    inkf = ink * (1 - .55 * float(prog(5.0, 6.6, t)))
    ob = ob * (1 - inkf[..., None] * .85) + KOL_INK * inkf[..., None] * .85
    rim = np.exp(-(((F - Rink) / 55.) ** 2)) * (.5 * (1 - float(prog(3.4, 4.6, t))) + .16)
    ob += rim[..., None] * KOL_RIM * (1 - .4 * float(prog(5.0, 6.6, t)))
    p = float(prog(2.6, 4.6, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.18 * kr * p
        ob += kol * kr * (1.8 * gasnie(t, 4.6, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.045 - .025 * float(prog(2.6, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    F = pole(t)
    Rink = 560 + 140 * math.sin(2 * math.pi * t / SEK)
    ink = np.clip((Rink - F) / 110., 0, 1)
    ink = ink * ink * (3 - 2 * ink)
    ob = ob * (1 - ink[..., None] * .85) + KOL_INK * ink[..., None] * .85
    rim = np.exp(-(((F - Rink) / 55.) ** 2)) * .14
    ob += rim[..., None] * KOL_RIM
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('71-atrament', klatka, SEK, 6.9, samo, 'atrament')
