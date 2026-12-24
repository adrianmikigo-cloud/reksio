"""75 Orbita: pierścień drewnianych wiórów krąży po pochyłej orbicie wokół środka
kadru (tył przed logo, przód za logo), logo pojawia się w środku pierścienia."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_korona_9x16.jpg') * .85
WIN = winieta(.5)
rg = np.random.default_rng(75)
CX, CY = 540., 855.

# bank wiórów: 4 odcienie drewna x 8 obrotów x 3 skale
KOL_WIOR = [(122, 108, 80), (138, 122, 90), (106, 96, 72), (128, 116, 88)]


def wiorbase(kolor):
    im = Image.new('RGBA', (84, 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 6, 80, 38], 9, fill=kolor + (255,))
    d.line([(12, 22), (72, 20)], fill=(kolor[0] // 2, kolor[1] // 2, kolor[2] // 2, 255), width=3)
    d.line([(16, 30), (66, 32)], fill=(min(255, kolor[0] + 24), min(255, kolor[1] + 24), min(255, kolor[2] + 20), 255), width=2)
    return im


BANK_W = []
for _kol in KOL_WIOR:
    _baza = wiorbase(_kol)
    for _ri in range(8):
        _r = _baza.rotate(_ri * 45, resample=Image.BILINEAR, expand=True)
        for _sc in (.7, 1.05, 1.45):
            _sz = (max(8, int(_r.width * _sc)), max(8, int(_r.height * _sc)))
            _sp = _r.resize(_sz, Image.BILINEAR)
            _a = np.asarray(_sp).astype('float32') / 255.
            BANK_W.append(((_a[..., :3] ** 2.2).astype('float32'), _a[..., 3].copy()))


def wklej(ob, spr, alfa, cx, cy, jas=1.):
    hs, ws = spr.shape[:2]
    x0, y0 = int(round(cx - ws / 2)), int(round(cy - hs / 2))
    xa, xb = max(x0, 0), min(x0 + ws, W)
    ya, yb = max(y0, 0), min(y0 + hs, H)
    if xb <= xa or yb <= ya:
        return
    sa = (alfa[ya - y0:yb - y0, xa - x0:xb - x0] * jas)[..., None]
    ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - sa) + (spr[ya - y0:yb - y0, xa - x0:xb - x0] * jas) * sa


NC = 130
C_PH = rg.uniform(0, 2 * math.pi, NC)
C_W = rg.uniform(.22, .45, NC) * rg.choice([1, 1, 1, -1], NC)
C_R = rg.uniform(505, 665, NC)
C_VI = rg.integers(0, 4, NC)
C_SI = rg.integers(0, 3, NC)
C_SPIN = rg.uniform(.5, 1.6, NC)
C_JAS = rg.uniform(.65, 1.2, NC)


def wiory(ob, t, czesc):
    squash = .60 + .16 * math.sin(2 * math.pi * t / SEK)
    bob = 12 * math.sin(2 * math.pi * t / SEK + .7)
    for j in range(NC):
        ang = C_PH[j] + C_W[j] * t
        behind = math.sin(ang) < 0
        if (czesc == 'tyl') != behind:
            continue
        xx_ = CX + C_R[j] * math.cos(ang)
        yy_ = CY + bob + C_R[j] * math.sin(ang) * squash
        rot = int(((math.degrees(ang) + math.degrees(C_SPIN[j] * t)) / 45) % 8)
        spr, al = BANK_W[(C_VI[j] * 8 + rot) * 3 + C_SI[j]]
        wklej(ob, spr, al, xx_, yy_, C_JAS[j] * (.55 if behind else 1.) * (1 - .8 * float(prog(5.0, 6.4, t))))
    return ob


def klatka(t, i):
    ob = BG.copy()
    ob = wiory(ob, t, 'tyl')
    p = float(prog(2.2, 4.4, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * 1.15 * kr * p
        ob += kol * kr * (1.7 * gasnie(t, 4.2, .5, .06) * p)
    ob = wiory(ob, t, 'przod')
    ob = ob * WIN
    return ton(kamera(ob, 1.04 - .015 * float(prog(2.2, 6.0, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    ob = wiory(ob, t, 'tyl')
    ob = wiory(ob, t, 'przod')
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .02 * math.sin(2 * math.pi * t / SEK), cy=850), 1.35, i)


if __name__ == '__main__':
    start('75-orbita', klatka, SEK, 6.9, samo, 'orbita')
