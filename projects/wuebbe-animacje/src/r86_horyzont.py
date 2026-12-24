"""86 Za horyzontem: litery WÜBBE wstają zza ciągnika jak słońce i odlatują w górę, gdzie składa się całe logo.
Zdjęcie: ../zdjecia/deere.jpg (John Deere 7530 z przyczepą, strona firmy)."""
from foto import *

SEK = 8.0
GOR, DOL = 90, 150                                  # dołożone niebo i ziemia
SKN = 2.95                                           # niebo jest dalej: osobna, większa skala
SK, SX, KY = 1.93, 545, 1610                         # skala, środek ciągnika, linia kół
a, m = foto('deere'), maskaz('deere')
hh = a.shape[0] / FZ

# niebo bez ciągnika
yy = np.arange(a.shape[0], dtype='float32')[:, None] / FZ
jas = a @ np.array([.21, .72, .07], 'float32')
ziemia = np.clip((yy - 361) / 3, 0, 1) * np.ones_like(jas)
drzewa = np.clip((yy - 334) / 6, 0, 1) * np.clip((.115 - cv2.GaussianBlur(jas, (0, 0), 1.2)) / .06, 0, 1)
przod = np.maximum(np.maximum(ziemia, drzewa), m)
N = zalataj(a, np.maximum(np.maximum(m, (yy > 332).astype('float32')), 0), 6)
g = np.linspace(0, 1, N.shape[0], dtype='float32')[:, None, None]
N = kolorki(N, 1.25, 1.75, .10) * (.20 + .07 * np.clip(yy[..., None] / 330, 0, 1) ** 2)
N = rozszerz(N, GOR, 0, 200)
Na = np.ones(N.shape[:2], 'float32')
NIEBO = Warstwa(cv2.GaussianBlur(N, (0, 0), 1.2), Na, FZ, 0, -GOR)

P = kolorki(a, 1.14, 1.02, .04, .66)
P = P * (1 - .30 * np.clip((yy[..., None] - 470) / 200, 0, 1) * (1 - m[..., None]))
PR_ = rozszerz(np.dstack([P, przod]), 0, DOL, None, 575)
PR_[..., :3] *= (1 - .55 * np.clip((np.arange(PR_.shape[0]) / FZ - 560) / 240, 0, 1))[:, None, None]
PRZOD = Warstwa(PR_[..., :3], PR_[..., 3], FZ, 0, 0)

L = Logo(800, 540, 520)
LIT = {n: L.duze(n, .62) for n in ('W', 'U', 'B1', 'B2', 'E')}
RING, KOLO, POD, GM = L.cz('ring'), L.cz('kolo'), L.cz('podpis'), L.cz('gmbh')
CIEN = podklad(L, .55, 80)
WIN = winietaf(.38, .52)
KURZ = Pyl(120, 86, (1., .84, .55), .16, 22, -10)
LAMPY = [(705, 337, 80, .9), (496, 206, 46, .7), (541, 213, 40, .6), (484, 268, 40, .5)]


def kam(t):
    z = 1 + .95 * (1 - wyjscie(t, -.15, 1.9)) + .035 * plynnie(t, 2.2, SEK + 1.5)
    return z, 26 * math.sin((t - 2) * .55)


def warstwy(t, i, znak=True):
    z, dx = kam(t)
    # punkt zaczepienia: koło przednie na starcie, potem całość
    kx, ky = 560, 440
    q = 1 - wyjscie(t, -.15, 1.9)
    X, Y = 540 + (kx - SX) * SK, KY + (ky - 550) * SK
    X, Y = X + (540 - X) * q * .9, Y + (930 - Y) * q * .75
    ob = NIEBO.rys(SKN * (1 + (z - 1) * .3), 540 + dx * .25, KY + (363 - 550) * SK * (1 + (z - 1) * .35) + (Y - KY - (ky - 550) * SK) * .6, 755, 361)[..., :3]
    slon = .20 * plynnie(t, .8, 3.2)
    ob = ob + BLS * (slon * (1 + .06 * math.sin(t * 1.7))) * np.array([1., .52, .16], 'float32')
    if znak:
        ob = ob * (1 - CIEN * plynnie(t, 3.2, 4.6))
        for j, (n, w) in enumerate(LIT.items()):
            u = wych(t, .75 + j * .13, 1.75 + j * .13, 1.2)
            v = plynnie(t, 2.9 + j * .05, 4.25 + j * .05)
            if u <= 0:
                continue
            s0, s1 = 1010 / 2290, L.s
            s = s0 + (s1 - s0) * v
            y0 = 1062 + 420 * (1 - u) + 30 * (1 - min(t / 3, 1))
            cy = y0 * (1 - v) + L.y(1686) * v
            cx = 540 + dx * .5 * (1 - v)
            r = w.rys(s, cx + 0, cy, 1145, 1686)
            c = ob * (1 - .5 * rozmyj(r[..., 3], 16)[..., None] * (1 - .4 * v))
            ob = naloz(c, r)
    f = PRZOD.rys(SK * z, X + dx, Y, kx, ky)
    ob = naloz(ob, f)
    for (lx, ly, r, moc), t0 in zip(LAMPY, (2.15, 2.4, 2.5, 0)):
        k = moc * wyjscie(t, t0, t0 + .25)
        if k > 0:
            px, py = X + dx + (lx - kx) * SK * z, Y + (ly - ky) * SK * z
            R = int(r * 4 * z)
            x0, y0, x1, y1 = max(0, int(px - R)), max(0, int(py - R)), min(W, int(px + R)), min(H, int(py + R))
            if x1 > x0 and y1 > y0:
                b = blask(px - x0, py - y0, r * z, x1 - x0, y1 - y0)
                b = np.clip(b - .012, 0, None)
                ob[y0:y1, x0:x1] += (b * k)[..., None] * np.array([1., .93, .72], 'float32')
    return ob


BLS = blask(930, 1225, 560)[..., None]


def klatka(t, i):
    ob = warstwy(t, i)
    p = wych(t, 4.0, 4.9, 1.3)
    if p > 0:
        o = min(max(p, 0), 1)
        kat = -150 * (1 - wyjscie(t, 4.0, 5.6))
        ob = naloz(ob, obroc(RING, kat, L.ox, L.oy, max(p, .02)), min(o * 1.5, 1))
        ob = naloz(ob, obroc(KOLO, 0, L.ox, L.oy, max(p, .02)), min(o * 1.5, 1))
        ob = naloz(ob, GM, plynnie(t, 4.3, 4.9))
        ob = naloz(ob, POD, plynnie(t, 4.6, 5.3))
    ob = KURZ.rys(ob.astype('float32').copy(), t)
    return wyj(ob * WIN, i)


def tlo_(t, i):
    return wyj(KURZ.rys(warstwy(t + 3, i, False).astype('float32').copy(), t) * WIN, i)


start('86-horyzont', klatka, SEK, 6.8, tlo_, 'traktor-zachod')
