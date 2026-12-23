"""27 Lawa: szczeliny w bazalcie wypełniają się lawą, dopływają do znaku i zalewają logo."""
from silnik import *
from numba import njit
import heapq

SEK = 8.0
k, x, y = polozenie()
M = maski(k, x, y)
baz = tlo('tlo_bazalt_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(27)
lum = baz.mean(-1)
g1 = cv2.GaussianBlur(np.sqrt(lum), (0, 0), 7)
g2 = cv2.GaussianBlur(np.sqrt(lum), (0, 0), 60)
wzg = g1 / (g2 + .01)
SZC = (1 - prog(.52, .80, wzg)).astype('float32')
lab, n_, st, _ = cv2.connectedComponentsWithStats((SZC > .5).astype('uint8'))[1], *cv2.connectedComponentsWithStats((SZC > .5).astype('uint8'))[0:1], cv2.connectedComponentsWithStats((SZC > .5).astype('uint8'))[2], 0
duze = np.zeros(n_, 'float32')
duze[1:] = st[1:, 4] > 2200                        # tylko szczeliny, bez drobnych porów
SZC = SZC * cv2.GaussianBlur(cv2.dilate(duze[lab], np.ones((9, 9))), (0, 0), 3)
ZN = np.clip(M['ALL'], 0, 1).astype('float32')
SZC = SZC * (1 - cv2.GaussianBlur(cv2.dilate(ZN, np.ones((5, 5))), (0, 0), 2))
CZ = np.maximum(M['ring'] * (1 - M['obwodka']), np.maximum(M['reksio'], M['piesci-czerwone'] * (1 - M['reksio']))).astype('float32')
BI = np.maximum(np.maximum(M['rama'] * (1 - M['tarcza']), M['fight-team']), M['piesci-biale']) * (1 - M['reksio'])
BI = np.clip(BI * (1 - CZ), 0, 1).astype('float32')
TA = np.clip(M['tarcza'] * (1 - BI) * (1 - CZ), 0, 1).astype('float32')


@njit(cache=True)
def czas_doplywu(v, zr):
    """Kiedy lawa dotrze do piksela (Dijkstra po siatce, v = prędkość w px/s, zr = start)."""
    h, w = v.shape
    T = np.full((h, w), 1e9)
    q = [(0., 0, 0)]
    q.pop()
    for j in range(h):
        for i in range(w):
            if zr[j, i] >= 0:
                T[j, i] = zr[j, i]
                heapq.heappush(q, (float(zr[j, i]), j, i))
    while q:
        t, j, i = heapq.heappop(q)
        if t > T[j, i]:
            continue
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                a, b = j + dj, i + di
                if (dj or di) and 0 <= a < h and 0 <= b < w:
                    u = t + math.sqrt(dj * dj + di * di) * 2 / (v[j, i] + v[a, b])
                    if u < T[a, b]:
                        T[a, b] = u
                        heapq.heappush(q, (u, a, b))
    return T


S4 = lambda a: cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype('float64')
los = S4(szum(3, W, H, 60, 3))
v = (70 + 3600 * S4(SZC) ** 1.2 + 520 * S4(np.maximum(CZ, BI)) + 170 * S4(TA)) * (.55 + .9 * los) / 4
zr = np.full(v.shape, -1.)
s4 = S4(SZC)
zr[-3:][s4[-3:] > .45] = 0.
zr[:3][s4[:3] > .45] = .25
zr[:, :3][s4[:, :3] > .45] = .10
zr[:, -3:][s4[:, -3:] > .45] = .10
T = cv2.resize(czas_doplywu(v, zr).astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)
zn = ZN > .5
q0, q1 = np.percentile(T[zn], 1), np.percentile(T[zn], 99.6)
T = np.where(T < q0, -1.0 + T * 2.10 / q0, 1.10 + (T - q0) * (4.20 - 1.10) / (q1 - q0)).astype('float32')
T += .05 * (szum(8, W, H, 22, 3) - .5)

# ---- płynąca faktura lawy: dwa szumy przesuwane i mieszane
TX = [np.pad(szum(40 + j, 1080, 1920, s, o), ((0, H), (0, W)), mode='wrap') for j, (s, o) in enumerate(((150, 4), (64, 4), (300, 3)))]
WAL = np.clip(1 - np.abs(odl(ZN) - 1) / 5., 0, 1).astype('float32')       # ścianki wyżłobienia
DWN = np.clip(odl(ZN), -40, 40)
CIENB = np.exp(-np.clip(-DWN, 0, 40) / 5) * (DWN < 0)
gy, gx = np.gradient(cv2.GaussianBlur(lum, (0, 0), 1.2))


def faktura(t):
    a = TX[0][int(900 - 46 * t):, int(300 + 30 * t):][:H, :W]
    b = TX[1][int(200 + 70 * t):, int(900 - 40 * t):][:H, :W]
    c = TX[2][int(700 - 25 * t):, int(200 + 55 * t):][:H, :W]
    q = np.clip(.5 * a + .3 * b + .2 * c, 0, 1)
    return np.clip((q - .30) / .40, 0, 1)


def zar(h):
    """Barwa rozgrzanej skały: ciemna czerwień, pomarańcz, żółć."""
    return np.dstack([1.35 * h, .42 * h ** 2.3, .10 * h ** 4.5]).astype('float32')


ISK = np.c_[r.uniform(0, W, 420), r.uniform(200, H + 150, 420), r.normal(0, 38, 420), -r.gamma(3, 62, 420), r.uniform(.2, 7.8, 420), r.uniform(1., 2.8, 420), r.gamma(2, .2, 420) + .10]
W2 = 210                                           # wyrzut iskier, gdy znak się domyka
f_ = r.uniform(0, 6.28, W2)
ISK = np.r_[ISK, np.c_[540 + 330 * np.cos(f_), 830 + 330 * np.sin(f_), 210 * np.cos(f_) * r.random(W2), -r.gamma(4, 85, W2), 4.25 + r.uniform(0, .35, W2), r.uniform(.9, 2.4, W2), r.gamma(2, .25, W2) + .2]]


def zarzaca(ob, t, L, ile=1.):
    """Światło lawy na skale, iskry, dym i drganie powietrza."""
    s1, s2 = rozmyj(L, 16), rozmyj(L, 70)
    rel = np.clip(1 + 9 * gy, .3, 2.2)[..., None]
    ob = ob + baz * (s1 * 2.6 + s2 * 5.0) * rel
    ob = ob + s2 * .10
    b = np.zeros((H, W, 3), 'float32')
    q = t - ISK[:, 4]
    z = (q > 0) & (q < ISK[:, 5])
    u = q[z] / ISK[z, 5]
    X = ISK[z, 0] + ISK[z, 2] * q[z] + 14 * np.sin(4 * q[z] + ISK[z, 0])
    Y = ISK[z, 1] + ISK[z, 3] * q[z]
    m = ((1 - u) ** 1.2 * ISK[z, 6] * ile)[:, None] * np.array([1.6, .52, .13])
    punkty(b, X, Y, m, 1.1 + 1.6 * (1 - u))
    ob = ob + b + rozmyj(b, 6) * .8
    dx = 1.6 * np.sin(yy / 23 - 5.5 * t) + 1.0 * np.sin(yy / 11 - 8 * t + xx / 60)
    return cv2.remap(ob, (xx + dx * .8).astype('float32'), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def klatka(t, i):
    F = faktura(t)
    w = t - T
    jest = prog(0, .10, w)
    swiez = np.exp(-np.clip(w, 0, 9) / .55) * (w > 0)
    czolo = np.exp(-(w / .055) ** 2)
    ob = baz * .50
    # szczeliny
    hs = SZC * jest * (.42 + .55 * F + .55 * swiez)
    hs = np.maximum(hs, SZC * (.24 + .34 * F) * (1 - .3 * jest))         # szczeliny żarzą się od pierwszej klatki
    L = zar(hs)
    # znak wyżłobiony w skale; widać go dopiero, gdy lawa dochodzi
    ob = ob * (1 - .75 * (CIENB * prog(-.25, .2, w))[..., None])
    puls = .5 + .5 * math.sin(2.1 * t)
    rdz = np.array([.72, .022, .018], 'float32') * (.80 + .42 * F)[..., None] + zar(np.clip((F - .60) / .40, 0, 1) ** 1.5 * (.30 + .10 * puls))
    rdz = rdz * (1 - .26 * prog(.30, .10, F))[..., None]
    rdz += zar(swiez * 1.25)
    bia = np.array([.95, .86, .76], 'float32') * (.80 + .28 * F)[..., None] + np.array([.55, .12, .0], 'float32') * (swiez * .5)[..., None]
    bia = bia - np.array([.02, .22, .38], 'float32') * (WAL * .55)[..., None]
    zc, zb = (CZ * jest)[..., None], (BI * jest)[..., None]
    # tarcza zastyga w lśniące szkło wulkaniczne
    zt = (TA * prog(0, .35, w))[..., None]
    po = np.exp(-(((xx - 540) * .85 + (yy - 800) * .5 - 900 * ((t - 4.4) / 1.6)) / 70) ** 2) * (t > 3.6)
    ob_t = np.array([.010, .009, .011], 'float32') + (.020 * F ** 3)[..., None] * np.array([1., .5, .4], 'float32') + (po * .07)[..., None] * np.array([1., .72, .6], 'float32')
    ob = ob * (1 - zt) + ob_t * zt
    L2 = rdz * zc + bia * zb
    ob = ob * (1 - np.clip(zc + zb, 0, 1))
    L += zar(1.5 * czolo * np.maximum(np.maximum(CZ, BI), .55 * TA) * (t > .4))
    bl = .75 * gasnie(t, 4.42, .45, .14)
    Lc = L + L2
    sw = L + rdz * zc * 1.1 + zar(.42 * BI * jest) + bia * zb * .10
    ob = zarzaca(ob * (1 - zt * .0), t, sw * (1 + bl))
    ob = ob * (1 - np.clip(zc + zb, 0, 1) * .85) + Lc * (1 + .25 * bl)
    ob = ob - (zt * ob * .55)
    ob += ob_t * zt * .5
    ob += rozmyj(Lc, 9) * .16 + rozmyj(Lc, 45) * .13 * (1 + bl)
    zo = 1.10 - .09 * wyjscie(t, 0, 4.6) + .02 * float(prog(4.8, 8, t))
    trz = 7 * math.exp(-max(t - 4.42, 0) / .22) * (t > 4.42)
    ob = kamera(ob, zo, trz * math.sin(61 * t), trz * math.cos(53 * t))
    return ton(ob, 1.35, i)


SZ2 = cv2.GaussianBlur((1 - prog(.52, .80, wzg)).astype('float32') * cv2.GaussianBlur(cv2.dilate(duze[lab], np.ones((9, 9))), (0, 0), 3), (0, 0), .6)


def samo(t, i):
    F = faktura(t)
    L = zar(SZ2 * (.46 + .62 * F + .10 * math.sin(2.1 * t)))
    ob = zarzaca(baz * .50, t + .8, L) + L + rozmyj(L, 9) * .16 + rozmyj(L, 45) * .13
    return ton(kamera(ob, 1.02), 1.35, i)


if __name__ == '__main__':
    start('27-lawa', klatka, SEK, 7.0, samo, 'lawa')
