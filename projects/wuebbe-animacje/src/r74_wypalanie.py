"""74 Wypalanie: pień/słoje wjeżdża w kadr, gorące żelazo wbija logo w drewno
(żar gaśnie od pomarańczu do ciemnego znaku wypalenia), unosi się dym,
na finale czyste logo w kolorach marki. Parametry: konfig.py."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_sloje_9x16.jpg') * .8
WIN = winieta(.5)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.sqrt((_xx - 540) ** 2 + (_yy - 860) ** 2)
CIEM = (.5 + .5 * np.clip(1 - (RAD - 520) / 460., 0, 1)).astype('float32')   # przyciemnienie poza „pniem"

# miękki sprite dymu
def _sprite(seed):
    r = np.random.default_rng(seed)
    im = Image.new('L', (256, 256), 0)
    d = ImageDraw.Draw(im)
    for _ in range(18):
        cx, cy = r.uniform(60, 196, 2)
        rad = r.uniform(16, 52)
        d.ellipse([cx - rad, cy - rad * .8, cx + rad, cy + rad * .8], fill=int(r.uniform(35, 95)))
    im = im.filter(ImageFilter.GaussianBlur(14))
    yy, xx = np.mgrid[0:256, 0:256].astype('float32')
    m = np.exp(-(((xx - 128) ** 2 + (yy - 128) ** 2) / (2 * 72. ** 2)))
    a = np.asarray(im).astype('float32') / 255. * m
    return a / (a.max() + 1e-6)


BANK_S = [_sprite(741), _sprite(742)]


def wklej(ob, spr, cx, cy, kolor, moc):
    hs, ws = spr.shape
    x0, y0 = int(round(cx - ws / 2)), int(round(cy - hs / 2))
    xa, xb = max(x0, 0), min(x0 + ws, W)
    ya, yb = max(y0, 0), min(y0 + hs, H)
    if xb <= xa or yb <= ya:
        return
    a = (spr[ya - y0:yb - y0, xa - x0:xb - x0] * moc)[..., None]
    ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - a) + kolor * a


rg = np.random.default_rng(74)
ND = 24
D_X = rg.uniform(240, 840, ND)
D_Y = rg.uniform(620, 1050, ND)
D_T0 = rg.uniform(2.0, 4.6, ND)
D_PH = rg.uniform(0, 6.28, ND)
D_SPR = rg.integers(0, 2, ND)

TP = 1.9                                         # moment przyłożenia żelaza


def klatka(t, i):
    ob = BG.copy() * CIEM[..., None]
    wej = float(prog(0., 1.1, t))
    dx = int(-250 * (1 - wej))                    # pień wjeżdża z lewej i osadza się
    burn = KR * float(prog(TP, TP + .3, t))
    ob = ob * (1 - burn[..., None] * .55) + np.array([.020, .016, .012], 'float32') * burn[..., None] * .55
    if t > TP:                                   # żar: jasny pomarańcz → ciemna czerwień
        heat = math.exp(-(t - TP) / 1.15)
        c_heat = np.array([.45, .08, .02]) * (1 - heat) + np.array([1.25, .55, .12]) * heat
        ob += KR[..., None] * c_heat * (heat * 1.7) * float(prog(TP, TP + .12, t))
    # dym po wypaleniu
    for j in range(ND):
        age = t - D_T0[j]
        if age < 0 or age > 2.6:
            continue
        xx_ = D_X[j] + 42 * math.sin(age * 1.4 + D_PH[j])
        yy_ = D_Y[j] - 150 * age
        env = math.sin(math.pi * min(age / 2.6, 1.)) ** 1.2
        wklej(ob, BANK_S[D_SPR[j]], xx_, yy_, np.array([.13, .14, .12], 'float32'), .30 * env)
    pf = float(prog(5.0, 6.2, t))
    if pf > 0:
        ob = ob * (1 - KR[..., None] * pf) + kol * 1.12 * KR[..., None] * pf
    ob = ob * WIN
    return ton(kamera(ob, 1.05 - .02 * float(prog(1.9, 5.0, t)), dx, 0, cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy() * CIEM[..., None]
    ob = ob * WIN
    return ton(kamera(ob, 1.05 + .04 * math.sin(2 * math.pi * t / 6), int(14 * math.sin(2 * math.pi * t / 6 + 1)), 0, cy=850), 1.35, i)


if __name__ == '__main__':
    start('74-wypalanie', klatka, SEK, 6.9, samo, 'wypalanie')
