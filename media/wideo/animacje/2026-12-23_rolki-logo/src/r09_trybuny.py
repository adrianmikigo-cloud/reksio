"""09 Trybuny: jedna opaska LED, odjazd kamery i tysiące świateł, które układają się w logo."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
G = 7.0                                           # odstęp między osobami przy pełnym oddaleniu
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
r = np.random.default_rng(3)
P = []
SEKT = 25                                         # rzędów w sektorze
for j in range(int(H / G * 2) + 60):
    for i in range(int(W / G * 1) + 60):
        P.append((i, j))
P = np.array(P, 'float32')
px = (P[:, 0] - 30 + .5 * (P[:, 1] % 2)) * G
py = (P[:, 1] - 30) * G * .92
wz = np.abs(py - 850) > 470                       # przejścia między sektorami tylko poza logo
ok = ~(wz & (np.mod(P[:, 1], SEKT) < 1.5)) & ~(wz & (np.mod(px + 40 + .04 * (py - 850), 178) < 8))
ok &= (py < H + 60)
px, py = px[ok], py[ok]
py = py + .000055 * (px - 540) ** 2 * np.sign(py - 850) * np.clip(np.abs(py - 850) / 500 - .85, 0, 1) * 8
px = px + r.normal(0, .42, len(px))
py = py + r.normal(0, .42, len(py))


def pob(m):
    m = cv2.GaussianBlur(m, (0, 0), G * .34)
    i, j = np.round(px).astype(int), np.round(py).astype(int)
    return m[j.clip(0, H - 1), i.clip(0, W - 1)] * ((i >= 0) & (i < W) & (j >= 0) & (j < H))


V = {i: pob(m) for i, m in M.items()}
obw = np.clip(V['obwodka'] - V['tarcza'], 0, 1)
rk, ft = V['reksio'], V['fight-team']
tarcz = np.clip(V['tarcza'] - rk, 0, 1)
CZ, BI = np.array([1., .035, .03]), np.array([.90, .95, 1.])
kon = np.zeros((len(px), 3))
czer = np.maximum(np.clip(V['ring'] - V['obwodka'], 0, 1), np.maximum(rk, V['piesci-czerwone'] * 1.35 * (rk < .3)))
bial = np.maximum(np.maximum(obw * (1 - rk), ft), V['piesci-biale'] * 1.35 * (rk < .3))
suma = np.clip(czer + bial, 1, None)
kon += (czer / suma)[:, None] * CZ * 1.45 + (bial / suma)[:, None] * BI * 1.3
LOGO = np.clip(czer + bial, 0, 1)
tlo_k = np.where(tarcz[:, None] > .4, np.array([.0015, .0015, .003]), np.array([.0055, .0080, .021])) * (.5 + r.random((len(px), 1)))
kon += (1 - LOGO)[:, None] * tlo_k
n = len(px)
print('opaski', n)
FAZA = r.random(n) * 6.28
TEMPO = r.uniform(1.5, 5, n)
LOS = r.random(n)
# środek kadru na starcie: opaska najbliżej środka tarczy
c0 = int(np.argmin(np.hypot(px - 540, py - 846)))
FX, FY = float(px[c0]), float(py[c0])
ODL = np.hypot(px - FX, (py - FY))
PAL = np.array([[.55, .70, 1.], [1., .80, .55], [.95, .97, 1.], [1., .10, .08]])
WLAS = PAL[r.choice(4, n, p=[.40, .22, .26, .12])]


@njit(fastmath=True, cache=True)
def kropki(buf, X, Y, C, R, brzeg):
    h, w = buf.shape[:2]
    for a in range(X.shape[0]):
        x, y, rr = X[a], Y[a], R[a]
        z = rr + 1.5
        x0, x1, y0, y1 = max(0, int(x - z)), min(w - 1, int(x + z) + 1), max(0, int(y - z)), min(h - 1, int(y + z) + 1)
        for j in range(y0, y1 + 1):
            for i in range(x0, x1 + 1):
                d = math.sqrt((i - x) ** 2 + (j - y) ** 2)
                k = min(max(rr + .5 - d, 0.), 1.)
                if k <= 0:
                    continue
                u = d / rr
                k *= (1 - brzeg) * (1 - .55 * u * u) + brzeg * (.55 + .5 * u ** 6)
                for c in range(3):
                    buf[j, i, c] += k * C[a, c]


def zoom(t):
    u = min(max((t - .55) / 2.75, 0), 1)
    e = u * u * u * (u * (6 * u - 15) + 10)
    return 26 ** (1 - e) * (1 + .05 * max(0, t - 3.3) / 4.2)


def klatka(t, i):
    z = zoom(t)
    # zapalanie: pierwsza opaska, potem fala od środka
    R_ = 3 * math.exp(max(t - .55, 0) * 2.55) - 3
    start = np.log1p(ODL / 3) / 2.55 + .55 + .30 * LOS
    start[c0] = .06
    a = t - start
    wl = np.clip(a / .10, 0, 1) * (1 + 1.2 * np.exp(-np.clip(a, 0, None) / .15))
    mig = .05 + 1.25 * np.clip(np.sin(FAZA + TEMPO * t * 1.6), 0, 1) ** 5
    C = WLAS * (mig * wl * (.40 + .22 * float(prog(1, 4, z))))[:, None]
    serce = .55 + .9 * max(math.exp(-((t % .5) - .06) ** 2 / .003), 0)
    C[c0] = CZ * wl[c0] * serce
    # fala, która układa znak
    b = t - (3.35 + ODL / 1050)
    w = np.clip(b / .22, 0, 1)[:, None]
    cel = kon * (1 + .10 * np.sin(FAZA + 2.2 * t))[:, None]
    fala = 1 + 1.7 * np.exp(-((ODL - 1050 * (t - 3.35)) / 46) ** 2) * (t > 3.35)
    d2 = px + .5 * py
    fala = fala + .8 * np.exp(-((d2 - (-200 + 1500 * (t - 5.0))) / 90) ** 2) * (LOGO > .1)
    puls = 1 + .16 * math.exp(-((t - 3.35) % .9) / .16) if t > 4.3 else 1.
    C = (C * (1 - w) + cel * w * puls) * fala[:, None]
    # ręce w górze lekko się kołyszą
    X = (px + .7 * np.sin(1.9 * t + FAZA) - FX) * z + FX + (540 - FX)
    Y = (py + .45 * np.sin(2.3 * t + 2 * FAZA) - FY) * z + FY
    zap = 40 + 4 * z
    v = (X > -zap) & (X < W + zap) & (Y > -zap) & (Y < H + zap) & (C.max(1) > .002)
    rr = np.full(v.sum(), max(2.15 * z ** .93, 2.15))
    brz = float(prog(2.5, 9, z))
    buf = np.zeros((H, W, 3), 'float32')
    kropki(buf, X[v], Y[v], (C[v] * (2.6 - 1.5 * brz)).astype('float64'), rr, brz)
    if z > 1.6:
        buf = cv2.GaussianBlur(buf, (0, 0), .35 * z ** .7)
    ob = buf + .22 * rozmyj(buf, 4 + 1.2 * z ** .8) + .20 * rozmyj(buf, 20 + 2.5 * z) + .16 * rozmyj(buf, 95)
    ob += np.array([.0006, .0008, .0020], 'float32')
    ob *= WIN
    return ton(ob, 1.6, i)


WIN = winieta(.55)
if __name__ == '__main__':
    film('09-trybuny', klatka, SEK, 6.8)
