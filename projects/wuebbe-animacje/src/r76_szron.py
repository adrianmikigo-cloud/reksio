"""76 Szron: kryształy szronu (dendryty) narastają od krawędzi kadru do środka,
logo wyłania się w wolnym oknie, na finale szron topnieje. Parametry: konfig.py."""
from silnik import *

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * .75
WIN = winieta(.5)
CX, CY = 540., 855.
KOL_SZ = K.K_BIALY * 1.25 + np.array([.02, .05, .07], 'float32')
rg = np.random.default_rng(76)

SEG = []


def rosnie(x0, y0, kat, dl, gleb, t0):
    x1 = x0 + dl * math.cos(kat)
    y1 = y0 + dl * math.sin(kat)
    if not (-30 < x1 < W + 30 and -30 < y1 < H + 30):
        return
    SEG.append((x0, y0, x1, y1, max(1, 4 - gleb // 2), t0))
    if gleb >= 7 or math.hypot(x1 - CX, y1 - CY) < 605:
        return
    for sgn in (-1, 1):
        if rg.random() < .18:
            continue
        rosnie(x1, y1, kat + sgn * rg.uniform(.3, .75), dl * rg.uniform(.68, .85),
               gleb + 1, t0 + dl / 150.)


# nasiona na krawędziach kadru, wzrost ku środkowi
for _ in range(16):
    bok = _ % 4
    if bok == 0:
        sx_, sy_ = rg.uniform(0, W), 8.
    elif bok == 1:
        sx_, sy_ = rg.uniform(0, W), H - 8.
    elif bok == 2:
        sx_, sy_ = 8., rg.uniform(0, H)
    else:
        sx_, sy_ = W - 8., rg.uniform(0, H)
    kat0 = math.atan2(CY - sy_, CX - sx_)
    rosnie(float(sx_), float(sy_), kat0, 30., 0, .25)
print('szron: segmentów', len(SEG))

# miękki nalot przy krawędziach
_rim = Image.new('L', (W, H), 0)
_dr = ImageDraw.Draw(_rim)
for _ in range(130):
    _cx, _cy = rg.uniform(-80, W + 80), rg.uniform(-80, H + 80)
    if min(_cx, _cy, W - _cx, H - _cy) > 300:
        continue
    _r = rg.uniform(40, 150)
    _dr.ellipse([_cx - _r, _cy - _r * .7, _cx + _r, _cy + _r * .7], fill=int(rg.uniform(22, 68)))
FROST_TEX = np.asarray(_rim.filter(ImageFilter.GaussianBlur(13))).astype('float32') / 255.


def klatka(t, i):
    ob = BG.copy()
    grow = float(prog(.25, 3.2, t))
    thaw = 1 - .55 * float(prog(5.0, 6.6, t))
    ob += FROST_TEX[..., None] * KOL_SZ * (.22 * grow * thaw + .05 * float(prog(0., .8, t)))
    m = np.zeros((H, W), 'float32')
    for (x0, y0, x1, y1, grub, t0) in SEG:
        if t < t0:
            continue
        u = min(1., (t - t0) / .22)
        cv2.line(m, (int(x0), int(y0)), (int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)),
                 (float(u),), grub, cv2.LINE_AA)
    ob += m[..., None] * KOL_SZ * (.85 * thaw)
    p = float(prog(2.6, 4.6, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        ob += kol * kr * (1.7 * gasnie(t, 4.4, .5, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 - .02 * float(prog(2.6, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    grow = float(prog(.25, 3.2, t))
    ob += FROST_TEX[..., None] * KOL_SZ * (.22 * grow + .04)
    m = np.zeros((H, W), 'float32')
    for (x0, y0, x1, y1, grub, t0) in SEG:
        if t < t0:
            continue
        u = min(1., (t - t0) / .22)
        cv2.line(m, (int(x0), int(y0)), (int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)),
                 (float(u),), grub, cv2.LINE_AA)
    ob += m[..., None] * KOL_SZ * .85
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('76-szron', klatka, SEK, 6.9, samo, 'szron')
