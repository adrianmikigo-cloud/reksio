"""61 Gumowy znak: rękawica wbija się w miękkie logo raz z lewej, raz z prawej, a ono faluje jak galareta."""
from silnik import *
from PIL import Image

SEK = 7.6
k, x, y = polozenie(.80, 850)
M = maski(k, x, y)
r = np.random.default_rng(61)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')

# --- znak jako miękka, gruba guma: czarna podstawa, na niej wypukłe części
WYP = cv2.morphologyEx(cv2.dilate(M['ALL'], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
n_, lab, st, _ = cv2.connectedComponentsWithStats((WYP < .5).astype('uint8'))
for c in range(1, n_):
    if st[c, 4] < 60000:
        WYP[lab == c] = 1
POD = cv2.GaussianBlur((WYP > .5).astype('float32'), (0, 0), 1.0)


def kopula(m, szer, mnoz):
    d = np.clip(cv2.distanceTransform((m > .5).astype('uint8'), cv2.DIST_L2, 5) / szer, 0, 1)
    return cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)), (0, 0), 1.3) * mnoz


WYS = kopula(POD, 30, 20)
for n, s, h in (('ring', 9, 8), ('rama', 13, 11), ('piesci-biale', 5, 4), ('piesci-czerwone', 5, 4), ('reksio', 13, 12), ('fight-team', 8, 8)):
    WYS = WYS + kopula(M[n] * (1 - M['reksio'] if n != 'reksio' and n != 'fight-team' else 1), s, h)
GX, GY = cv2.Sobel(WYS, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(WYS, cv2.CV_32F, 0, 1) / 8
KOL = np.zeros((H, W, 3), 'float32') + np.float32([.017, .016, .019])
CZ, BI = M['CZE'][..., None], np.maximum(M['BIA'], M['fight-team'])[..., None]
KOL = KOL * (1 - BI) + np.float32([.80, .78, .75]) * BI
KOL = KOL * (1 - CZ) + np.float32([.66, .024, .028]) * CZ

# --- galareta: przesunięcia na siatce, fala biegnie tylko po znaku
S = 16
gx, gy = np.meshgrid(np.arange(0, W + S, S), np.arange(0, H + S, S))
gx, gy = gx.astype('float32'), gy.astype('float32')
MS = (cv2.dilate(POD, np.ones((25, 25)))[np.minimum(gy, H - 1).astype(int), np.minimum(gx, W - 1).astype(int)] > .5).astype('float32')
LEWY, PRAWY = (110., 730., 1), (970., 800., -1)                        # gdzie dosięga cios
KL1 = [(0, -260), (.46, -260), (.70, 0), (1.18, 175), (1.36, 178), (1.80, -420), (9, -420)]
KL2 = [(0, -420), (2.02, -420), (2.28, 0), (2.78, 185), (2.96, 188), (3.42, -480), (9, -480)]


def droga(K, t):
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            if q > p and p == 0:
                u = 1 - (1 - u) ** 2.6                                 # wbija się i hamuje
            elif q < p:
                u = u * u * (3 - 2 * u)
            return p + (q - p) * u
    return K[-1][1]


def tempo(t):
    """Zwolnione tempo w chwili uderzenia."""
    z = max(float(prog(.62, .72, t) * (1 - prog(1.30, 1.75, t))), float(prog(2.20, 2.30, t) * (1 - prog(2.90, 3.35, t))))
    return 1 - .80 * z


def symuluj():
    u, v = np.zeros((*gx.shape, 2), 'float32'), np.zeros((*gx.shape, 2), 'float32')
    nb = [np.roll(MS, s, a) * MS for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
    F = []
    N = 14
    for i in range(int(SEK * 30) + 2):
        for j in range(N):
            t = (i + j / N) / 30
            dt = tempo(t) / 30 / N
            lap = sum((np.roll(u, s, a) - u) * m[..., None] for (s, a), m in zip(((1, 0), (-1, 0), (1, 1), (-1, 1)), nb))
            lav = sum((np.roll(v, s, a) - v) * m[..., None] for (s, a), m in zip(((1, 0), (-1, 0), (1, 1), (-1, 1)), nb))
            ac = lap * 6200 + lav * 11 - u * 190 - v * 3.0
            v += ac * dt
            for (cx, cy, zn), K in ((LEWY, KL1), (PRAWY, KL2)):
                p = droga(K, t)
                if p > 0:
                    w = np.exp(-(((gx - cx) / 185) ** 2 + ((gy - cy) / 165) ** 2)) * MS
                    q = 1 - np.exp(-w * dt * 260)
                    cel = np.dstack([np.full_like(gx, zn * p), (gy - cy) * .16 * p / 180])
                    dv = (cel - u) * q[..., None]
                    u += dv
                    v *= (1 - q * .5)[..., None]
            u += v * dt
        F.append(u.copy())
    return np.array(F)


def poszerz(u):
    """Poza znakiem przesunięcie przedłużone gładko, żeby brzeg się nie strzępił."""
    s, w = np.zeros_like(u), np.zeros_like(MS)
    for g in (1.5, 4, 12):
        z = (w < .5).astype('float32')
        wb = cv2.GaussianBlur(MS, (0, 0), g)
        ub = cv2.GaussianBlur(u * MS[..., None], (0, 0), g) / np.maximum(wb, 1e-6)[..., None]
        z = z * (wb > .02)
        s += ub * z[..., None]
        w += z
    s = u * MS[..., None] + s * (1 - MS[..., None])
    return s


RUCH = np.array([poszerz(u) for u in symuluj()])

# --- rękawica
RK = np.asarray(Image.open('rekawica.png').convert('RGBA')).astype('float32') / 255
SR = .80
RK = cv2.resize(np.dstack([lin(RK[..., :3]) * RK[..., 3:], RK[..., 3]]), None, fx=SR, fy=SR, interpolation=cv2.INTER_AREA)
hR, wR = RK.shape[:2]
TX, TY = 985 * SR, 262 * SR                                             # czubek kostek na obrazku

TLO1, TLO2 = szum(611, 1400, 2000, 620, 5), szum(612, 1400, 2000, 380, 4)
SCI = np.float32([.150, .010, .016]) * (1.15 * np.exp(-(((xx - 540) / 640) ** 2 + ((yy - 800) / 760) ** 2)) + .10)[..., None]
r0 = r.random((230, 6))


def tlo_studia(t):
    d = plyn(TLO1, 80 + t * 26, 100 + t * 9) * .6 + plyn(TLO2, 300 - t * 34, 60 + t * 16) * .4
    return SCI * (.45 + 1.5 * prog(.30, .72, d))[..., None] + np.float32([.05, .006, .010]) * (prog(.5, .8, d))[..., None]


def rekawica(a, t, C, K):
    cx, cy, zn = C
    p = droga(K, t)
    if p < -250 and p <= K[0][1]:
        return a
    v = (p - droga(K, t - 1 / 30))
    ex = cx + zn * (p + 16)
    o = RK
    if abs(v) > 12:
        o = cv2.blur(o, (int(abs(v) * .55) | 1, 1), borderType=cv2.BORDER_CONSTANT)
    # wgniata się przy uderzeniu
    sq = 1 - .10 * float(prog(0, 120, p))
    A = np.float32([[zn * sq, 0, ex - zn * sq * TX], [0, 1 + .06 * float(prog(0, 120, p)), cy - TY]])
    o = cv2.warpAffine(o, A, (W, H), flags=cv2.INTER_LINEAR)
    kr = o[..., 3:]
    ci = cv2.GaussianBlur(cv2.warpAffine(o[..., 3], np.float32([[1, 0, 14], [0, 1, 46]]), (W, H)), (0, 0), 24)[..., None]
    a = a * (1 - .62 * ci)
    return a * (1 - kr) + o[..., :3] * (1.32 if zn > 0 else 1.32)


def odwrotnie(u):
    """Dla każdego punktu kadru: skąd na płaskim znaku pochodzi (kilka kroków punktu stałego)."""
    q = 4
    ux, uy = (cv2.resize(u[..., i], (gx.shape[1] * 4, gx.shape[0] * 4), interpolation=cv2.INTER_CUBIC) for i in (0, 1))
    hx, hy = np.meshgrid(np.arange(W // q, dtype='float32') * q + 1.5, np.arange(H // q, dtype='float32') * q + 1.5)
    px, py = hx.copy(), hy.copy()
    for _ in range(14):
        a, b = (px / S + .5) * 4 - .5, (py / S + .5) * 4 - .5
        px = .35 * px + .65 * (hx - cv2.remap(ux, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        py = .35 * py + .65 * (hy - cv2.remap(uy, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    return cv2.resize(px, (W, H), interpolation=cv2.INTER_CUBIC), cv2.resize(py, (W, H), interpolation=cv2.INTER_CUBIC)


SWIATLA = (((-.45, -.62, .64), (1.0, .97, .93), 1.0, 46), ((.80, -.10, .59), (1.0, .30, .26), .35, 30), ((0, .82, .57), (.45, .40, .55), .18, 24))


def klatka(t, i):
    u = RUCH[min(i, len(RUCH) - 1)]
    a = tlo_studia(t)
    unos = 6 * math.sin(t * 1.5)
    px, py = odwrotnie(u)
    # cień na ścianie
    pod = cv2.remap(POD, px, py, cv2.INTER_LINEAR)
    c = cv2.GaussianBlur(cv2.warpAffine(pod, np.float32([[1, 0, 26], [0, 1, 62 + unos]]), (W, H)), (0, 0), 30)
    a = a * (1 - .80 * c)[..., None]
    # ściśnięta guma wybrzusza się, rozciągnięta zapada: stąd pofalowane światło
    dv = -(np.gradient(u[..., 0], axis=1) + np.gradient(u[..., 1], axis=0)) / S
    dv = cv2.GaussianBlur(dv, (0, 0), 1.3) * 95
    fx, fy = cv2.Sobel(dv, cv2.CV_32F, 1, 0) / 8 / S, cv2.Sobel(dv, cv2.CV_32F, 0, 1) / 8 / S
    ma, mb = px / S, py / S
    fx, fy = cv2.remap(fx, ma, mb, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), cv2.remap(fy, ma, mb, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    nx, ny = -cv2.remap(GX, px, py, cv2.INTER_LINEAR) * .95 - fx * 1.5, -cv2.remap(GY, px, py, cv2.INTER_LINEAR) * .95 - fy * 1.5
    ka = .10 * math.sin(t * .9)
    q = 1 / np.sqrt(nx * nx + ny * ny + 1)
    nx, ny, nz = nx * q, ny * q, q
    kol = cv2.remap(KOL, px, py, cv2.INTER_LINEAR)
    o = kol * .30
    for (lx, ly, lz), c_, moc, os_ in SWIATLA:
        lx = lx + ka
        l = np.sqrt(lx * lx + ly * ly + lz * lz)
        d = np.clip((nx * lx + ny * ly + nz * lz) / l, 0, 1)
        o = o + kol * (d * moc * 1.05)[..., None] * np.float32(c_)
        hx, hy, hz = lx / l, ly / l, lz / l + 1
        hl = np.sqrt(hx * hx + hy * hy + hz * hz)
        s = np.clip((nx * hx + ny * hy + nz * hz) / hl, 0, 1) ** (os_ * 2.2)
        o = o + (s * moc * .34)[..., None] * np.float32(c_)
    o = o + (np.clip(1 - nz, 0, 1) ** 2 * .22)[..., None] * np.float32([1, .35, .32])
    b = float(prog(5.0, 5.4, t) * (1 - prog(6.0, 6.8, t)))
    if b > 0:
        o = o * (1 + .35 * b * np.exp(-(((xx + yy * .4) - 200 - 1500 * (t - 5.0) / 1.8) / 90) ** 2))[..., None]
    pod = pod[..., None]
    a = a * (1 - pod) + o * pod
    # krople z rękawic i pył
    for t0, (cx, cy, zn) in ((.70, LEWY), (2.28, PRAWY)):
        s = sum(tempo(t0 + j / 60) for j in range(int(max(t - t0, 0) * 60))) / 60
        if 0 < s < 1.2:
            m = 130
            kt = (r0[:m, 0] - .5) * 2.6 + (0 if zn < 0 else math.pi)
            vv = 260 + 1300 * r0[:m, 1] ** 2
            X = cx + zn * 60 + np.cos(kt) * vv * s
            Y = cy + (r0[:m, 2] - .5) * 220 + np.sin(kt) * vv * s + 900 * s * s
            z = np.clip(1.1 - s / (.35 + .8 * r0[:m, 3]), 0, 1)
            bb = np.zeros((H, W, 3), 'float32')
            punkty(bb, X, Y, (z[:, None] * np.float32([.95, .82, .80])).astype('float32'), 1.4 + 3.2 * r0[:m, 4])
            a = a + bb * .8
    a = rekawica(a, t, LEWY, KL1)
    a = rekawica(a, t, PRAWY, KL2)
    ud = gasnie(t, .72, .10, .02) + gasnie(t, 2.30, .10, .02)
    z = 1.02 + .035 * float(prog(.6, 1.3, t) - prog(1.4, 2.2, t) + prog(2.2, 2.9, t) - prog(3.0, 4.2, t))
    a = kamera(a, z, 7 * ud * math.sin(t * 60), 5 * ud * math.cos(t * 53), 0)
    return ton(a * winieta(.45), 1.35, i, .8)


def samo(t, i):
    a = tlo_studia(t) * 1.25
    j = np.zeros((H, W, 3), 'float32')
    q = r0[:150]
    X, Y = (q[:, 0] * 1200 + 40 * np.sin(t * .8 + q[:, 4] * 9)) - 60, (q[:, 1] * 2100 - t * (30 + 90 * q[:, 2])) % 2100 - 90
    punkty(j, X, Y, (q[:, 3:4] ** 2 * np.float32([.55, .22, .20])).astype('float32'), 1.2 + 4 * q[:, 5] ** 3)
    return ton((a + j) * winieta(.45), 1.35, i, .8)


start('61-guma', klatka, SEK, 7.2, samo, 'czerwone-studio')
