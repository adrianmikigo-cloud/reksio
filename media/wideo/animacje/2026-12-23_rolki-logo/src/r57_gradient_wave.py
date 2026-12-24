"""57 Gradient wave (szablon uniwersalny): żywa fala w kolorach marki z konfigu jako tło, logo trzyma kadr."""
from silnik import *

import konfig as K

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
WIN = winieta(.45)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
PH = (xx * .008 + yy * .004 + 1.2 * np.sin(yy * .006)).astype('float32')
STOPS = np.array([0., .38, .5, .62, 1.])
PAL = np.stack(K.KOLORY_WIDMA).astype('float64')   # ciemny -> marka -> jasny -> marka -> ciemny


def fala(t):
    u = .5 + .5 * np.sin(PH - 1.0472 * t)
    uf = u.ravel()
    col = np.stack([np.interp(uf, STOPS, PAL[:, c]) for c in range(3)], -1).reshape(H, W, 3).astype('float32')
    return col * (.62 + .55 * u)[..., None]


def klatka(t, i):
    ob = fala(t)
    p = float(prog(1.1, 2.9, t))
    if p > 0:
        ob = ob * (1 - kr * p) + kol * p * (1 + .10 * math.sin(2 * math.pi * t / 6))
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .012 * math.sin(2 * math.pi * t / 6), cy=850), 1.35, i)


def samo(t, i):
    return ton(fala(t) * WIN, 1.35, i)


if __name__ == '__main__':
    start('57-gradient-wave', klatka, SEK, 6.9, samo, 'gradient-wave')
