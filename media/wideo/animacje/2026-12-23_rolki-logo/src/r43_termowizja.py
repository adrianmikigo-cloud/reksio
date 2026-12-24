"""43 Termowizja: kamera termalna „ociepla” ciemną salę, logo żarzy się od środka i stygnie do kolorów klubu."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
M = maski(k, x, y)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
BG = tlo('tlo_sala-ciemna_9x16.jpg') * np.array([.30, .42, 1.05], 'float32') * .55
HEAT2 = np.zeros((H, W), 'float32')
for part, baza in ((M['CZA'], .34), (M['BIA'], .62), (M['CZE'], .52)):
    HEAT2 = np.maximum(HEAT2, np.clip(part, 0, 1) * (baza + .38 * np.clip(odl(part) / 30, 0, 1)))
HEAT = HEAT2.ravel()
stops = np.array([0., .3, .55, .78, 1.])
pal = np.array([[.015, .03, .28], [.38, .02, .48], [.78, .03, .08], [1.08, .44, .04], [1.12, .92, .52]], 'float32')
THERM = np.stack([np.interp(HEAT, stops, pal[:, c]) for c in range(3)], -1).reshape(H, W, 3).astype('float32')
GLOWK = rozmyj(kr[..., 0], 44)
RAD = np.hypot(xx - 540, yy - 850)


def klatka(t, i):
    pfin = float(prog(5.0, 6.2, t))
    reveal = prog(0, 1, (t - .7) * .55 - RAD / 1100)
    temp = reveal * (.62 + .38 * .5 * (1 + np.sin(2 * math.pi * t / 2.4 - RAD / 280)))
    ob = BG * (0.85 + .35 * temp * (1 - pfin))[..., None]
    ob += THERM * kr * (.16 + .95 * temp)[..., None] * (1 - pfin)
    ob += (THERM * (GLOWK * .5)[..., None]) * temp[..., None] * (1 - pfin) * .5
    if pfin > 0:
        ob = ob * (1 - kr * pfin) + kol * pfin * (1 + .30 * gasnie(t, 5.0, .45, .08))
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .04 * float(prog(5.0, 7, t)), cy=850), 1.35, i)


def samo(t, i):
    cx = 540 + 180 * math.sin(2 * math.pi * t / 6)
    cy = 850 + 140 * math.cos(2 * math.pi * t / 6)
    d = np.hypot(xx - cx, yy - cy)
    blob = prog(0, 1, 1 - d / 620) * (.7 + .3 * math.sin(2 * math.pi * t / 2))
    h = np.clip(blob, 0, 1).ravel()
    th = np.stack([np.interp(h, stops, pal[:, c]) for c in range(3)], -1).reshape(H, W, 3).astype('float32')
    ob = BG * .9 + th * blob[..., None] * .55
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('43-termowizja', klatka, SEK, 6.4, samo, 'termowizja')
