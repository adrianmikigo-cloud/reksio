"""61 Piła (branża leśna): tarcza piły przecina kadr po skosie i „wycina" logo iskrząc,
potem odjeżdża w górny róg. Motyw znaku WUEBBE (piła + koło zębate). Parametry: konfig.py."""
from silnik import *

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import konfig as K

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_sloje_9x16.jpg') * .95
WIN = winieta(.5)
CX, CY = W / 2, 850.
DIRv = np.array([.86, .51])                      # kierunek cięcia (w dół-w prawo)
PERPv = np.array([-.51, .86])
_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
S = (_xx - CX) * DIRv[0] + (_yy - CY) * DIRv[1]  # współrzędna cięcia per piksel


def sprite_pily(r=320):
    """Tarcza piły 2r x 2r: zęby, stalowy dysk, zielona piasta marki. Zwraca RGBA float."""
    d = 2 * r
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    c = r
    nz = 44
    pts = []
    for j in range(nz * 2):
        a0 = 2 * math.pi * j / (nz * 2)
        rr = (r - 8) if j % 2 else (r - 46)
        pts.append((c + rr * math.cos(a0), c + rr * math.sin(a0)))
    dr.polygon(pts, fill=(150, 152, 146, 255))
    dr.ellipse([c - r + 48, c - r + 48, c + r - 48, c + r - 48], outline=(96, 98, 94, 255), width=10)
    dr.ellipse([c - r + 74, c - r + 74, c + r - 74, c + r - 74], fill=(120, 122, 116, 255))
    dr.ellipse([c - 96, c - 96, c + 96, c + 96], fill=(40, 42, 38, 255))
    dr.ellipse([c - 72, c - 72, c + 72, c + 72], fill=(148, 193, 31, 255))   # piasta = zieleń marki
    dr.ellipse([c - 22, c - 22, c + 22, c + 22], fill=(52, 54, 50, 255))
    im = im.filter(ImageFilter.GaussianBlur(.6))
    a = np.asarray(im).astype('float32') / 255.
    a[..., :3] = a[..., :3] ** 2.2
    return im, a[..., :3], a[..., 3]


BLADE_IM, BLADE_RGB, BLADE_A = sprite_pily()
BR = 320.                                        # promień tarczy w kadrze


def wklej(ob, spr, alfa, cx, cy, skala=1.):
    hs, ws = spr.shape[:2]
    hs2, ws2 = int(hs * skala), int(ws * skala)
    if (hs2, ws2) != (hs, ws):
        spr = np.asarray(Image.fromarray((np.clip(spr, 0, 1) ** (1 / 2.2) * 255).astype('uint8')).resize((ws2, hs2), Image.BILINEAR)).astype('float32') / 255.
        alfa = np.asarray(Image.fromarray((alfa * 255).astype('uint8')).resize((ws2, hs2), Image.BILINEAR)).astype('float32') / 255.
    x0, y0 = int(cx - ws2 / 2), int(cy - hs2 / 2)
    xa, xb = max(x0, 0), min(x0 + ws2, W)
    ya, yb = max(y0, 0), min(y0 + hs2, H)
    if xb <= xa or yb <= ya:
        return ob
    sub_a = alfa[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
    ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - sub_a) + spr[ya - y0:yb - y0, xa - x0:xb - x0] * sub_a
    return ob


def ciecie(t):
    return -840 + 1680 * float(prog(.45, 2.9, t))


def pozycja_tarczy(t):
    c = ciecie(t)
    px = CX + DIRv[0] * c + PERPv[0] * (-BR * .55)
    py = CY + DIRv[1] * c + PERPv[1] * (-BR * .55)
    wej = float(prog(0., .45, t))                # wjazd z prawego górnego rogu
    px = px * wej + 1180 * (1 - wej)
    py = py * wej + (-220) * (1 - wej)
    park = float(prog(3.0, 4.1, t))              # odjazd i parking w górnym rogu
    px = px * (1 - park) + 905 * park
    py = py * (1 - park) + 250 * park
    return px, py


def obrot(t):
    if t < 3.0:
        return 2 * math.pi * 1.35 * t
    return 2 * math.pi * 1.35 * 3.0 + 2 * math.pi * 1.35 * 2.4 * (1 - math.exp(-(t - 3.0) / 2.4))


# iskry spod tarczy wzdłuż linii cięcia
rg = np.random.default_rng(61)
NS = 300
TB = rg.uniform(.5, 2.9, NS)
_cc = np.array([ciecie(float(tb)) for tb in TB])
_jt = rg.uniform(-40, 40, NS)
KON = np.c_[CX + DIRv[0] * _cc + PERPv[0] * _jt, CY + DIRv[1] * _cc + PERPv[1] * _jt]
_ang = rg.uniform(-1.1, 1.1, NS) + math.atan2(-DIRv[1], -DIRv[0])
_spd = rg.uniform(260, 880, NS)
VEL = np.c_[_spd * np.cos(_ang), _spd * np.sin(_ang) + 320]
ZYC = rg.uniform(.45, 1.05, NS)
KOLS = np.where(rg.random((NS, 1)) < .45, K.K_CZERWONY, np.array([.65, .68, .62])) * rg.uniform(1.7, 3.1, (NS, 1))
KOLS = KOLS.astype('float64')


def klatka(t, i):
    ob = BG.copy()
    c = ciecie(t)
    vis = np.clip((c - S) / 70. + .5, 0, 1)
    vis = vis * vis * (3 - 2 * vis)
    m = KR * vis
    ob = ob * (1 - m[..., None]) + kol * m[..., None]
    # rozgrzana linia cięcia
    linia = np.exp(-((c - S) / 30.) ** 2) * KR
    ob += linia[..., None] * (K.K_CZERWONY * 1.5 + .35) * (1 - float(prog(2.9, 3.6, t)))
    # iskry
    wiek = t - TB
    zywe = (wiek > 0) & (wiek < ZYC)
    if zywe.any():
        X = KON[zywe, 0] + VEL[zywe, 0] * wiek[zywe]
        Y = KON[zywe, 1] + VEL[zywe, 1] * wiek[zywe] + 480 * wiek[zywe] ** 2
        buf = np.zeros((H, W, 3), 'float32')
        pyl_gw(buf, X.astype('float64'), Y.astype('float64'),
               (KOLS[zywe] * (1 - wiek[zywe] / ZYC[zywe])[:, None]).astype('float64'))
        ob += buf + rozmyj(buf, 3) * .4
    # tarcza
    kat = math.degrees(obrot(t))
    spr = BLADE_IM.rotate(-kat, resample=Image.BILINEAR)
    sa = np.asarray(spr).astype('float32') / 255.
    srgb = sa[..., :3].copy()
    srgb = srgb ** 2.2
    bx, by = pozycja_tarczy(t)
    ob = wklej(ob, srgb, sa[..., 3], bx, by)
    # finał: logo w pełni + lekki błysk po zakończeniu cięcia + sweep światła
    ob += kol * kr * (2.2 * gasnie(t, 3.0, .35, .05))
    sw = float(prog(5.0, 6.1, t))
    if 0 < sw < 1:
        pas = np.exp(-((_yy - (200 + 1500 * sw)) / 80.) ** 2) * KR
        ob += pas[..., None] * (K.K_BIALY * .5 + K.K_CZERWONY * .3)
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .02 * float(prog(3.0, 7, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .04 * math.sin(2 * math.pi * t / 6), 12 * math.sin(2 * math.pi * t / 6 + 1), cy=850)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('61-pila', klatka, SEK, 6.4, samo, 'pila')
