"""44 Sito-druk: rakla przejeżdża po tkaninie i nakłada logo warstwa po warstwie jak na koszulce."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
M = maski(k, x, y)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
WIN = winieta(.45)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
FAB0 = .255 + .06 * szum(44, W, H, 26, 3) + .015 * np.sin(xx * .9) * np.sin(yy * .9)
FAB = FAB0[..., None] * np.array([.92, .93, .97], 'float32')
INK = (np.clip(M['BIA'], 0, 1)[..., None] * np.array([.72, .72, .74], 'float32')
       + np.clip(M['CZE'], 0, 1)[..., None] * np.array([.58, .006, .008], 'float32')
       + np.clip(M['CZA'], 0, 1)[..., None] * np.array([.012, .012, .014], 'float32')).astype('float32')
ALLM = np.clip(M['ALL'], 0, 1)
SHEEN = szum(45, W, H, 700, 3)


def klatka(t, i):
    e = float(wyjscie(t, 1.1, 4.3))
    yf = -140 + (H + 280) * e
    printed = prog(-35, 35, yf - yy)
    ob = FAB * (1 - ALLM[..., None] * printed[..., None] * .94) + INK * printed[..., None] * .96
    vis = float(prog(-60, 60, yf)) * float(1 - prog(H - 30, H + 140, yf))
    if vis > 0:
        blade = np.exp(-((yy - yf) / 40) ** 2) * vis
        handle = np.exp(-((yy - (yf - 78)) / 24) ** 2) * vis
        shine = np.exp(-((yy - yf) / 8) ** 2) * vis
        ob = ob * (1 - blade[..., None] * .85) + blade[..., None] * np.array([.09, .09, .10], 'float32')
        ob = ob * (1 - handle[..., None] * .8) + handle[..., None] * np.array([.45, .04, .04], 'float32')
        ob += (shine * .25)[..., None] * np.array([1., .97, .9], 'float32')
    ob += INK * (.30 * gasnie(t, 4.35, .5, .08)) * .5
    if t > 4.5:
        pos = -200 + 2500 * float(prog(4.5, 7.0, t))
        sheen = np.exp(-(((xx + yy) - pos) / 240) ** 2) * printed
        ob += INK * sheen[..., None] * .35
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .04 * float(prog(4.3, 7.5, t)), cy=850), 1.35, i)


def samo(t, i):
    pos = 300 + 2400 * ((t / 8) % 1)
    sheen = np.exp(-(((xx + yy) - pos) / 300) ** 2) * (.5 + .5 * SHEEN)
    ob = FAB * (1 + .18 * sheen[..., None])
    return ton(kamera(ob, 1.03 + .02 * math.sin(2 * math.pi * t / 6), cy=900) * WIN, 1.35, i)


if __name__ == '__main__':
    start('44-sito-druk', klatka, SEK, 6.9, samo, 'sito-druk')
