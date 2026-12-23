"""30 Domino: tysiące kostek przewracają się falą w stronę widza, kamera wznosi się i z góry widać logo."""
from silnik import *
from numba import njit

SEK = 7.5
SS = 2
k, x, y = polozenie()
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k * SS, x * SS, y * SS, 1, W * SS, H * SS)
r = np.random.default_rng(30)
KOS = np.array([.80, .73, .60], 'float32')         # kość słoniowa
GRA = np.array([.0145, .0135, .0155], 'float32')   # czarny spód kostek
TEX = (GRA * (1 - kr) + kol * kr).astype('float32')
CZT = np.ones((8, 8, 3), 'float32') * np.array([.60, .018, .020], 'float32')

# lica kostek: kreska i oczka
LIC = np.ones((7, 128, 64), 'float32')
ukl = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}
for j in range(7):
    m = np.zeros((128, 64), 'uint8')
    cv2.line(m, (8, 64), (56, 64), 255, 3, cv2.LINE_AA)
    for cy_, n in ((32, j), (96, (j * 3 + 2) % 7)):
        for a, b in ukl[n]:
            cv2.circle(m, (32 + 16 * a, cy_ + 16 * b), 6, 255, -1, cv2.LINE_AA)
    LIC[j] = 1 - .93 * m.astype('float32') / 255

# ---- pole kostek
PX, PY, SZ, DL, GR = 30., 26., 26.5, 52., 7.
KX = np.arange(-7, 43) * PX + 15
KY = np.arange(-34, 79) * PY
GX, GY = [a.ravel() for a in np.meshgrid(KX, KY)]
N = len(GX)
PSF = math.pi / 2 - math.asin(GR / PY)             # końcowe pochylenie: kostka leży na następnej
KTO = r.integers(0, 7, N).astype('int32')
JAS = (1 + r.normal(0, .035, N)).astype('float32')
SKR = r.normal(0, .012, N)                         # kostki nie stoją idealnie równo
CZAS = -.55 + (GY - GY.min()) / PY * .0335 + .00050 * np.abs(GX - 540) + r.normal(0, .004, N)


def pochyl(t, czas=CZAS):
    u = (t - czas) / .27
    p = np.where(u < 1, np.clip(u, 0, 1) ** 2.1, 1 - .055 * np.exp(-np.clip(u - 1, 0, 50) * 2.6) * np.abs(np.sin(np.clip(u - 1, 0, 50) * 5.)))
    return p * PSF


def rogi(ps, skr=1.):
    """Osiem narożników każdej kostki: [N, 8, 3], kolejność: dół/góra (a), przód/tył (b), lewo/prawo."""
    s, c = np.sin(ps), np.cos(ps)
    P = np.empty((N, 8, 3))
    j = 0
    for a in (0, DL):
        for b in (0, GR):
            for e in (-.5, .5):
                P[:, j, 0] = GX + e * SZ * (1 - 0 * a)
                P[:, j, 1] = GY + GR / 2 + a * s - b * c + e * SZ * SKR * skr
                P[:, j, 2] = a * c + b * s
                j += 1
    return P


def kamera3(t_, el_, d, f, bok=0.):
    """Kamera patrząca na punkt t_, elewacja el_ (90° = z góry). Zwraca oko i macierz obrotu."""
    c, s = math.cos(el_), math.sin(el_)
    oko = np.array([t_[0] + bok, t_[1] + d * c, t_[2] + d * s])
    pz = np.array(t_, float) - oko
    pz /= np.linalg.norm(pz)
    gora = np.array([0., -s, c])
    px = np.cross(pz, gora)
    px /= np.linalg.norm(px)
    py = np.cross(pz, px)
    return oko, np.array([px, py, pz]), f


def rzut(P, K):
    oko, R, f = K
    Q = (P - oko) @ R.T
    z = np.maximum(Q[..., 2], 5.)
    return Q[..., 0] / z * f + W / 2, Q[..., 1] / z * f + H / 2, z


REF = kamera3((540, 960, 14), math.pi / 2 - 1e-4, 2600, 2600.)
ux, uy, _ = rzut(rogi(np.full(N, PSF), 1.), REF)
UV = np.stack([ux, uy], -1) * SS                   # gdzie na obrazie leży każdy narożnik po przewróceniu

# ściany: narożniki (indeksy), rodzaj 0 = grzbiet z obrazem, 1 = lico z oczkami, 2 = krawędź
SC = [((2, 3, 7, 6), 0), ((0, 1, 5, 4), 1), ((4, 5, 7, 6), 2), ((0, 2, 6, 4), 3), ((1, 3, 7, 5), 4)]


@njit(fastmath=True, cache=True)
def rysuj(ob, zb, X, Y, Z, A, rodz, sw, jas, kto, przed, tex, lic, kos, pul, lx, ly, mgla):
    """Trójkąty z buforem głębi. A: atrybuty wierzchołków (u, v, świat x, świat y, wysokość 0..1)."""
    h, w = zb.shape
    th, tw = tex.shape[:2]
    for n in range(X.shape[0]):
        for tr in range(2):
            a, b, c = 0, 1 + tr, 2 + tr
            x0, y0, x1, y1, x2, y2 = X[n, a], Y[n, a], X[n, b], Y[n, b], X[n, c], Y[n, c]
            ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(ar) < 1e-6:
                continue
            xa, xb = max(0, int(math.ceil(min(x0, x1, x2) - .5))), min(w - 1, int(max(x0, x1, x2) - .5))
            ya, yb = max(0, int(math.ceil(min(y0, y1, y2) - .5))), min(h - 1, int(max(y0, y1, y2) - .5))
            if xb < xa or yb < ya:
                continue
            i0, i1, i2 = 1 / Z[n, a], 1 / Z[n, b], 1 / Z[n, c]
            rd = rodz[n]
            for j in range(ya, yb + 1):
                py = j + .5
                for i in range(xa, xb + 1):
                    px = i + .5
                    w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / ar
                    w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / ar
                    w0 = 1 - w1 - w2
                    if w0 < 0 or w1 < 0 or w2 < 0:
                        continue
                    iz = w0 * i0 + w1 * i1 + w2 * i2
                    if iz <= zb[j, i]:
                        continue
                    zb[j, i] = iz
                    q0, q1, q2 = w0 * i0 / iz, w1 * i1 / iz, w2 * i2 / iz
                    X_ = q0 * A[n, a, 2] + q1 * A[n, b, 2] + q2 * A[n, c, 2]
                    Y_ = q0 * A[n, a, 3] + q1 * A[n, b, 3] + q2 * A[n, c, 3]
                    s = q0 * A[n, a, 4] + q1 * A[n, b, 4] + q2 * A[n, c, 4]
                    r2 = ((X_ - lx) ** 2 + (Y_ - ly) ** 2) / (820. * 820.)
                    pl = pul + (1 - pul) * (.05 + 1.05 * math.exp(-r2))
                    pl *= math.exp(-max(1 / iz - 900., 0) * mgla)
                    g = sw[n] * jas[n] * pl
                    if rd == 0:
                        u = q0 * A[n, a, 0] + q1 * A[n, b, 0] + q2 * A[n, c, 0]
                        v = q0 * A[n, a, 1] + q1 * A[n, b, 1] + q2 * A[n, c, 1]
                        ui, vi = min(max(int(u), 0), tw - 1), min(max(int(v), 0), th - 1)
                        # cień kostki leżącej wyżej i jaśniejsza krawędź
                        o = 1 - .62 * przed[n] * math.exp(-max(s - .50, 0) / .075)
                        e = .030 * max(0., (s - .955) / .045) * sw[n] * pl
                        for c_ in range(3):
                            ob[j, i, c_] = tex[vi, ui, c_] * g * o + e
                    elif rd == 1:
                        u = q0 * A[n, a, 0] + q1 * A[n, b, 0] + q2 * A[n, c, 0]
                        l = lic[kto[n], min(127, max(0, int((1 - s) * 128))), min(63, max(0, int(u * 64)))]
                        o = .22 + .78 * min(1., s * 1.25) ** 1.2
                        for c_ in range(3):
                            ob[j, i, c_] = kos[c_] * l * g * o
                    elif rd == 9:
                        for c_ in range(3):
                            ob[j, i, c_] = (.020 + .010 * c_ * .2) * pl
                    else:
                        o = .35 + .65 * s if rd > 2 else 1.
                        for c_ in range(3):
                            ob[j, i, c_] = kos[c_] * g * o


L1 = np.array([-.30, -.38, .875])
L2 = np.array([.15, .80, .58])


def scena(ps, K, tex, uv, pul, lx, ly, mgla=.00055):
    P = rogi(ps)
    X, Y, Z = rzut(P, K)
    X, Y = X * SS, Y * SS
    s, c = np.sin(ps), np.cos(ps)
    B = np.c_[np.zeros(N), -c, s]
    U = np.c_[np.zeros(N), s, c]
    ref = np.clip(np.array([0, -math.cos(PSF), math.sin(PSF)]) @ L1, 0, 1)
    oko = K[0]
    ob, zb = np.zeros((H * SS, W * SS, 3), 'float32'), np.full((H * SS, W * SS), 1e-9, 'float64')
    # podłoga
    f = np.array([[[-2600, -2400, 0], [3700, -2400, 0], [3700, 2500, 0], [-2600, 2500, 0]]], float)
    fx, fy, fz = rzut(f, K)
    A = np.zeros((1, 4, 5))
    A[0, :, 2:4] = f[0, :, :2]
    if fz.min() > 6:
        rysuj(ob, zb, fx * SS, fy * SS, fz, A, np.array([9]), np.ones(1), np.ones(1), np.zeros(1, 'int32'), np.zeros(1), tex, LIC, KOS, pul, lx, ly, mgla)
        zb[:] = np.minimum(zb, zb * .98)
    wys = np.array([0, 0, 0, 0, 1, 1, 1, 1.])
    prz = np.clip(np.r_[np.zeros(len(KX)), ps[:-len(KX)]] / PSF, 0, 1) ** 4
    kon = P.mean(1)
    for ix, rd in SC:
        ix = list(ix)
        if rd == 0:
            n, sw = B, .16 + .84 * np.clip(B @ L1, 0, 1) / ref
        elif rd == 1:
            n, sw = -B, .10 + .62 * np.clip(-B @ L2, 0, 1)
        elif rd == 2:
            n, sw = U, .10 + .95 * np.clip(U @ L1, 0, 1)
        else:
            n = np.tile([-1. if rd == 3 else 1., 0, 0], (N, 1))
            sw = np.full(N, .30 if rd == 3 else .16)
        wid = ((oko - P[:, ix].mean(1)) * n).sum(1) > 0
        w = np.nonzero(wid & (X[:, ix].max(1) > 0) & (X[:, ix].min(1) < W * SS) & (Y[:, ix].max(1) > 0) & (Y[:, ix].min(1) < H * SS) & (Z.min(1) > 40))[0]
        if not len(w):
            continue
        A = np.zeros((len(w), 4, 5))
        if rd == 0:
            A[..., :2] = uv[w][:, ix]
        elif rd == 1:
            A[..., 0] = np.array([0, 1, 1, 0.])
        A[..., 2:4] = P[w][:, ix, :2]
        A[..., 4] = wys[ix]
        rysuj(ob, zb, X[w][:, ix], Y[w][:, ix], Z[w][:, ix], A, np.full(len(w), rd), sw[w], JAS[w].astype(float), KTO[w], prz[w], tex, LIC, KOS, pul, lx, ly, mgla)
    return cv2.resize(ob, (W, H), interpolation=cv2.INTER_AREA)


def plynnie(a, b, t):
    q = min(max((t - a) / (b - a), 0), 1)
    return q * q * q * (q * (6 * q - 15) + 10)


KUR = np.c_[r.uniform(0, W, 90), r.uniform(0, H, 90), r.normal(0, 12, 90), r.uniform(-22, 4, 90), r.gamma(2, .5, 90) + .7, r.uniform(0, 6.28, 90)]


def klatka(t, i):
    q = plynnie(.25, 4.15, t)
    el_ = math.radians(31 + (89.99 - 31) * q)
    d = 860 + (2600 - 860) * q
    f = (1500 + (2600 - 1500) * q) * (1 + .030 * plynnie(4.0, 7.6, t))
    cel = (540 + 150 * math.sin(math.pi * q) * (1 - q), 1010 - 50 * q - 0 * t, 14)
    K = kamera3(cel, el_, d, f, 260 * (1 - q) * math.cos(.5 * t))
    pul = float(plynnie(3.0, 4.4, t))
    ob = scena(pochyl(t), K, TEX, UV, pul, 540, 850 - 250 * (1 - q), .00050 * (1 - q))
    # przelot światła po gotowym obrazie
    if t > 4.5:
        yy, xx = np.mgrid[0:H, 0:W].astype('float32')
        u = (xx * .8 + yy * .6 - (-300 + 2700 * plynnie(4.5, 6.3, t))) / 120
        ob = ob * (1 + .55 * np.exp(-u ** 2))[..., None] + (np.exp(-u ** 2) * .012)[..., None]
    b = np.zeros((H, W, 3), 'float32')
    punkty(b, (KUR[:, 0] + KUR[:, 2] * t) % W, (KUR[:, 1] + KUR[:, 3] * t) % H, (.045 + .035 * np.sin(1.4 * t + KUR[:, 5]))[:, None] * np.array([1., .93, .82]), KUR[:, 4])
    ob = ob + b + .08 * rozmyj(np.clip(ob - .55, 0, 4), 14)
    ob = ob * winieta(.42)
    trz = 5 * math.exp(-max(t - 3.75, 0) / .15) * (t > 3.75) if t < 4.4 else 0
    if trz > .2:
        ob = kamera(ob, 1.006, trz * math.sin(70 * t), trz * math.cos(61 * t))
    return ton(ob, 1.35, i)


FAZA = (GY - GY.min()) / 1050. + .00055 * np.abs(GX - 540)


def samo(t, i):
    """Pętla: czerwone fale przebiegają po polu kostek co trzy sekundy."""
    u = (t / 3. - FAZA * .62) % 1
    p = np.where(u < .16, (u / .16) ** 2, np.where(u < .42, 1, np.clip(1 - (u - .42) / .30, 0, 1)))
    p = p * p * (3 - 2 * p)
    K = kamera3((540, 930, 14), math.radians(52), 1500, 1680.)
    ob = scena(p * PSF, K, CZT, UV * 0, .25, 540, 850, .00030)
    return ton((ob + .06 * rozmyj(np.clip(ob - .5, 0, 4), 14)) * winieta(.5), 1.35, i)


if __name__ == '__main__':
    print(N, 'kostek')
    start('30-domino', klatka, SEK, 6.8, samo, 'domino')
