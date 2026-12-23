"""31 Owijki: czerwone taśmy bokserskie wirują w szatni, potem rolki rozwijają się pasmo po paśmie i składają nadruk w logo."""
from silnik import *

SEK = 7.6
k, x, y = polozenie()
M = {n: np.clip(m, 0, 1) for n, m in maski(k, x, y).items()}
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
SZ = szum(31, W, H, 300, 4)
KREPA = szum(32, W, H, 46, 3)
B0 = tlo('tlo_szatnia_9x16.jpg') * 1.15
B0 = cv2.GaussianBlur(B0, (0, 0), 2.2)

# ---------------------------------------------------------------- nadruk na taśmach
rk = 1 - M['reksio']
BIA, CZE, CZA = np.clip(M['BIA'], 0, 1)[..., None], np.clip(M['CZE'], 0, 1)[..., None], np.clip(M['CZA'], 0, 1)[..., None]
CIEMNA = np.array([.0135, .0135, .0155], 'float32')
NADR = CIEMNA * (1 - .55 * CZA)
NADR = NADR * (1 - BIA) + BIA * np.array([.76, .75, .73], 'float32')
NADR = NADR * (1 - CZE) + CZE * np.array([.60, .013, .017], 'float32')
CZERW = np.array([.50, .010, .015], 'float32')

# ---------------------------------------------------------------- pasma: środek, pochylenie, kierunek, start
N = 12
HW = 60.                                                                         # połowa szerokości taśmy
r = np.random.default_rng(31)
PAS = []
for j in range(N):
    PAS.append((392 + 88 * j + r.uniform(-3, 3), (-1) ** j * math.radians(r.uniform(.65, 1.25)), (-1) ** j, 1.12 + .205 * j, .82, j in (0, N - 1)))


def splot(u, w):
    """Elastyczna tkanina: prążki w poprzek, nitki wzdłuż i drobna krepa."""
    return 1 + .20 * np.sin(u * (2 * math.pi / 10.5)) * (.7 + .3 * np.sin(w * (2 * math.pi / 7.3))) + (.09) * np.sin(w * (2 * math.pi / 7.3))


def pasma(ob, t, polysk):
    for cy, a, kier, t0, dl, czer in PAS:
        if t < t0:
            continue
        q = min((t - t0) / dl, 1)
        q = 1 - (1 - q) ** 2.2
        ca, sa = math.cos(a), math.sin(a)
        ya, yb = max(0, int(cy - 185)), min(H, int(cy + 185))
        X, Y = xx[ya:yb] - 540, yy[ya:yb] - cy
        u, w = (X * ca + Y * sa) * kier, -X * sa + Y * ca
        R = 74 * math.sqrt(max(1 - .82 * q, .05))
        led = -640 + (1310 + R) * q
        aw = np.abs(w)
        st = ob[ya:yb]
        # cienie na tym, co pod spodem
        cn = .62 * np.exp(-np.clip(aw - HW, 0, None) / 8) * prog(led, led - 30, u) * (aw > HW - 1)
        rl = np.hypot(np.clip(np.abs(u - led - 16) - R, 0, None), np.clip(np.abs(w - 14) - HW, 0, None))
        cn = np.maximum(cn, .75 * np.exp(-(rl / 34) ** 1.3) * (q < 1))
        st *= (1 - np.clip(cn, 0, 1))[..., None]
        # rozwinięta część
        po = prog(HW + .8, HW - .8, aw + .9 * (KREPA[ya:yb] - .5)) * prog(.8, -.8, u - led)
        wiek = np.clip((led - u) / 1310 * dl, 0, None) + max(t - t0 - dl, 0)
        fal = np.sin(u / 24 + 2.2 * np.sin(w / 40 + cy)) * np.exp(-wiek / .22) * .30
        fal = fal + (KREPA[ya:yb] - .5) * .34 + (SZ[ya:yb] - .5) * .25
        wyp = 1.06 - .30 * (w / HW) ** 2 - .10 * w / HW
        szw = 1 - .40 * prog(2.2, .8, np.abs(aw - HW + 6)) * (.6 + .4 * np.sin(u * .9))
        sw = 1.02 * (wyp + fal) * szw * splot(u, w)
        lam = (.70 + .62 * np.exp(-np.hypot((xx[ya:yb] - 470) / 620, (yy[ya:yb] - 760) / 560) ** 2))
        ko = (CZERW * 1.05 if czer else NADR[ya:yb]) * (sw * lam)[..., None] * 1.32
        ko += (np.clip(sw, 0, 2) ** 2 * (.006 + .05 * polysk[ya:yb]))[..., None] * np.array([1., .95, .92], 'float32')
        st[:] = st * (1 - po[..., None]) + ko * po[..., None]
        if q < 1:                                                                  # rolka, która się rozwija
            e = (u - led) / R
            m = prog(R + .8, R - .8, np.abs(u - led)) * prog(HW + .8, HW - .8, aw)
            nz = np.sqrt(np.clip(1 - e * e, 0, 1))
            kat = np.arcsin(np.clip(e, -1, 1)) * R - led * 1.0
            sw = (.16 + .95 * np.clip(.80 * nz - .42 * e * kier, 0, 1)) * splot(kat, w) * (1 - .25 * (w / HW) ** 4)
            ko = (CZERW * 1.3 if czer else CIEMNA * 1.6) * (sw * lam)[..., None] + (np.exp(-((e * kier + .42) / .16) ** 2) * .035 * splot(kat, w))[..., None] * np.array([1., .9, .88], 'float32')
            st[:] = st * (1 - m[..., None]) + ko * m[..., None]
    return ob


# ---------------------------------------------------------------- latające taśmy: siatka trójkątów z buforem głębi
@njit(fastmath=True, cache=True)
def rastr(Z, A, V, NA):
    """V: wiersze×7 (x, y, z, s, w, światło, połysk) na siatce n×m."""
    hh, ww = Z.shape
    n, m = V.shape[0], V.shape[1]
    for i in range(n - 1):
        for j in range(m - 1):
            for q in range(2):
                a = V[i, j]
                b, c = (V[i + 1, j], V[i + 1, j + 1]) if q == 0 else (V[i + 1, j + 1], V[i, j + 1])
                x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0])
                y0, y1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
                if x1 < 0 or y1 < 0 or x0 > ww - 1 or y0 > hh - 1:
                    continue
                de = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
                if abs(de) < 1e-6:
                    continue
                for py in range(max(0, int(math.ceil(y0))), min(hh - 1, int(y1)) + 1):
                    for px in range(max(0, int(math.ceil(x0))), min(ww - 1, int(x1)) + 1):
                        l1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / de
                        l2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / de
                        l0 = 1 - l1 - l2
                        if l0 < -1e-5 or l1 < -1e-5 or l2 < -1e-5:
                            continue
                        z = l0 * a[2] + l1 * b[2] + l2 * c[2]
                        if z > Z[py, px]:
                            Z[py, px] = z
                            for e in range(4):
                                A[py, px, e] = l0 * a[3 + e] + l1 * b[3 + e] + l2 * c[3 + e]


SW = np.array([-.42, -.62, .66])


def tasma(P, s, tau, szer, Z, A):
    """Wstęga o środku P(n,3); tau to skręt."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    a = np.cross(T, [0, 0, 1.])
    a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9
    b = np.cross(T, a)
    bok_ = a * np.cos(tau)[:, None] + b * np.sin(tau)[:, None]
    nr = np.cross(T, bok_)
    nr *= np.where(nr[:, 2:] < 0, -1, 1)
    dif = np.clip(nr @ SW, 0, 1)
    pol = np.clip(2 * (nr @ SW) * nr[:, 2] - SW[2], 0, 1) ** 9
    V = np.zeros((len(P), 7, 7))
    for j, w in enumerate(np.linspace(-1, 1, 7)):
        Q = P + bok_ * (w * szer)[:, None] if np.ndim(szer) else P + bok_ * w * szer
        g = 1500 / np.clip(1500 - Q[:, 2], 260, None)
        V[:, j] = np.c_[540 + (Q[:, 0] - 540) * g, 900 + (Q[:, 1] - 900) * g, Q[:, 2], s, np.full(len(P), w * HW), .20 + .95 * dif + .10 * np.abs(nr[:, 2]), pol]
    rastr(Z, A, V, 0)


def kolor_tasmy(Z, A):
    m = (Z > -1e5).astype('float32')
    sw = A[..., 2] * splot(A[..., 0], A[..., 1]) * (1 - .22 * np.abs(A[..., 1] / HW) ** 5) * (1 - .35 * prog(2.4, .8, np.abs(np.abs(A[..., 1]) - HW + 7)))
    gl = 1 + .25 * np.clip(Z / 400, -1.5, 1)
    ko = CZERW * (sw * gl)[..., None] * 1.45 + (A[..., 3] * .10 * splot(A[..., 0], A[..., 1]))[..., None] * np.array([1., .72, .66], 'float32')
    return ko * m[..., None], m


def droga(p, nr, t):
    """Śruba przez cały kadr, dwie taśmy w przeciwne strony."""
    zn = 1 if nr == 0 else -1
    f = 2 * math.pi * (1.30 * p + (.62 if nr == 0 else .02))
    X = 540 + zn * (430 + 160 * p) * np.sin(f) + 26 * np.sin(p * 31 - t * 9)
    Y = (2250 - 2700 * p) + 60 * np.sin(f * 2 + 1) + 22 * np.sin(p * 27 - t * 8 + 1)
    Zz = 330 * np.cos(f) + 30 * np.sin(p * 24 - t * 7)
    return np.c_[X, Y, Zz]


def lot(t):
    Z, A = np.full((H, W), -1e6, 'float64'), np.zeros((H, W, 4), 'float64')
    for nr, (gl, v, dl) in enumerate(((.62, .60, 1.02), (.36, .60, .98))):
        g = gl + v * t + .10 * t * t
        p = np.linspace(g - dl, g, 620)
        if p[0] > 1.12:
            continue
        P = droga(p, nr, t)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        L = L - np.interp(g, p, L)
        tau = .95 * np.sin(p * 11 + nr * 2 - t * 2.4) + .5 * np.sin(p * 23 + t * 3)
        tasma(P, L, tau, 62., Z, A)
    return kolor_tasmy(Z.astype('float32'), A.astype('float32'))


r2 = np.random.default_rng(4)
NP = 110
PY = np.c_[r2.random(NP) * W, r2.random(NP) * H, r2.normal(5, 12, NP), r2.normal(-10, 9, NP), r2.random(NP) * 6.3, 1.1 + r2.random(NP) * 2.4]


def kurz(ob, t):
    X, Y = (PY[:, 0] + PY[:, 2] * t + 16 * np.sin(t * .7 + PY[:, 4])) % W, (PY[:, 1] + PY[:, 3] * t) % H
    c = (.05 + .05 * np.sin(t * 1.9 + 4 * PY[:, 4]))[:, None] * np.where(X[:, None] < 430, np.array([1., .22, .18]), np.array([.55, .72, 1.]))
    ob = np.ascontiguousarray(ob.astype('float32'))
    punkty(ob, X, Y, c.astype('float64'), PY[:, 5])
    return ob


def klatka(t, i):
    ob = kamera(B0, 1.10 - .04 * float(prog(0, 5, t))) * (1 + .05 * math.sin(t * 2.3)) * (1 - .30 * float(prog(1.4, 4.4, t)))
    ob = np.clip(ob, 0, None)
    pol = np.exp(-((xx * .92 + (yy - 850) * .38 - (-700 + 2500 * float(prog(4.75, 6.1, t)))) / 150) ** 2)
    ob = pasma(ob, t, pol)
    if t < 3.:
        su, ma = np.zeros((H, W, 3), 'float32'), np.zeros((H, W), 'float32')
        for d in (0, .28, .56, .84):
            a, b = lot(t - d / FPS * .7)
            su += a / 4
            ma += b / 4
        ob *= (1 - .45 * np.roll(np.roll(rozmyj(ma, 22), 26, 0), 18, 1) * (1 - ma))[..., None]
        ob = ob * (1 - ma[..., None]) + su
    ob = kurz(ob, t)
    ob += rozmyj(np.clip(ob - .8, 0, 3), 12) * .2
    u = max(t - 4.45, 0)
    sci = -.012 * math.exp(-u / .10) * math.sin(u * 30) * (t > 4.45)               # mocne dociągnięcie taśm
    z = 1.0 + .035 * float(prog(4.4, 7.6, t)) + sci
    return ton(kamera(ob, z), 1.4, i)


def samo(t, i):
    """Pętla: owijki wiszą po bokach i falują w przeciągu, środek zostaje pusty."""
    w = 2 * math.pi * t / 6
    Z, A = np.full((H, W), -1e6, 'float64'), np.zeros((H, W, 4), 'float64')
    p = np.linspace(0, 1, 420)
    for x0, faz, zz, dol, sz in ((880, 2.2, -190, 1720, 58.), (118, 0., 40, 1500, 62.), (985, 4.1, 120, 1270, 62.)):
        am = p ** .8
        P = np.c_[x0 + 46 * am * np.sin(6.2 * p + faz - 2 * w) + 26 * am * np.sin(11 * p + faz * 2 - 3 * w), -160 + (dol + 160) * p, zz + 120 * am * np.sin(5.4 * p + faz + 1 - 2 * w)]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        tasma(P, L, .55 * am * np.sin(7 * p + faz - 2 * w) + .75 * p * np.sin(w + faz), sz, Z, A)
    a, m = kolor_tasmy(Z.astype('float32'), A.astype('float32'))
    m = cv2.GaussianBlur(m, (0, 0), .7)
    a = cv2.GaussianBlur(a, (0, 0), .6)
    ob = B0 * (1 + .05 * math.sin(w)) * (1 - .45 * np.roll(np.roll(rozmyj(m, 26), 34, 0), 22, 1) * (1 - m))[..., None]
    ob = ob * (1 - m[..., None]) + a * .55
    ob = kurz(ob, t)
    return ton(ob, 1.4, i)


if __name__ == '__main__':
    start('31-owijki', klatka, SEK, 7.2, samo, 'owijki')
