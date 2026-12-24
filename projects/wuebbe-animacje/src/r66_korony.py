"""66 Korony: czarne korony sosen z góry i dołu kadru kołyszą się na wietrze i rozsuwa-
ją się, odsłaniając prześwit światła z logo w środku. Parametry: konfig.py."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * 1.08
WIN = winieta(.5)
TW = W * 3                                     # szerokość pasa koron (okno startowe = środek)
TS_H, BS_H = 640, 580                          # wysokości pasów góra/dół


def pas_koron(gora, seed):
    """Pas sylwetek koron: solidna krawędź + zęby koron w stronę środka kadru."""
    r = np.random.default_rng(seed)
    hh = TS_H if gora else BS_H
    im = Image.new('RGBA', (TW, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def warstwa(kolor, solid, dep0, dep1, szer0, szer1):
        if gora:
            d.rectangle([0, 0, TW, solid], fill=kolor)
        else:
            d.rectangle([0, hh - solid, TW, hh], fill=kolor)
        x_ = -60.
        while x_ < TW + 60:
            w_ = r.uniform(szer0, szer1)
            dep = r.uniform(dep0, dep1)
            if gora:
                d.polygon([(x_, 0), (x_ + w_, 0), (x_ + w_ / 2 + r.uniform(-30, 30), dep)], fill=kolor)
                if r.random() < .5:
                    d.polygon([(x_ + w_ * .3, 0), (x_ + w_ * .75, 0), (x_ + w_ * .5, dep * r.uniform(.5, .8))], fill=kolor)
            else:
                d.polygon([(x_, hh), (x_ + w_, hh), (x_ + w_ / 2 + r.uniform(-30, 30), hh - dep)], fill=kolor)
                if r.random() < .5:
                    d.polygon([(x_ + w_ * .3, hh), (x_ + w_ * .75, hh), (x_ + w_ * .5, hh - dep * r.uniform(.5, .8))], fill=kolor)
            x_ += w_ * r.uniform(.45, .8)

    warstwa((26, 36, 28, 240), 210, 380, 640, 130, 240)     # plan dalszy (jaśniejszy)
    warstwa((8, 12, 9, 255), 120, 260, 560, 90, 180)       # plan bliższy (ciemny)
    im = im.filter(ImageFilter.GaussianBlur(1.1))
    a = np.asarray(im).astype('float32') / 255.
    rgb = (a[..., :3] ** 2.2).astype('float32')
    return rgb, a[..., 3].copy()


TOPC, TOPA = pas_koron(True, 661)
BOTC, BOTA = pas_koron(False, 662)


def wklej_pas(ob, spr, alfa, x_src, y_dest):
    """Wycina okno [x_src:x_src+W] z pasa i wkleja na pełną szerokość od y_dest."""
    hs = spr.shape[0]
    ya_d, yb_d = max(y_dest, 0), min(y_dest + hs, H)
    if yb_d <= ya_d:
        return
    ya_s = ya_d - y_dest
    yb_s = ya_s + (yb_d - ya_d)
    sa = alfa[ya_s:yb_s, x_src:x_src + W][..., None]
    ob[ya_d:yb_d, :] = ob[ya_d:yb_d, :] * (1 - sa) + spr[ya_s:yb_s, x_src:x_src + W] * sa


# drobne prześwity światła (dapple)
_rg = np.random.default_rng(663)
_im = Image.new('L', (W, H), 0)
_d = ImageDraw.Draw(_im)
for _ in range(60):
    _cx, _cy = _rg.uniform(0, W), _rg.uniform(0, H)
    _r = _rg.uniform(14, 60)
    _d.ellipse([_cx - _r, _cy - _r * .6, _cx + _r, _cy + _r * .6], fill=int(_rg.integers(40, 130)))
DAPPLE = np.asarray(_im.filter(ImageFilter.GaussianBlur(9))).astype('float32') / 255.
_yy6, _xx6 = np.mgrid[0:H, 0:W].astype('float32')
CENGLOW = np.exp(-((( _xx6 - 540) ** 2 + (_yy6 - 850) ** 2) / (520. ** 2)) * 2.0)
KOL_CG = np.array([.20, .24, .16], 'float32')


def zloz(t):
    ox = int(TW // 2 - W // 2 + 150 * math.sin(2 * math.pi * t / SEK) + 50 * math.sin(2 * math.pi * t / 3.75 + 1))
    part = float(prog(.5, 3.4, t))
    sh = int(6 * math.sin(2 * math.pi * t / 3.75))
    return ox, -int(430 * part) + sh, int(400 * part) + sh


def klatka(t, i):
    ob = BG.copy()
    ob += CENGLOW[..., None] * KOL_CG * (.55 + .45 * float(prog(.5, 3.4, t)))
    ob += np.roll(DAPPLE, int(9 * t), axis=1)[..., None] * (K.K_BIALY * .5 + K.K_CZERWONY * .25) * .16
    ox, dy_g, dy_d = zloz(t)
    wklej_pas(ob, TOPC, TOPA, ox, dy_g)
    wklej_pas(ob, BOTC, BOTA, ox, H - BS_H + dy_d)
    p = float(prog(1.8, 4.6, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * kr * p
        ob += kol * kr * (1.6 * gasnie(t, 4.6, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .02 * float(prog(4.6, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob += CENGLOW[..., None] * KOL_CG * (.55 + .45 * float(prog(.5, 3.4, t)))
    ob += np.roll(DAPPLE, int(9 * t), axis=1)[..., None] * (K.K_BIALY * .5 + K.K_CZERWONY * .25) * .16
    ox, dy_g, dy_d = zloz(t)
    wklej_pas(ob, TOPC, TOPA, ox, dy_g)
    wklej_pas(ob, BOTC, BOTA, ox, H - BS_H + dy_d)
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('66-korony', klatka, SEK, 6.9, samo, 'korony')
