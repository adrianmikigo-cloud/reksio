"""108 Pyłek: ciepłe, podświetlone popołudnie — w powietrzu unoszą się drobiny pyłku,
słońce świeci w obiektyw, a na końcu w kadrze staje logo.
Zdjęcie: ../zdjecia/zniwa-dron.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('zniwa-dron')
P = np.clip(P, 0, 1) ** .96 * np.array([1.14, 1.00, .82], 'float32') + .008
P = P + cv2.GaussianBlur(P, (0, 0), 60) * .16
P[..., 0] += cv2.GaussianBlur(P[..., 0], (0, 0), 90) * .10

L = Logo(790, 540, 900)
CIEN = podklad(L, .50, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.48)
PY = Pyl(340, 108, (1., .90, .66), .16, 26, -8)      # gęsty pyłek
PY2 = Pyl(150, 1082, (1., .96, .84), .10, 46, -14)   # większe, rozmyte drobiny

YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')
SL = np.exp(-(((XX - 690) ** 2 + (YY - 300) ** 2) / (2 * 300. ** 2)))
SL = SL + np.exp(-(((XX - 690) ** 2 + (YY - 300) ** 2) / (2 * 90. ** 2))) * 1.4


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.03 + .06 * u, -12 + 26 * u, 8 - 18 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960).astype('float32')
    ob = ob + (SL * (.30 + .06 * math.sin(t * 1.3)))[..., None] * np.array([1., .86, .60], 'float32')
    if znak:
        q = wych(t, 5.0, 6.3)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.22 * min(q, 1)) * np.array([1., .94, .74], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    ob = widok(t, i)
    ob = PY2.rys(ob, t, .9)
    ob = PY.rys(ob, t, 1.)
    return wyj(ob, i)


def tlo_(t, i):
    ob = widok(t, i, False, 14 * math.sin(t * .45))
    ob = PY2.rys(ob, t, .7)
    return wyj(PY.rys(ob, t, .8), i)


start('108-pylek', klatka, SEK, 6.0, tlo_, 'pole-pylek')
