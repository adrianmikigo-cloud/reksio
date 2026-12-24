"""56 Particle assemble (szablon uniwersalny): tysiące punktów wiruje z pierścienia i osiada w znaku, każdy w swoim kolorze."""
from silnik import *

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
WIN = winieta(.55)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
GRID = np.zeros((H, W), 'float32')
GRID[::90, :] = .3
GRID[:, ::90] = .3
GRID = cv2.GaussianBlur(GRID, (0, 0), .7)
BG = ((.004 + .008 * (1 - yy / H))[..., None] * np.array([.7, .9, 1.3], 'float32')
      + GRID[..., None] * np.array([.015, .03, .055], 'float32'))
r = np.random.default_rng(56)
TGT = punkty_w(kr[..., 0], 4200, r, kraw=5., kr=1.5)
ix = np.clip(TGT[:, 0].astype(int), 0, W - 1)
iy = np.clip(TGT[:, 1].astype(int), 0, H - 1)
KPOL = kol[iy, ix] / np.maximum(kr[iy, ix], .35)
KPOL = np.clip(KPOL, .02, 1.6).astype('float64')
ang = r.uniform(0, 2 * math.pi, len(TGT))
rad = r.uniform(480, 980, len(TGT))
STA = np.c_[540 + rad * np.cos(ang), 850 + rad * np.sin(ang) * .85]
DELAY = np.clip(rad / 2600, 0, .85) + r.uniform(0, .25, len(TGT))


def polozenia(t):
    u = np.clip((t - .25 - DELAY) / 3.1, 0, 1)
    ue = 1 - (1 - u) ** 3
    a = (1 - ue) * 1.5
    vx, vy = STA[:, 0] - TGT[:, 0], STA[:, 1] - TGT[:, 1]
    ca, sa = np.cos(a), np.sin(a)
    rx, ry = vx * ca - vy * sa, vx * sa + vy * ca
    return TGT[:, 0] + rx * (1 - ue) + 0, TGT[:, 1] + ry * (1 - ue), ue


def klatka(t, i):
    ob = BG.copy()
    X, Y, ue = polozenia(t)
    buf = np.zeros((H, W, 3), 'float32')
    pyl_gw(buf, X, Y, KPOL * (.45 + .95 * ue)[:, None].repeat(1, 1) * 1.35)
    ob += buf + rozmyj(buf, 3) * .5
    pfin = float(prog(5.3, 6.5, t))
    if pfin > 0:
        ob = ob * (1 - kr * pfin) + kol * pfin * (1 + .25 * gasnie(t, 5.3, .45, .07))
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .05 * float(prog(5.3, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    a = 2 * math.pi * t / 6
    ca, sa = math.cos(a), math.sin(a)
    vx, vy = STA[:, 0] - 540, STA[:, 1] - 850
    X = 540 + vx * ca - vy * sa
    Y = 850 + vx * sa + vy * ca
    buf = np.zeros((H, W, 3), 'float32')
    pyl_gw(buf, X, Y, KPOL * .22)
    ob = kamera(BG + buf, 1.03, cy=900)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('56-particle-assemble', klatka, SEK, 6.9, samo, 'particles')
