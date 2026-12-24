"""64 Liście: jesienny/zimowy wir liści zlatuje z góry kadru i osiada w kształcie logo,
na finale czysty znak. Liście rysowane jako sprite'y w odcieniach zieleni marki."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * 1.3
WIN = winieta(.5)
rg = np.random.default_rng(64)

# --- bank sprite'ów liści: 5 kolorów x 12 obrotów x 3 skale ---
KOLORY_LISCI = [(148, 193, 31), (118, 163, 34), (96, 138, 42), (176, 208, 92), (124, 152, 84)]


def lisbase(kolor):
    SS = 4
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    L, Wd = S * .78, S * .42
    lewe, prawe = [], []
    for j in range(25):
        s = j / 24
        yy = cy - L / 2 + L * s
        ww = Wd / 2 * (math.sin(math.pi * s ** .92) ** .85)
        lewe.append((cx - ww, yy))
        prawe.append((cx + ww, yy))
    d.polygon(lewe + prawe[::-1], fill=kolor + (255,))
    d.line([(cx, cy - L / 2 + 6), (cx, cy + L / 2 - 4)], fill=(235, 245, 200, 150), width=int(S * .016))
    d.line([(cx, cy + L / 2 - 4), (cx - S * .02, cy + L / 2 + S * .05)], fill=kolor + (255,), width=int(S * .03))
    im = im.resize((96, 96), Image.LANCZOS)
    return im


BANK = []
for kol_l in KOLORY_LISCI:
    baza = lisbase(kol_l)
    for ri in range(12):
        rot = baza.rotate(ri * 30, resample=Image.BILINEAR)
        for sc in (.55, .82, 1.12):
            sz = max(8, int(96 * sc))
            sp = rot.resize((sz, sz), Image.BILINEAR)
            a = np.asarray(sp).astype('float32') / 255.
            rgb = (a[..., :3] ** 2.2).astype('float32') * .82
            BANK.append((rgb, a[..., 3].copy()))
NB = len(BANK)


def wklej(ob, spr, alfa, cx, cy, skala_a=1.):
    hs, ws = spr.shape[:2]
    x0, y0 = int(round(cx - ws / 2)), int(round(cy - hs / 2))
    xa, xb = max(x0, 0), min(x0 + ws, W)
    ya, yb = max(y0, 0), min(y0 + hs, H)
    if xb <= xa or yb <= ya:
        return
    sa = alfa[ya - y0:yb - y0, xa - x0:xb - x0] * skala_a
    sa3 = sa[..., None]
    ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - sa3) + spr[ya - y0:yb - y0, xa - x0:xb - x0] * sa3


# --- liście osiadające w logo ---
NL = 340
TGT = punkty_w(kr[..., 0], NL, rg, kraw=6., kr=1.1)
STA = np.c_[TGT[:, 0] - rg.uniform(520, 1180, NL), TGT[:, 1] - rg.uniform(150, 850, NL)]
DŁ = np.hypot(TGT[:, 0] - STA[:, 0], TGT[:, 1] - STA[:, 1])
OPO = np.clip(DŁ / 1500., 0, 1.3)
TRW = rg.uniform(1.7, 2.7, NL)
SPR_I = rg.integers(0, NB, NL)
ROT_F = rg.uniform(0, 360, NL)
ROT_S = rg.uniform(200, 620, NL) * rg.choice([-1, 1], NL)
FREQ = rg.uniform(1.5, 3.2, NL)
FAZA = rg.uniform(0, 6.28, NL)
AMP = rg.uniform(18, 64, NL)
_dxy = TGT - STA
_dn = np.hypot(_dxy[:, 0], _dxy[:, 1]) + 1e-6
PERP = np.c_[-_dxy[:, 1] / _dn, _dxy[:, 0] / _dn]

# --- liście ambientowe (ciągły opad) ---
NA = 26
A_X = rg.uniform(-40, W + 40, NA)
A_Y0 = rg.uniform(0, H + 200, NA)
A_V = rg.uniform(70, 150, NA)
A_SPR = rg.integers(0, NB, NA)
A_ROT = rg.uniform(0, 360, NA)
A_FA = rg.uniform(0, 6.28, NA)


def rysuj_liscie(ob, t, final_fade=1.):
    # ambient
    for j in range(NA):
        yy = (A_Y0[j] + A_V[j] * t) % (H + 240) - 120
        xx = A_X[j] + 46 * math.sin(t * .9 + A_FA[j])
        spr, al = BANK[A_SPR[j]]
        wklej(ob, spr, al, xx, yy, .75)
    # osiadające
    u = np.clip((t - OPO) / TRW, 0, 1)
    ue = 1 - (1 - u) ** 3
    akty = np.where((u > 0) & (u < 1) | (u >= 1))[0]
    for j in akty:
        if u[j] >= 1 and final_fade <= 0:
            continue
        hu = ue[j]
        sx = STA[j, 0] + (TGT[j, 0] - STA[j, 0]) * hu + PERP[j, 0] * math.sin(u[j] * math.pi * FREQ[j] + FAZA[j]) * AMP[j] * (1 - u[j])
        sy = STA[j, 1] + (TGT[j, 1] - STA[j, 1]) * hu + PERP[j, 1] * math.sin(u[j] * math.pi * FREQ[j] + FAZA[j]) * AMP[j] * (1 - u[j])
        kat = ROT_F[j] + ROT_S[j] * (1 - u[j])
        ri = (int(round(kat / 30)) % 12)
        kol_idx = SPR_I[j] // 36
        sca_idx = SPR_I[j] % 3
        spr, al = BANK[kol_idx * 36 + ri * 3 + sca_idx]
        a_in = min(1., u[j] / .1) if u[j] < 1 else 1.
        wklej(ob, spr, al, sx, sy, a_in * final_fade if u[j] >= 1 else a_in)


def klatka(t, i):
    ob = BG.copy()
    fade = 1 - float(prog(5.6, 6.6, t))
    rysuj_liscie(ob, t, fade)
    p = float(prog(5.5, 6.5, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * kr * p
        ob += kol * kr * (1.7 * gasnie(t, 5.5, .45, .06) * p)
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(5.5, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    for j in range(NA):
        yy = (A_Y0[j] + A_V[j] * t) % (H + 240) - 120
        xx = A_X[j] + 46 * math.sin(t * .9 + A_FA[j])
        spr, al = BANK[A_SPR[j]]
        wklej(ob, spr, al, xx, yy, .75)
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('64-liscie', klatka, SEK, 6.9, samo, 'liscie')
