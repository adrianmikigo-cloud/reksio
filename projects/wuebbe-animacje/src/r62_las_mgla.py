"""62 Las o świcie: mgła dryfuje między sosnami, słońce wschodzi za koronami,
promienie przebijają się przez las, logo wyłania się z mgły. Parametry: konfig.py."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_las-mgla_9x16.jpg') * .88
WIN = winieta(.5)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
GLOW = np.exp(-((( _xx - 540) ** 2 + (_yy - 800) ** 2) / (430. ** 2)) * 2.4)
KOL_GLOW = K.K_BIALY * .95 + K.K_CZERWONY * .4
kol_blur = rozmyj(kol, 7)


def mgla_tex(seed, skala_r, n_ell, alpha):
    r = np.random.default_rng(seed)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n_ell):
        cx, cy = r.uniform(-250, W + 250), r.uniform(0, H)
        rw, rh = r.uniform(*skala_r) * 2, r.uniform(46, 130)
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=int(r.uniform(alpha * .5, alpha)))
    im = im.filter(ImageFilter.GaussianBlur(42))
    a = np.asarray(im).astype('float32') / 255.
    a = a / (a.max() + 1e-6)
    return a


FOG1 = mgla_tex(62, (320, 560), 10, 200)         # daleka mgła (tylna)
FOG2 = mgla_tex(63, (200, 380), 8, 220)          # bliska mgła (przed logo)
KOL_FOG = np.array([.50, .58, .42], 'float32')


def promienie():
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    cx, cy = 520, 240
    for a_deg, szer_, dl in ((-38, 60, 1700), (-16, 90, 1800), (4, 55, 1650), (24, 80, 1750), (44, 55, 1600)):
        a = math.radians(a_deg)
        x2, y2 = cx + dl * math.sin(a), cy + dl * math.cos(a)
        d.polygon([(cx - szer_ / 2, cy), (cx + szer_ / 2, cy),
                   (x2 + szer_ * 1.6, y2), (x2 - szer_ * 1.6, y2)], fill=90)
    im = im.filter(ImageFilter.GaussianBlur(26))
    return np.asarray(im).astype('float32') / 255.
RAY = promienie()
KOL_RAY = K.K_BIALY * .8 + K.K_CZERWONY * .25


def zloz_mgle(ob, t, cienkie=1.):
    f1 = np.roll(FOG1, int(34 * math.sin(2 * math.pi * t / SEK)), axis=1) * .07
    f2 = np.roll(FOG2, int(-26 * math.sin(2 * math.pi * t / SEK + 1.3)), axis=1) * .11
    ob = ob * (1 - f1[..., None]) + KOL_FOG * f1[..., None]
    return ob, f2 * cienkie


def klatka(t, i):
    ob = BG.copy()
    wzn = float(prog(.2, 3.8, t))
    ob += GLOW[..., None] * KOL_GLOW * (wzn * (.30 + .05 * math.sin(2 * math.pi * t / SEK)))
    ob, f2 = zloz_mgle(ob, t)
    ob += (RAY * (.09 + .03 * math.sin(2 * math.pi * t / 3.75)) * float(prog(1.0, 4.2, t)))[..., None] * KOL_RAY
    p = float(prog(1.5, 5.0, t))
    if p > 0:
        rozmy = kol_blur * (1 - p) + kol * 1.3 * p
        ob = ob * (1 - kr * p) + rozmy * kr * p
        ob += kol * kr * (1.6 * gasnie(t, 5.0, .5, .06) * p)
    # bliska mgła przed logo — przerzedza się na finale
    ob = ob * (1 - f2[..., None]) + KOL_FOG * f2[..., None] * (1 - .9 * float(prog(3.0, 5.8, t)))
    zoom = 1.055 - .035 * float(prog(1.5, 5.4, t))
    ob = ob * WIN
    return ton(kamera(ob, zoom, cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob += GLOW[..., None] * KOL_GLOW * .3
    ob, f2 = zloz_mgle(ob, t)
    ob += (RAY * (.09 + .03 * math.sin(2 * math.pi * t / 3.75)))[..., None] * KOL_RAY
    ob = ob * (1 - f2[..., None]) + KOL_FOG * f2[..., None]
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('62-las-mgla', klatka, SEK, 6.9, samo, 'las-mgla')
