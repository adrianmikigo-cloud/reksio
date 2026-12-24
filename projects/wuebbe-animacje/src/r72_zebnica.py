"""72 Zębnica: przesłona z 18 zębami (motyw piły/koła zębatego ze znaku) otwiera się
obrotowo, odsłaniając logo; na finale wokół znaku osadza się stalowy pierścień zębaty."""
from silnik import *

import math

import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_korona_9x16.jpg') * .95
WIN = winieta(.5)
CX, CY = 540., 855.
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.sqrt((_xx - CX) ** 2 + (_yy - CY) ** 2).astype('float32')
ANG = np.arctan2(_yy - CY, _xx - CX).astype('float32')
NZ = 18


def tooth(ph):
    s = .5 + .5 * np.sin(NZ * ANG + ph)
    return (s ** 2.0).astype('float32')


def faza(t):
    return 5.5 * (1 - math.exp(-t / 1.5)) + .3 * math.sin(2 * math.pi * t / SEK) * float(prog(4.6, 6.0, t))


def promien(t):
    return -60 + 1240 * float(prog(.5, 3.2, t))


def krawedz(t):
    return promien(t) * (.80 + .20 * tooth(faza(t)))


# iskry wzdłuż krawędzi przesłony
rg = np.random.default_rng(72)
NS = 150
TB = rg.uniform(.6, 3.1, NS)
_ang = rg.uniform(0, 2 * math.pi, NS)
_Rt = np.array([promien(float(tb)) for tb in TB])
_tph = np.array([faza(float(tb)) for tb in TB])
_tooth_tb = (.5 + .5 * np.sin(NZ * _ang + _tph)) ** 2.0
ORG = np.c_[CX + _Rt * (.80 + .20 * _tooth_tb) * np.cos(_ang), CY + _Rt * (.80 + .20 * _tooth_tb) * np.sin(_ang)]
_tan = np.c_[-np.sin(_ang), np.cos(_ang)]
VEL = _tan * (rg.uniform(120, 330, NS) * rg.choice([-1, 1], NS))[:, None] + \
      np.c_[np.cos(_ang), np.sin(_ang)] * rg.uniform(40, 150, NS)[:, None]
ZYC = rg.uniform(.4, .85, NS)
KOLS = ((K.K_CZERWONY * 1.1 + K.K_BIALY * .5) * rg.uniform(.8, 1.8, (NS, 1))).astype('float64')
KOL_STAL = np.array([.135, .145, .128], 'float32')


def pierscien(ob, t, moc):
    th = tooth(faza(t))
    Rr = 660 * (.94 + .11 * th)
    band = np.clip((RAD - (Rr - 42)) / 10. + .5, 0, 1) * np.clip(((Rr + 42) - RAD) / 10. + .5, 0, 1)
    band = band * band * (3 - 2 * band)
    col = KOL_STAL[None, None, :] * (1 - th[..., None]) + (K.K_CZERWONY * .5)[None, None, :] * th[..., None]
    a = (band * moc)[..., None]
    return ob * (1 - a) + col * 1.15 * a


def klatka(t, i):
    ob = BG.copy()
    ob = pierscien(ob, t, .95 * float(prog(4.6, 5.9, t)))
    eR = krawedz(t)
    inside = np.clip((eR - RAD) / 28. + .5, 0, 1)
    inside = inside * inside * (3 - 2 * inside)
    m = KR * inside
    ob = ob * (1 - m[..., None]) + kol * 1.12 * m[..., None]
    # zapalona krawędź zębów podczas otwierania
    ed = np.exp(-(((RAD - eR) / 22.) ** 2)) * KR * (1 - float(prog(3.2, 4.2, t)))
    ob += ed[..., None] * (K.K_CZERWONY * 1.2 + K.K_BIALY * .3)
    wiek = t - TB
    zywe = (wiek > 0) & (wiek < ZYC)
    if zywe.any():
        X = ORG[zywe, 0] + VEL[zywe, 0] * wiek[zywe]
        Y = ORG[zywe, 1] + VEL[zywe, 1] * wiek[zywe]
        buf = np.zeros((H, W, 3), 'float32')
        pyl_gw(buf, X.astype('float64'), Y.astype('float64'),
               (KOLS[zywe] * (1 - wiek[zywe] / ZYC[zywe])[:, None]).astype('float64'))
        ob += buf
    ob += kol * kr * (1.8 * gasnie(t, 3.4, .45, .06))
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(3.2, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob = pierscien(ob, t, .5)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('72-zebnica', klatka, SEK, 6.9, samo, 'zebnica')
