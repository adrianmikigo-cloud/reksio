"""70 Promienie leśne: wolumetryczne smugi światła przez korony, pył/zarody w trzech
głębiach, logo zapala się smugą światła przecinającą kadr. Parametry: konfig.py."""
from silnik import *

import math

import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_las-mgla_9x16.jpg') * .62
WIN = winieta(.5)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
KOL_S = K.K_BIALY * .75 + K.K_CZERWONY * .30


def smuga(x0, kat_deg, szer):
    a = math.radians(kat_deg)
    dist = np.abs((_xx - x0) * math.cos(a) - _yy * math.sin(a))
    m = np.exp(-((dist / szer) ** 2))
    m *= np.clip(1 - _yy / 2150., 0, 1) ** 1.2
    m *= np.clip(_yy / 260., 0, 1)
    return m.astype('float32')


SMUGI = [smuga(150, -14, 95), smuga(380, -6, 140), smuga(620, 3, 110),            # (x u góry, nachylenie, szerokość)
         smuga(840, 10, 150), smuga(1020, 17, 90)]
FAZY = [0., 1.7, 3.4, 5.1, 2.5]

# pył w trzech głębiach: (liczba, prędkość x, prędkość y, jasność)
rg = np.random.default_rng(70)
PYL = []
for (n_, vx, vy, jas) in ((130, 16, 9, .35), (85, 32, 18, .6), (45, 52, 30, 1.0)):
    PYL.append((rg.uniform(-40, W + 40, n_), rg.uniform(-40, H + 40, n_),
                np.full(n_, float(vx)), np.full(n_, float(vy)),
                rg.uniform(0, 6.28, n_), jas))


def pyl(ob, t):
    buf = np.zeros((H, W, 3), 'float32')
    for (px, py, vx, vy, ph, jas) in PYL:
        X = (px + vx * t) % (W + 80) - 40 + 16 * np.sin(t * .7 + ph)
        Y = (py + vy * t) % (H + 80) - 40 + 10 * np.cos(t * .55 + ph)
        tw = jas * (.45 + .55 * (.5 + .5 * np.sin(t * 1.4 + ph * 2)))
        C = ((K.K_BIALY * .8 + K.K_CZERWONY * .35) * (tw * 1.6)[:, None]).astype('float64')
        pyl_gw(buf, X.astype('float64'), Y.astype('float64'), C)
    ob += buf + rozmyj(buf, 2) * .45
    return ob


def klatka(t, i):
    ob = BG.copy()
    for m_, ph in zip(SMUGI, FAZY):
        inten = .17 + .09 * math.sin(2 * math.pi * t / 3.75 + ph)
        ob += m_[..., None] * KOL_S * inten
    # główna smuga przecinająca środek (zapala logo)
    xs = -280 + 1640 * float(prog(2.6, 4.9, t))
    a = math.radians(15)
    dist = np.abs((_xx - xs) * math.cos(a) - _yy * math.sin(a))
    pas = np.exp(-((dist / 130.) ** 2)) * float(prog(2.6, 3.2, t)) * (1 - .55 * float(prog(5.0, 6.2, t)))
    ob += pas[..., None] * KOL_S * .60
    ob = pyl(ob, t)
    p = float(prog(3.0, 5.0, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.18 * kr * p
        ob += kol * kr * (1.9 * gasnie(t, 4.1, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.045 - .02 * float(prog(3.0, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    for m_, ph in zip(SMUGI, FAZY):
        inten = .17 + .09 * math.sin(2 * math.pi * t / 3.75 + ph)
        ob += m_[..., None] * KOL_S * inten
    ob = pyl(ob, t)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('70-promienie', klatka, SEK, 6.9, samo, 'promienie')
