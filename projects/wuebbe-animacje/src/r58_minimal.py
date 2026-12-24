"""58 Minimal reveal (szablon uniwersalny): powolny fade i zoom znaku na niemal czarnej scenie, jeden ciepły sweep na końcu."""
from silnik import *

import konfig as K

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
WIN = winieta(.35)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
BGB = ((.0028 + .004 * (1 - yy / H))[..., None] * np.array([.9, .95, 1.1], 'float32'))
GLOW = rozmyj(kr[..., 0], 60)
ZLOTO = np.array([1.05, .82, .55], 'float32')


def klatka(t, i):
    p = float(prog(1.0, 4.6, t))
    ob = BGB + (GLOW * p * .05)[..., None] * ZLOTO
    if p > 0:
        ob = ob * (1 - kr * p) + kol * p
    if 3.1 < t < 4.9:
        swx = -150 + 1400 * float(prog(3.1, 4.9, t))
        sm = np.exp(-((xx - swx) / 75) ** 2) * kr[..., 0]
        ob += (sm * (1 - float(prog(4.4, 4.9, t)) * .6) * .8)[..., None] * ZLOTO
    ob = ob * WIN
    zoom = 1.12 - .12 * float(wyjscie(t, 1.0, 4.6))
    return ton(kamera(ob, zoom, cy=850), 1.35, i)


def samo(t, i):
    pos = -200 + 2500 * ((t / 6) % 1)
    sm = np.exp(-(((xx + .4 * yy) - pos) / 320) ** 2) * .018
    return ton((BGB + sm[..., None] * ZLOTO) * WIN, 1.35, i)


if __name__ == '__main__':
    start('58-minimal', klatka, SEK, 6.4, samo, 'minimal')
