"""69 Frez CNC: głowica frezu rysuje kontur logo w drewnianych deskach (pył i iskry),
potem znak wypełnia się kolorem marki jak inkrustacja. Kontury z maski logo (OpenCV)."""
from silnik import *

import math

import cv2
import numpy as np

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
KR = kr[..., 0]
BG = tlo('tlo_deski_9x16.jpg') * 1.05
WIN = winieta(.5)

M = (KR > .5).astype('uint8')
_cnts, _ = cv2.findContours(M, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
_cnts = [c for c in _cnts if cv2.contourArea(c) > 140]
_cnts.sort(key=lambda c: -cv2.contourArea(c))
LINIE = []
for _c in _cnts:
    _p = _c[:, 0, :].astype('float32')
    _p = np.vstack([_p, _p[:1]])
    _d = np.hypot(np.diff(_p[:, 0]), np.diff(_p[:, 1]))
    LINIE.append((_p, np.r_[0., np.cumsum(_d)]))
TOT = float(sum(L[1][-1] for L in LINIE))
print('frez: konturów', len(LINIE), 'długość', int(TOT))


def punkt_freza(s):
    """Pozycja frezu po przebyciu s pikseli ścieżki + indeks konturu do rysowania."""
    acc = 0.
    for pts, cum in LINIE:
        if s <= acc + cum[-1]:
            r = s - acc
            j = int(np.searchsorted(cum, r) - 1)
            j = max(0, min(j, len(pts) - 2))
            seg = max(cum[j + 1] - cum[j], 1e-6)
            f = (r - cum[j]) / seg
            return pts[j] * (1 - f) + pts[j + 1] * f, pts, cum, r
        acc += cum[-1]
    return LINIE[-1][0][-1], LINIE[-1][0], LINIE[-1][1], LINIE[-1][1][-1]


def sciezka_do(s):
    """Listy punktów (per kontur) narysowane do długości s."""
    out = []
    acc = 0.
    for pts, cum in LINIE:
        r = s - acc
        if r <= 0:
            break
        if r >= cum[-1]:
            out.append(pts.astype('int32'))
        else:
            j = int(np.searchsorted(cum, r) - 1)
            j = max(0, min(j, len(pts) - 2))
            seg = max(cum[j + 1] - cum[j], 1e-6)
            f = (r - cum[j]) / seg
            cz = pts[j] * (1 - f) + pts[j + 1] * f
            out.append(np.vstack([pts[:j + 1], cz[None, :]]).astype('int32'))
        acc += cum[-1]
    return out


_yy, _xx = np.mgrid[0:H, 0:W].astype('float32')
GLOWC = np.exp(-((( _xx - 540) ** 2 + (_yy - 850) ** 2) / (60. ** 2)) * 2.0)  # tylko kształt; pozycja przez przesunięcie poniżej


def glow_sprite(rad=64):
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1].astype('float32')
    return np.exp(-((xx ** 2 + yy ** 2) / (rad * .62) ** 2) * 2.0)


GLOW_S = glow_sprite()
GR = GLOW_S.shape[0] // 2


def wklej_add(ob, spr, cx, cy, kolor, moc):
    hs, ws = spr.shape
    x0, y0 = int(round(cx - ws / 2)), int(round(cy - hs / 2))
    xa, xb = max(x0, 0), min(x0 + ws, W)
    ya, yb = max(y0, 0), min(y0 + hs, H)
    if xb <= xa or yb <= ya:
        return
    a = (spr[ya - y0:yb - y0, xa - x0:xb - x0] * moc)[..., None]
    ob[ya:yb, xa:xb] += kolor * a


# pył/iskry spod frezu
rg = np.random.default_rng(69)
NS = 230
TB = .5 + 4.1 * np.arange(NS) / NS
ORG = np.array([punkt_freza(TOT * float(prog(.5, 4.6, float(tb))))[0] for tb in TB])
_ang = rg.uniform(0, 2 * math.pi, NS)
_spd = rg.uniform(120, 430, NS)
VEL = np.c_[_spd * np.cos(_ang), _spd * np.sin(_ang) + 220]
ZYC = rg.uniform(.35, .85, NS)
KOLS = np.where(rg.random((NS, 1)) < .3,
                (K.K_BIALY * .8 + K.K_CZERWONY * .5)[None, :],
                np.array([.42, .36, .27], 'float32')[None, :]) * rg.uniform(1.1, 2.2, (NS, 1))
KOLS = KOLS.astype('float64')


def klatka(t, i):
    ob = BG.copy()
    pf = float(prog(4.4, 5.9, t))
    if pf > 0:                                   # inkrustacja kolorem marki
        ob = ob * (1 - KR[..., None] * pf) + kol * 1.22 * KR[..., None] * pf
    s = TOT * float(prog(.5, 4.6, t))
    gm = np.zeros((H, W), 'uint8')
    for _pl in sciezka_do(s):
        if len(_pl) > 1:
            cv2.polylines(gm, [_pl], False, 255, 10, cv2.LINE_AA)
    g = gm.astype('float32') / 255.
    gs = rozmyj(g, 1.6)
    moc_r = .68 * (1 - pf) + .38 * pf            # najsilniejszy rowek przed wypełnieniem
    ob = ob * (1 - gs[..., None] * moc_r) + np.array([.012, .012, .010], 'float32') * gs[..., None] * moc_r
    ge = np.clip(np.roll(gs, 2, axis=0) - gs, 0, None)
    ob += ge[..., None] * np.array([.10, .095, .075], 'float32') * (1 - .5 * pf)
    # pył spod frezu
    wiek = t - TB
    zywe = (wiek > 0) & (wiek < ZYC)
    if zywe.any():
        X = ORG[zywe, 0] + VEL[zywe, 0] * wiek[zywe]
        Y = ORG[zywe, 1] + VEL[zywe, 1] * wiek[zywe] + 360 * wiek[zywe] ** 2
        buf = np.zeros((H, W, 3), 'float32')
        pyl_gw(buf, X.astype('float64'), Y.astype('float64'),
               (KOLS[zywe] * (1 - wiek[zywe] / ZYC[zywe])[:, None]).astype('float64'))
        ob += buf
    # głowica frezu (poświata + punkt)
    if t > .45:
        (fx, fy), *_ = punkt_freza(s)
        fade = 1 - float(prog(4.6, 5.0, t))
        if fade > 0:
            puls = .8 + .25 * math.sin(t * 23)
            wklej_add(ob, GLOW_S, fx, fy, np.array([.95, .88, .68], 'float32') * 1.3, puls * fade)
            cv2.circle(ob, (int(fx), int(fy)), 6, (.16, .15, .12), -1, cv2.LINE_AA)
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .02 * float(prog(4.4, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .04 * math.sin(2 * math.pi * t / 6), 12 * math.sin(2 * math.pi * t / 6 + 1), cy=850)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('69-frez', klatka, SEK, 6.9, samo, 'frez')
