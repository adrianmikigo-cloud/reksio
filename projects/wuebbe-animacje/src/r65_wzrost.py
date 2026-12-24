"""65 Wzrost: logo wyrasta z ziemi jak młode drzewo — korzenie rysują się pod ziemią,
pył/zarody światła unoszą się w powietrzu, na finale delikatne kołysanie wiatru."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_las-mgla_9x16.jpg') * .78
WIN = winieta(.5)
GY = 1290.                                       # linia gruntu
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
GLEBA = np.clip((_yy - GY) / 150., 0, 1)
GLEBA = GLEBA * GLEBA * (3 - 2 * GLEBA)
KOL_GLEBY = np.array([.014, .018, .012], 'float32')
KOP = np.exp(-((( _xx - 540) / 430.) ** 2 + ((_yy - (GY + 40)) / 130.) ** 2))
GLOW = np.exp(-((( _xx - 540) ** 2 + (_yy - 980) ** 2) / (400. ** 2)) * 2.2)

# --- warstwa logo (przycięta do bboxa + margines na obrót/skalę) ---
_ys, _xs = np.where(kr[..., 0] > .02)
by0, by1, bx0, bx1 = _ys.min(), _ys.max(), _xs.min(), _xs.max()
PAD = 90
sy0, sy1 = max(by0 - PAD, 0), min(by1 + PAD, H)
sx0, sx1 = max(bx0 - PAD, 0), min(bx1 + PAD, W)
KOLC = kol[sy0:sy1, sx0:sx1].copy()
KRC = kr[sy0:sy1, sx0:sx1, 0].copy()
BH, BW = KRC.shape
BH0 = by1 - by0                                  # wysokość samego znaku (bez PAD)
CXC = (sx0 + sx1) / 2                            # środek warstwy w kadrze (kotwica wzrostu)


def wklej(ob, spr, alfa, cx, cy):
    hs, ws = spr.shape[:2]
    x0, y0 = int(round(cx - ws / 2)), int(round(cy - hs / 2))
    xa, xb = max(x0, 0), min(x0 + ws, W)
    ya, yb = max(y0, 0), min(y0 + hs, H)
    if xb <= xa or yb <= ya:
        return
    sa = alfa[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
    ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - sa) + spr[ya - y0:yb - y0, xa - x0:xb - x0] * sa


# --- korzenie: losowe spacery w dół od podstawy znaku ---
rgk = np.random.default_rng(65)
KORZENIE = []


def nowy_korzen(x0, y0, kat, dl, grub):
    pts = [(x0, y0)]
    cx_, cy_, a_ = x0, y0, kat
    n = max(2, int(dl / 30))
    for _ in range(n):
        a_ += rgk.normal(0, .22)
        cx_ += 30 * math.sin(a_)
        cy_ += 30 * math.cos(a_)
        pts.append((cx_, cy_))
    KORZENIE.append((np.array(pts, 'float32'), grub))
    if dl > 120 and rgk.random() < .75:
        j = rgk.integers(1, len(pts) - 1)
        nowy_korzen(pts[j][0], pts[j][1], a_ + rgk.choice([-1, 1]) * rgk.uniform(.5, .95), dl * rgk.uniform(.4, .6), max(1, grub - 1))


for _x0 in np.linspace(bx0 + 90, bx1 - 90, 8):
    nowy_korzen(float(_x0), GY - 6, rgk.normal(0, .3), rgk.uniform(150, 240), 3)
print('korzenie:', len(KORZENIE))


def rysuj_korzenie(udzial, moc):
    m = np.zeros((H, W), 'uint8')
    for pts, grub in KORZENIE:
        nn = max(2, int(len(pts) * udzial))
        cv2.polylines(m, [pts[:nn].astype('int32')], False, 255, grub, cv2.LINE_AA)
    return (m.astype('float32') / 255. * moc)[..., None]


# --- zarody/pył światła ---
NS = 130
S_X = rgk.uniform(30, W - 30, NS)
S_V = rgk.uniform(26, 85, NS)
S_O = rgk.uniform(0, 1150, NS)
S_F = rgk.uniform(0, 6.28, NS)


def klatka(t, i):
    ob = BG.copy()
    ob = ob * (1 - GLEBA[..., None] * .94) + KOL_GLEBY * (GLEBA[..., None] * .94)
    u = float(prog(.3, 4.3, t))
    c1, c3 = 1.70158, 2.70158
    e = 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2 if u > 0 else 0.
    s = .08 + .92 * max(e, 0.)
    ob += KOP[..., None] * (K.K_CZERWONY * .16 + .03) * u
    ob += GLOW[..., None] * (K.K_BIALY * .55 + K.K_CZERWONY * .45) * (.05 + .30 * u)
    if u > 0:
        ob += rysuj_korzenie(u, .5) * (K.K_BIALY * .30 + .05)
    if u > 0:
        sway = 0.
        if t > 4.3:
            sway = .5 * math.sin(2 * math.pi * (t - 4.3) / 3.0) * math.exp(-(t - 4.3) / 2.0)
        M = cv2.getRotationMatrix2D((BW / 2, BH / 2), sway, s)
        kolw = cv2.warpAffine(KOLC, M, (BW, BH), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        krw = cv2.warpAffine(KRC, M, (BW, BH), flags=cv2.INTER_LINEAR, borderValue=0)
        # dół znaku po skalowaniu jest s*BH0/2 poniżej środka warstwy -> kotwica na GY
        cy_c = GY + 8 - s * BH0 / 2
        wklej(ob, kolw * 1.12, krw, CXC, cy_c)
    # zarody światła
    wiek = float(prog(.8, 2.6, t))
    if wiek > 0:
        yy_s = GY + 160 - ((S_V * t + S_O) % 1150)
        xx_s = S_X + 26 * np.sin(2 * math.pi * t / 2.3 + S_F)
        tw = (.35 + .65 * (.5 + .5 * np.sin(t * 2.1 + S_F * 2))) * wiek
        buf = np.zeros((H, W, 3), 'float32')
        pyl_gw(buf, xx_s.astype('float64'), yy_s.astype('float64'),
               ((K.K_CZERWONY * .8 + K.K_BIALY * .55) * tw[:, None]).astype('float64'))
        ob += buf * .8
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * u, cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob = ob * (1 - GLEBA[..., None] * .94) + KOL_GLEBY * (GLEBA[..., None] * .94)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('65-wzrost', klatka, SEK, 6.9, samo, 'wzrost')
