"""82 Wycinanka: pięć warstw płaskiej, papierowej sylwetki lasu (grzbiety sosen)
rozsuwa się w przeciwnych kierunkach i pionowo, odsłaniając logo. Paski kafelkowane."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
WIN = winieta(.4)
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
_t = (np.arange(H, dtype='float32') / H)[:, None, None]
SKY = (np.array([.150, .185, .135], 'float32')[None, None, :] * (1 - _t) +
       np.array([.045, .060, .045], 'float32')[None, None, :] * _t) * np.ones((1, W, 1), 'float32')
TW3 = W * 3


def pas_papier(ybaza, kolor, seed, peak):
    r = np.random.default_rng(seed)
    pts = []
    xx = 0.
    while xx < W:
        wdt = r.uniform(95, 195)
        pk = r.uniform(*peak)
        vy = r.uniform(-14, 26)
        pts.append((xx + wdt * .5, -pk))
        pts.append((min(xx + wdt, float(W)), vy))
        xx += wdt
    pts = [(0., 0.)] + pts + [(float(W), 0.)]
    ridge = []
    for kk in range(3):
        for (px, py) in pts:
            ridge.append((px + kk * W, ybaza + py))
    poly = ridge + [(float(TW3), float(H)), (0., float(H))]
    im = Image.new('RGBA', (TW3, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(poly, fill=kolor + (255,))
    a = np.asarray(im).astype('float32') / 255.
    rgb = (a[..., :3] ** 2.2).astype('float32')
    out = np.empty((H, TW3, 4), 'float32')
    out[..., :3] = rgb
    out[..., 3] = a[..., 3]
    return out


# (y_bazy, kolor sRGB, seed, amplituda przesunięcia X, przesunięcie Y przy otwarciu)
WARSTWY = [
    (400, (96, 112, 90), 821, 150, -110),
    (640, (72, 88, 68), 822, -210, -100),
    (920, (50, 64, 48), 823, 190, -150),
    (1180, (32, 42, 32), 824, -250, 195),
    (1460, (17, 23, 18), 825, 230, 185),
]
PASY = [pas_papier(yb, kol_, sd, (45, 115)) for (yb, kol_, sd, _a, _d) in WARSTWY]


def wklej_pas(ob, strip, x_src, y_dest):
    hs = strip.shape[0]
    ya_d, yb_d = max(y_dest, 0), min(y_dest + hs, H)
    if yb_d <= ya_d:
        return
    ya_s = ya_d - y_dest
    yb_s = ya_s + (yb_d - ya_d)
    sa = strip[ya_s:yb_s, x_src:x_src + W, 3:4]
    ob[ya_d:yb_d, :] = ob[ya_d:yb_d, :] * (1 - sa) + strip[ya_s:yb_s, x_src:x_src + W, :3] * sa


def zloz(t, tryb):
    ob = SKY.copy()
    if tryb == 'klatka':
        part = float(prog(.6, 3.6, t))
        sway = 26 * math.sin(2 * math.pi * t / SEK)
    else:
        part = 0.
        sway = 60 * math.sin(2 * math.pi * t / SEK)
    p = float(prog(2.0, 4.2, t)) if tryb == 'klatka' else 0.
    for idx, (yb, _kol, _sd, amp, dyp) in enumerate(WARSTWY):
        if idx == 3 and tryb == 'klatka':
            if p > 0:
                ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        dx = int(amp * part + sway * (1 + idx * .35))
        dy = int(dyp * part + 5 * math.sin(2 * math.pi * t / 3.75 + idx))
        wklej_pas(ob, PASY[idx], W + dx, dy)
    return ob


def klatka(t, i):
    ob = zloz(t, 'klatka')
    ob += kol * kr * (1.8 * gasnie(t, 4.2, .5, .06) * float(prog(2.0, 4.2, t)))
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(3.6, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = zloz(t, 'samo')
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('82-wycinanka', klatka, SEK, 6.9, samo, 'wycinanka')
