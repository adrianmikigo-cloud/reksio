"""107 Woda: mokry asfalt po deszczu. Kałuża rozlewa się od dołu i odbija maszynę,
na szybie zostają małe krople, a w odbiciu staje logo.
Zdjęcie: ../zdjecia/transport.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401
from krople import Krople

SEK = 9.0
P = plakat('transport')
P = np.clip(P, 0, 1) ** 1.10 * np.array([.94, .99, 1.06], 'float32') + .006
P = P + cv2.GaussianBlur(P, (0, 0), 40) * .12

L = Logo(780, 540, 860)
CIEN = podklad(L, .48, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.50)
KR = Krople(ziarno=1071, mikro=260, male=48, duze=6, od_y=0.)
r = np.random.default_rng(107)
FA = cv2.GaussianBlur(r.normal(0, 1, (H // 14, W // 14)).astype('float32'), (0, 0), 4)
FA = cv2.resize(FA, (W, H)) * 1.4
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .06 * u, -14 + 30 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960).astype('float32')
    # kałuża: poziom wody podnosi się od dołu, faluje i odbija kadr
    lw = 2060 - 560 * plynnie(t, .3, 5.4)
    fala = 12 * np.sin(XX / 90. + t * 2.1) + 8 * np.sin(XX / 37. - t * 3.4) + FA * 6
    gr = YY - (lw + fala)
    ka = np.clip((gr + 40) / 90, 0, 1)                      # 0 nad wodą, 1 w wodzie
    ka = ka * ka * (3 - 2 * ka)
    # odbicie: kadr odwrócony pionowo i przesunięty tak, że linia wody jest osią odbicia
    d = 2 * float(lw) - H + 1
    fl = np.ascontiguousarray(ob[::-1])
    odb = cv2.warpAffine(fl, np.float32([[1, 0, 0], [0, 1, d]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    odb = cv2.GaussianBlur(odb, (0, 0), 1.8) * .58 + np.array([.02, .03, .05], 'float32')
    ob = ob * (1 - ka[..., None]) + odb * ka[..., None]
    # jasna linia wody
    ob = ob + (np.exp(-((gr / 16) ** 2)) * .22)[..., None] * np.array([.86, .92, 1., ], 'float32')
    if znak:
        q = wych(t, 4.6, 5.9)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(q, 1)) * np.array([.92, 1., .84], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    ob = widok(t, i)
    ob = KR.rys(ob, t, 1 - .55 * plynnie(t, 4., 8.5))
    return wyj(ob, i)


def tlo_(t, i):
    ob = widok(t, i, False, 14 * math.sin(t * .45))
    return wyj(KR.rys(ob, t, .8), i)


start('107-woda', klatka, SEK, 6.0, tlo_, 'droga-kaluza')
