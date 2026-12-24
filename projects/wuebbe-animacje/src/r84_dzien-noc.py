"""84 Tag und Nacht: suwak z zębatką odsłania na zmianę pracę w dzień i w nocy, obie maszyny stoją w tym samym miejscu.
Zdjęcia: ../zdjecia/jcb-pole.jpg i ../zdjecia/noc.jpg (strona firmy). To dwa różne miejsca, nie para przed i po."""
from foto import *

SEK = 8.5
D = Scena('jcb-pole', 2.45, 372, 520, 540, 1655, 260, 130, 60, 560, lambda a: kolorki(a, 1.16, 1.04, .03, .80))
N = Scena('noc', 1.92, 460, 590, 540, 1625, 260, 20, 190, 740, lambda a: kolorki(a, 1.12, 1.02, -.02, .92))
L = Logo(800, 540, 470)
Z = Znak(L, .62, 95)
G = L.duze('ring', .3)
K = L.duze('kolo', .3)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
GORA = (1 - prog(700, 1000, yy))[..., None].astype('float32')     # przy logo linia przygasa
NACH = .16                                           # pochylenie krawędzi
YU = 1130                                            # wysokość uchwytu
UK = (xx + (yy - YU) * NACH)
WIN = winietaf(.36)
NIEB = (.62 + .38 * prog(250, 900, yy))[..., None].astype('float32')
PD, PN = Pyl(80, 84, (1., .95, .75), .12, 24, -8), Pyl(80, 85, (.7, .8, 1.), .12, 24, -8)
KL = [(0, 1330), (.35, 1330), (1.35, 250), (2.35, 830), (3.25, 420), (4.0, 540)]


def gdzie(t):
    """Pozycja krawędzi: płynne przejazdy między punktami."""
    for (a, x), (b, y) in zip(KL, KL[1:]):
        if t <= b:
            u = min(max((t - a) / (b - a), 0), 1)
            u = u * u * (3 - 2 * u)
            return x + (y - x) * u
    return KL[-1][1] + 34 * math.sin((t - KL[-1][0]) * 1.15) * min((t - KL[-1][0]) / 1.5, 1)


def sceny(t, z=1.):
    dx = 16 * math.sin(t * .6)
    d = D.rys(z, dx, 0, .02)
    n = N.rys(z, dx, 0, .02)
    for lx, ly, rr, mc in ((594, 222, 105, .8), (408, 277, 70, .6), (282, 262, 46, .5)):
        px, py = N.pkt(lx, ly, z, dx)
        n = n + (np.clip(blask(px, py, rr) - .012, 0, None) * mc * (1 + .04 * math.sin(t * 3 + lx)))[..., None] * np.array([1., .95, .82], 'float32')
    d, n = d * NIEB, n * NIEB
    return PD.rys(d.astype('float32').copy(), t), PN.rys(n.astype('float32').copy(), t)


def klatka(t, i):
    z = 1.10 - .10 * wyjscie(t, 0, 4) + .015 * plynnie(t, 4, SEK + 2)
    d, n = sceny(t, z)
    x = gdzie(t)
    v = (gdzie(t + .02) - gdzie(t - .02)) / .04
    k = np.clip((UK - x) / 1.4 + .5, 0, 1)[..., None]
    ob = d * (1 - k) + n * k
    # cień i jasna krawędź suwaka
    e = np.abs(UK - x)
    ob = ob * (1 - .35 * np.exp(-e / 26))[..., None]
    KR = 1 - .8 * plynnie(t, 4.2, 5.2) * GORA
    ob = ob * (1 - np.clip(5.2 - e, 0, 1)[..., None] * KR) + np.clip(5.2 - e, 0, 1)[..., None] * KR
    o = plynnie(t, 4.0, 5.0)                          # uchwyt odlatuje do logo
    ob = Z.przyciemnij(ob, plynnie(t, 3.9, 5.1))
    s0 = 320 / 1080
    s = s0 + (L.s - s0) * o
    hx, hy = x * (1 - o) + L.ox * o, YU * (1 - o) + L.oy * o - 160 * math.sin(math.pi * o)
    kat = (540 - gdzie(t)) * .42 * (1 - o) - 180 * (1 - o)
    r = G.rys(s, hx, hy, OS_X, OS_Y, kat)
    q = K.rys(s, hx, hy, OS_X, OS_Y)
    c = rozmyj(np.maximum(r[..., 3], q[..., 3]), 18)
    ob = ob * (1 - .55 * cv2.warpAffine(c, np.float32([[1, 0, 0], [0, 1, 12]]), (W, H))[..., None])
    a = wych(t, -.05, .3, 1.5)
    ob = naloz(naloz(ob, r), q)
    ob = Z.rys(ob, t, 4.25, ring=False, kolo=False, cien=False)
    return wyj(ob * WIN, i)


def tlo_(t, i):
    d, n = sceny(t, 1.02)
    x = 540 + 60 * math.sin(t * 1.05)
    k = np.clip((UK - x) / 90 + .5, 0, 1)[..., None]
    k = k * k * (3 - 2 * k)
    return wyj((d * (1 - k) + n * k) * WIN, i)


start('84-dzien-noc', klatka, SEK, 7.2, tlo_, 'dzien-i-noc')
