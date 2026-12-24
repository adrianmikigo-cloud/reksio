"""89 Zrębki: rębak Albach wydmuchuje tysiące zrębków, które w powietrzu układają się w logo.
Zdjęcie: ../zdjecia/albach.jpg (strona firmy)."""
from foto import *

SEK = 8.5
SK = 1.43
a = kolorki(foto('albach'), 1.2, 1.05, .0, .86)
m = maskaz('albach')
yy = np.arange(a.shape[0], dtype='float32')[:, None] / FZ
xx = np.arange(a.shape[1], dtype='float32')[None] / FZ
# niebo osobno (większa skala), hale i plac jako pierwszy plan
dach = np.interp(xx[0], [0, 60, 75, 100, 230, 250, 420, 440, 600, 640, 760, 1030], [445, 430, 392, 425, 440, 374, 357, 360, 300, 292, 290, 306]).astype('float32')
przod = np.maximum(np.clip((yy - dach[None]) / 1.6 + .5, 0, 1), m)
N = zalataj(a, np.maximum(m, np.clip(yy - dach[None] + 6, 0, 1)), 5)
N = N[:round(420 * FZ)]
N = kolorki(N, 1.25, 1.15, -.04) * np.array([.42, .50, .60], 'float32') * .92
N = cv2.GaussianBlur(N, (0, 0), 1.5)
N = cv2.resize(N, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
NI = Warstwa(N, np.ones(N.shape[:2], 'float32'), FZ / 2, brzeg=False)
DOL = 260
P = rozszerz(np.dstack([a, przod]), 0, DOL, None, 640)
P[..., :3] *= (1 - .55 * np.clip((np.arange(P.shape[0]) / FZ - 640) / 380, 0, 1))[:, None, None]
PR_ = Warstwa(P[..., :3], P[..., 3], FZ)
del a, N, P, przod

SX, SY, Y = 640, 640, 1530
L = Logo(860, 540, 500)
Z = Znak(L, .30)
C = L.cz('wszystko')
r = np.random.default_rng(89)

# cele zrębków: gęsto w całym znaku
al = C[..., 3]
ys, xs = np.nonzero(al > .5)
n = 15000
w = r.choice(len(ys), n, replace=False)
TX, TY = xs[w].astype('float64') + r.uniform(-.5, .5, n), ys[w].astype('float64') + r.uniform(-.5, .5, n)
zi = C[ys[w], xs[w], 1] / np.maximum(al[ys[w], xs[w]], .1)
ziel = (C[ys[w], xs[w], 0] < .6)
odl_ = cv2.distanceTransform((al > .5).astype('uint8'), cv2.DIST_L2, 5)[ys[w], xs[w]]
DL = np.clip(odl_ * 1.7, 3.2, 15) * r.uniform(.8, 1.15, n)
SZ = np.clip(DL * r.uniform(.4, .62, n), 2.2, 9)
KOL = DREWNO[r.integers(0, len(DREWNO), n)] * r.uniform(.75, 1.15, (n, 1)).astype('float32')
CEL = np.where(ziel[:, None], ZIEL, np.array([1, 1, 1], 'float32'))
K0, VK = r.uniform(0, 6.28, n), r.uniform(-11, 11, n)
F, VF = r.uniform(0, 6.28, n), r.uniform(5, 15, n)
K1 = np.arctan2(TY - L.oy, TX - L.ox) + 1.57 + r.normal(0, .35, n)   # w znaku układają się po okręgu
K1 = np.where(TY > L.y(1230), r.normal(0, .5, n), K1)
# kolejność: od dołu do góry i od lewej, z losowym rozrzutem
T0 = .25 + 2.7 * np.clip(.75 * (1 - (TY - TY.min()) / np.ptp(TY)) + .25 * (TX / W) + r.normal(0, .07, n), 0, 1)
CZ = r.uniform(.85, 1.25, n)
AX, AY = r.normal(0, 130, n), r.uniform(-330, -120, n)
# luźne zrębki, które nie trafiają do znaku i spadają
nl = 2600
tl = r.uniform(.05, 3.9, nl)
kat = math.radians(-157) + r.normal(0, .17, nl)
v = r.uniform(300, 1500, nl)


def kam(t):
    z = 1 + .42 * (1 - wyjscie(t, .1, 2.2)) + .02 * plynnie(t, 3, SEK + 2)
    q = 1 - wyjscie(t, .1, 2.2)
    return z, 250 * q, -90 * q


def wylot(t):
    z, dx, dy = kam(t)
    return 540 + dx + (268 - SX) * SK * z, Y + dy + (158 - SY) * SK * z


OX, OY = 540 + (268 - SX) * SK, Y + (158 - SY) * SK
LU = Wiory(tl, np.full(nl, OX) + r.normal(0, 8, nl), np.full(nl, OY) + r.normal(0, 8, nl), np.cos(kat) * v, np.sin(kat) * v, 90, graw=1500, opor=.8, rozm=(5, 18), zycie=2.6)
PY = Pyl(120, 89, (1., .86, .6), .13, -34, -12)
WIN = winietaf(.36)
CH = np.float32([[.25, 0, 0], [0, .25, 0]])


def widok(t):
    z, dx, dy = kam(t)
    ob = NI.rys(3.35 * (1 + (z - 1) * .4), 540 + dx * .5 - 9 * t, 1135 + dy, 470, 372, odbij=True)[..., :3]
    return ob, PR_.rys(SK * z, 540 + dx, Y + dy, SX, SY)


def klatka(t, i):
    ob, f = widok(t)
    ob = Z.przyciemnij(ob, plynnie(t, .8, 3.))
    ob = naloz(ob, f).astype('float32').copy()
    wx, wy = wylot(t)
    # strumień pyłu z komina
    s = np.clip(min(t / .25, (4.1 - t) / .5), 0, 1)
    if s > 0:
        b = 0
        for j in range(5):
            q = ((t * 1.5 + j / 5) % 1)
            b = b + blask(wx - 60 - 330 * q, wy - 40 - 90 * q + 130 * q * q, 60 + 190 * q) * math.sin(math.pi * min(q + .15, 1)) * .10
        ob = ob * (1 - np.clip(b * s, 0, .8)[..., None]) + np.clip(b * s, 0, .8)[..., None] * np.array([.62, .47, .27], 'float32')
        ob = ob.astype('float32')
    d = plynnie(t, 4.5, 5.5)
    if d < 1:
        u = np.clip((t - T0) / CZ, 0, 1)
        e = 1 - (1 - u) ** 2.6
        mx, my = (OX + TX) / 2 + AX - 90, np.minimum(OY, TY) + AY * .6
        sx, sy = wx + r0x * (1 - u), wy + r0y * (1 - u)
        X = (1 - e) ** 2 * sx + 2 * e * (1 - e) * mx + e * e * TX
        Y_ = (1 - e) ** 2 * sy + 2 * e * (1 - e) * my + e * e * TY
        g = (1 - e) ** 1.5
        k = K1 + (K0 + VK * (t - T0)) * g
        ff = np.abs(np.cos(F + VF * (t - T0))) * g + (1 - g)
        c = KOL * (.62 + .5 * ff[:, None])
        p = plynnie(t, 3.7, 4.9)
        c = c * (1 - p) + CEL * p
        ok = u > 0
        roz = 1 + .5 * g
        wiory_rys(ob, X[ok], Y_[ok], k[ok], (DL * roz)[ok], (SZ * roz * (.3 + .7 * ff))[ok], c[ok].astype('float64'), np.full(ok.sum(), 1 - d))
    if d > 0:
        ob = naloz(ob, C, d)
    ob = LU.rys(ob.astype('float32').copy(), t, .95)
    ob = PY.rys(ob, t, .5 + .5 * s)
    return wyj(ob * WIN, i)


r0x, r0y = r.normal(0, 9, n), r.normal(0, 9, n)


def tlo_(t, i):
    ob, f = widok(t + 3)
    ob = naloz(ob, f).astype('float32').copy()
    return wyj(PY.rys(ob, t) * WIN, i)


start('89-zrebki', klatka, SEK, 7.0, tlo_, 'rebak-niebo')
