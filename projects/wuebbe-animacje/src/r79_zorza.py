"""79 Zorza: falujące wstęgi zorzy polarnej (zieleń→fiolet) nad leśnym grzbietem,
migoczące gwiazdy, logo w prześwicie. Grafika proceduralna (pola sin)."""
from silnik import *

import math

import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_las-mgla_9x16.jpg') * .5
WIN = winieta(.45)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
rg = np.random.default_rng(79)
NS = 260
S_X = rg.uniform(0, W, NS)
S_Y = rg.uniform(0, H * .62, NS)
S_PH = rg.uniform(0, 6.28, NS)
S_SP = rg.uniform(.6, 1.8, NS)
KOL_Z1 = np.array([.085, .40, .15], 'float32')      # zieleń zorzy
KOL_Z2 = np.array([.17, .075, .30], 'float32')      # fiolet



def zorza(t):
    fal = 1.3 * math.sin(2 * math.pi * t / SEK)
    gora = (250 + 120 * np.sin(_xx[0] * .004 + fal) +
            65 * np.sin(_xx[0] * .011 - 2 * math.pi * t / 3.75))[None, :]
    v = np.clip((_yy - gora) / 540., 0, 1)
    prof = (1 - v) ** 1.6
    streak = .72 + .28 * np.sin(_xx * .045 + 3.0 * v + 1.7 * math.sin(2 * math.pi * t / SEK))
    inten = prof * streak * (.55 + .18 * math.sin(2 * math.pi * t / SEK))
    col = KOL_Z1[None, None, :] * (1 - v[..., None]) + KOL_Z2[None, None, :] * v[..., None]
    return inten[..., None] * col, inten


def klatka(t, i):
    ob = BG.copy()
    p = float(prog(2.8, 4.8, t))
    aur, _ai = zorza(t)
    ob += aur * (1 - .35 * p)
    tw = (.25 + .75 * np.abs(np.sin(t * S_SP + S_PH))) * (1 - .5 * p)
    buf = np.zeros((H, W, 3), 'float32')
    pyl_gw(buf, S_X.astype('float64'), S_Y.astype('float64'),
           (np.array([.85, .92, .85]) * tw[:, None]).astype('float64'))
    ob += buf
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        ob += kol * kr * (1.8 * gasnie(t, 4.6, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 - .02 * float(prog(2.8, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    aur, _ai = zorza(t)
    ob += aur
    tw = .25 + .75 * np.abs(np.sin(t * S_SP + S_PH))
    buf = np.zeros((H, W, 3), 'float32')
    pyl_gw(buf, S_X.astype('float64'), S_Y.astype('float64'),
           (np.array([.85, .92, .85]) * tw[:, None]).astype('float64'))
    ob += buf
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('79-zorza', klatka, SEK, 6.9, samo, 'zorza')
