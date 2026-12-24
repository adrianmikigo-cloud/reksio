"""68 Dym biomasy: spirale dymu i zarzewia zbiegają się ku środkowi kadru
i kondensują w logo na rozgrzanym jądrze. Parametry: konfig.py."""
from silnik import *

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_sloje_9x16.jpg') * .4
WIN = winieta(.5)
rg = np.random.default_rng(68)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
GLOW = np.exp(-((( _xx - 540) ** 2 + (_yy - 870) ** 2) / (330. ** 2)) * 2.0)


def sprite_dymu(seed):
    r = np.random.default_rng(seed)
    im = Image.new('L', (300, 300), 0)
    d = ImageDraw.Draw(im)
    for _ in range(26):
        cx, cy = r.uniform(70, 230, 2)
        rad = r.uniform(18, 64)
        d.ellipse([cx - rad, cy - rad * .75, cx + rad, cy + rad * .75], fill=int(r.uniform(25, 72)))
    im = im.filter(ImageFilter.GaussianBlur(22))
    yy, xx = np.mgrid[0:300, 0:300].astype('float32')
    m = np.exp(-(((xx - 150) ** 2 + (yy - 150) ** 2) / (2 * 62. ** 2)))
    a = np.asarray(im).astype('float32') / 255. * m
    return a / (a.max() + 1e-6)


BANKD = []
for _s in (681, 682, 683):
    _b = sprite_dymu(_s)
    for _sz in (90, 150, 220, 300):
        BANKD.append(cv2.resize(_b, (_sz, _sz), interpolation=cv2.INTER_LINEAR))


def wklej(ob, spr, cx, cy, kolor, moc):
    hs, ws = spr.shape
    x0, y0 = int(round(cx - ws / 2)), int(round(cy - hs / 2))
    xa, xb = max(x0, 0), min(x0 + ws, W)
    ya, yb = max(y0, 0), min(y0 + hs, H)
    if xb <= xa or yb <= ya:
        return
    a = (spr[ya - y0:yb - y0, xa - x0:xb - x0] * moc)[..., None]
    ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - a) + kolor * a


NP_ = 85
P_A0 = rg.uniform(0, 2 * math.pi, NP_)
P_W = rg.uniform(.5, 1.3, NP_) * rg.choice([-1, 1], NP_)
P_R0 = rg.uniform(380, 720, NP_)
P_R1 = rg.uniform(90, 250, NP_)
P_T0 = rg.uniform(0, 1.2, NP_)
P_TR = rg.uniform(3.2, 4.6, NP_)
P_BANK = rg.integers(0, 3, NP_) * 4
P_PK = rg.uniform(.12, .30, NP_)
P_KOL = (np.array([.14, .155, .135], 'float32')[None, :] * (1 - rg.random((NP_, 1))) +
         (K.K_CZERWONY * .9 + .03)[None, :] * rg.random((NP_, 1)) * .55) * rg.uniform(.7, 1.3, (NP_, 1))


def dym(ob, t, zanik=1., tryb='zbieg'):
    for j in range(NP_):
        if tryb == 'zbieg':
            u = float(prog(P_T0[j], P_T0[j] + P_TR[j], t))
            ain = min(1., max(0., (t - P_T0[j]) / .9))
        else:
            u = .55 + .3 * math.sin(2 * math.pi * t / SEK + P_A0[j])
            ain = 1.
        ang = P_A0[j] + P_W[j] * t
        rad = P_R0[j] + (P_R1[j] - P_R0[j]) * u
        cx = 540 + rad * math.cos(ang)
        cy = 870 + rad * math.sin(ang) * .74
        si = min(3, int(u * 3.99)) if tryb == 'zbieg' else 2
        wklej(ob, BANKD[P_BANK[j] + si], cx, cy, P_KOL[j], P_PK[j] * ain * zanik)
    return ob


NE = 130
E_A0 = rg.uniform(0, 2 * math.pi, NE)
E_W = rg.uniform(1.1, 2.4, NE) * rg.choice([-1, 1], NE)
E_R0 = rg.uniform(300, 650, NE)
E_R1 = rg.uniform(80, 260, NE)
E_T0 = rg.uniform(0, 1.5, NE)
E_TR = rg.uniform(2.6, 4.2, NE)


def zarzewie(ob, t, zanik=1.):
    u = np.clip((t - E_T0) / E_TR, 0, 1)
    ue = u * u * (3 - 2 * u)
    act = (t > E_T0) & (t < E_T0 + E_TR + .001)
    if act.any():
        ang = E_A0[act] + E_W[act] * t
        rad = E_R0[act] + (E_R1[act] - E_R0[act]) * ue[act]
        X = 540 + rad * np.cos(ang)
        Y = 870 + rad * np.sin(ang) * .74
        tw = (.4 + .6 * (.5 + .5 * np.sin(t * 3.1 + E_A0[act] * 3))) * zanik
        C = ((K.K_CZERWONY * 1.1 + K.K_BIALY * .45) * tw[:, None]).astype('float64')
        buf = np.zeros((H, W, 3), 'float32')
        pyl_gw(buf, X.astype('float64'), Y.astype('float64'), C)
        ob += buf + rozmyj(buf, 2) * .4
    return ob


def klatka(t, i):
    ob = BG.copy()
    ob += GLOW[..., None] * (K.K_CZERWONY * .8 + K.K_BIALY * .35) * (.08 + .26 * float(prog(2.4, 5.0, t)))
    zanik = 1 - .72 * float(prog(5.2, 6.8, t))
    ob = dym(ob, t, zanik)
    ob = zarzewie(ob, t, zanik)
    p = float(prog(3.4, 5.4, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        ob += kol * kr * (1.8 * gasnie(t, 5.1, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 - .015 * float(prog(3.4, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob += GLOW[..., None] * (K.K_CZERWONY * .8 + K.K_BIALY * .35) * .12
    ob = dym(ob, t, 1., tryb='oddychaj')
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('68-dym', klatka, SEK, 6.9, samo, 'dym')
