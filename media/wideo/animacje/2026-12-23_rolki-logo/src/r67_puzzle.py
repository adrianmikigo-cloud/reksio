"""67 Puzzle: kawałki sypią się na stół, wskakują na miejsca, a ostatni domyka obrazek z logo."""
from silnik import *

SEK = 7.6
BLAT = tlo('tlo_blat-debowy_9x16.jpg')
r = np.random.default_rng(67)
KOL, WIE, B = 8, 9, 122                                                 # kolumny, wiersze, bok kawałka
X0, Y0 = (W - KOL * B) // 2, 850 - WIE * B // 2
PW, PH = KOL * B, WIE * B
k, x, y = polozenie(.775, 850)
SW, KR = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')

# obrazek na puzzlach: ciemna czerwień z promieniami i jasnym środkiem
kat = np.arctan2(yy - 850, xx - W / 2)
prom = prog(-.25, .25, np.sin(kat * 14))
od = np.hypot(xx - W / 2, yy - 850)
OBR = np.float32([.052, .0045, .0065]) * (1 + .75 * prom)[..., None] * (1.5 - .95 * prog(80, 760, od))[..., None]
ot = cv2.GaussianBlur(cv2.dilate(KR[..., 0], np.ones((21, 21))), (0, 0), 6)[..., None]
OBR = OBR * (1 - .85 * ot) + np.float32([.006, .006, .008]) * .85 * ot
OBR = OBR * (1 - KR) + SW
rama = np.minimum.reduce([xx - X0, X0 + PW - xx, yy - Y0, Y0 + PH - yy])
OBR = np.where((rama < 13)[..., None], np.float32([.62, .60, .56]) * 1.1, OBR).astype('float32')


def bok(n, znak, sz):
    """Krawędź z wypustką: punkty od (0,0) do (B,0), wypustka w stronę -y razy znak."""
    if znak == 0:
        return np.array([[0, 0], [B, 0]], 'float32')
    c, h, w = .5 + sz[0], .23 + sz[1], .125 + sz[2]
    P = [(0, 0), (c - .02, .035), (c - .055, .02), (c - .07, -.03 - .3 * h), (c - w, -.62 * h), (c - w * .9, -h), (c, -h * 1.10), (c + w * .9, -h), (c + w, -.62 * h),
         (c + .07, -.03 - .3 * h), (c + .055, .02), (c + .02, .035), (1, 0)]
    P = [P[0], (c * .55, .022)] + P[2:-2] + [(1 - (1 - c) * .55, .022), P[-1]]
    from scipy.interpolate import CubicSpline
    P = np.array(P)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = CubicSpline(s, P)(np.linspace(0, s[-1], 60))
    q[:, 1] *= znak
    return (q * B).astype('float32')


poz = [[bok(0, 0 if j in (0, WIE) else r.choice([-1, 1]), r.uniform([-.05, -.02, -.012], [.05, .02, .012])) for i in range(KOL)] for j in range(WIE + 1)]
pio = [[bok(0, 0 if i in (0, KOL) else r.choice([-1, 1]), r.uniform([-.05, -.02, -.012], [.05, .02, .012])) for i in range(KOL + 1)] for j in range(WIE)]
Z = 40                                                                  # zapas wokół kawałka na wypustki
N = B + 2 * Z
KAW = []
for j in range(WIE):
    for i in range(KOL):
        g = poz[j][i]
        d = poz[j + 1][i][::-1] + [0, B]
        l = pio[j][i][:, ::-1] * [1, 1]
        p = pio[j][i + 1][:, ::-1] + [B, 0]
        kon = np.concatenate([g, p, d, l[::-1]]) + Z
        m = np.zeros((N * 4, N * 4), 'uint8')
        cv2.fillPoly(m, [(kon * 4 * 16).round().astype('int32')], 255, cv2.LINE_AA, 4)
        m = cv2.resize(m, (N, N), interpolation=cv2.INTER_AREA).astype('float32') / 255
        a, b = X0 + i * B - Z, Y0 + j * B - Z
        ob = OBR[b:b + N, a:a + N]
        # wypukłe, błyszczące brzegi tekturki
        dd = cv2.distanceTransform((m > .5).astype('uint8'), cv2.DIST_L2, 5)
        h = cv2.GaussianBlur(np.sqrt(np.clip(dd / 6.5, 0, 1)), (0, 0), 1.0)
        nx, ny = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 8 * 6, cv2.Sobel(h, cv2.CV_32F, 0, 1) / 8 * 6
        KAW.append([ob.copy(), m, nx, ny, (X0 + (i + .5) * B, Y0 + (j + .5) * B), i, j])

# plan lotu: gdzie leży na początku, kiedy rusza, kiedy wpada na miejsce
nk = len(KAW)
CEL = np.array([q[4] for q in KAW])
dc = np.hypot(CEL[:, 0] - 540, (CEL[:, 1] - 850) * .9)
OST = int(np.argmin(np.hypot(CEL[:, 0] - 600, CEL[:, 1] - 730)))         # ostatni kawałek: skrzyżowane przedramiona
kolej = np.argsort(np.argsort(-dc + r.uniform(-130, 130, nk)))
WPAD = 1.35 + 2.55 * (kolej / nk) ** .85
WPAD[OST] = 4.75
LOT = r.uniform(.50, .72, nk)
LOT[OST] = 1.0
START = np.c_[r.uniform(60, W - 60, nk), r.uniform(120, H - 120, nk)]
kt = r.uniform(0, 2 * np.pi, nk)
START = np.where((np.abs(START[:, 1] - 850) < 420)[:, None], np.c_[540 + 640 * np.cos(kt), 900 + 900 * np.sin(kt)], START)
START = np.clip(START, [50, 90], [W - 50, H - 90])
START[OST] = (560, 1560)
KST = r.uniform(-180, 180, nk)
KST[OST] = 28
SPAD = np.minimum(r.uniform(-.45, .62, nk), WPAD - LOT - .12)                                          # chwila lądowania na stole
SPAD[OST] = .2
OBC = r.uniform(120, 420, nk) * r.choice([-1, 1], nk)


def polozenie_k(n, t):
    """x, y, kąt, wysokość nad stołem (0..1), osadzony."""
    s = START[n]
    if t < WPAD[n] - LOT[n]:
        q = (t - SPAD[n])
        if q < 0:                                                      # spada z góry
            z = min((-q / .42), 1.6)
            return s[0] + 60 * z, s[1] - 240 * z, KST[n] + OBC[n] * z, 1.5 * z, 0
        od_ = .10 * math.exp(-q * 9) * abs(math.sin(q * 16))
        return s[0], s[1], KST[n], od_, 0
    u = (t - WPAD[n] + LOT[n]) / LOT[n]
    if u >= 1:
        return CEL[n][0], CEL[n][1], 0., 0., 1
    e = u * u * (3 - 2 * u)
    e = 1 - (1 - e) ** 1.4
    g = math.sin(min(u * 1.08, 1) * math.pi) ** .8 * (.85 if n != OST else 1.5)
    if n == OST:
        e = float(prog(0, .62, u))
        g = 1.4 * float(prog(0, .4, u)) * (1 - max(0, (u - .80) / .20) ** 2 if u > .80 else 1)
    q = KST[n] if abs(KST[n]) < 180 else 0
    return s[0] + (CEL[n][0] - s[0]) * e, s[1] + (CEL[n][1] - s[1]) * e, q * (1 - e), g, 0


L = np.float32([-.55, -.70])


def poloz(a, n, t):
    ob, m, nx, ny, c, *_ = KAW[n]
    X, Y, ka, wy, os_ = polozenie_k(n, t)
    sk = 1 + .24 * wy
    X, Y = X + (X - 540) * .10 * wy, Y + (Y - 850) * .10 * wy
    R = int(N * .75 * sk) + 6
    x0, y0 = int(X) - R, int(Y) - R
    if x0 + 2 * R < 4 or y0 + 2 * R < 4 or x0 > W - 4 or y0 > H - 4:
        return
    ka_ = math.radians(ka)
    co, si = math.cos(ka_) * sk, math.sin(ka_) * sk
    Mx = np.float32([[co, -si, X - x0 - co * N / 2 + si * N / 2], [si, co, Y - y0 - si * N / 2 - co * N / 2]])
    sz = (2 * R, 2 * R)
    # wycinek kadru
    ax, ay, bx, by = max(x0, 0), max(y0, 0), min(x0 + 2 * R, W), min(y0 + 2 * R, H)
    sl = np.s_[ay - y0:by - y0, ax - x0:bx - x0]
    kr = cv2.warpAffine(m, Mx, sz)
    # cień: im wyżej, tym dalej i miększy
    s = 2.0 + 14 * wy
    of = 3 + 46 * wy
    ci = cv2.GaussianBlur(cv2.warpAffine(kr, np.float32([[1, 0, of * .7], [0, 1, of]]), sz), (0, 0), s)[sl]
    q = a[ay:by, ax:bx]
    q *= (1 - .62 / (1 + 1.1 * wy) * ci)[..., None]
    o = cv2.warpAffine(ob, Mx, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    vx, vy = cv2.warpAffine(nx, Mx, sz), cv2.warpAffine(ny, Mx, sz)
    vx, vy = (vx * co - vy * si) / sk, (vx * si + vy * co) / sk
    dif = 1 - .95 * (-(vx * L[0] + vy * L[1])) * -1
    o = o * np.clip(dif, .35, 1.9)[..., None] + (np.clip(vx * L[0] + vy * L[1], 0, 1) ** 2 * .16)[..., None]
    b = gasnie(t, WPAD[n], .16, .02) if os_ else 0
    o = o * (1 + .06 * wy + .35 * b)
    # szara tektura widoczna od dołu
    gr = np.clip(cv2.warpAffine(kr, np.float32([[1, 0, 1.6 * sk], [0, 1, 2.6 * sk]]), sz) - kr, 0, 1)[sl][..., None]
    q[:] = q * (1 - gr) + np.float32([.21, .185, .15]) * gr
    kk = kr[sl][..., None]
    q[:] = q * (1 - kk) + o[sl] * kk


SWI = np.float32([1.18, 1.10, 1.0]) * (1.18 - .5 * np.hypot((xx - 300) / 1300, (yy - 420) / 1700))[..., None]


def klatka(t, i):
    a = BLAT * 1.35
    w = [(polozenie_k(n, t), n) for n in range(nk)]
    for q, n in sorted(w, key=lambda v: (1 - v[0][4], v[0][3] if not v[0][4] else -1, v[1])):
        poloz(a, n, t)
    a = a * SWI
    s = t - WPAD[OST]
    if s > 0:
        # fala po domknięciu i przejazd odblasku po lakierze
        fa = np.exp(-((od - 1500 * s) / 90) ** 2) * math.exp(-s * 2.2) * (rama > 0)
        a = a * (1 + .75 * fa[..., None])
        p = np.exp(-(((xx + yy * .45) - 100 - 1500 * (s - .7) / 1.5) / 95) ** 2) * (rama > 0) * float(s > .6)
        a = a + (p * .10)[..., None] * np.float32([1, .97, .92])
    d = 9 * gasnie(t, WPAD[OST], .09, .01)
    zo = 1.12 - .09 * float(prog(0, 4.2, t)) + .05 * float(prog(3.9, 4.75, t)) - .055 * float(prog(4.75, 5.3, t))
    a = kamera(a, zo, d * math.sin(t * 70), d * math.cos(t * 61), 3.5 * (1 - float(prog(0, 4.2, t))))
    return ton(a * winieta(.42), 1.35, i, .7)


# samo tło: puzzle leżą wokół, środek stołu wolny; kawałki lekko się unoszą i opadają
FAZ = r.uniform(0, 2 * np.pi, nk)
BR = np.c_[540 + 620 * np.cos(kt), 930 + 960 * np.sin(kt)] + r.normal(0, 40, (nk, 2))
BR = np.clip(BR, [10, 20], [W - 10, H - 20])


def samo(t, i):
    global polozenie_k
    a = BLAT * 1.35
    st = polozenie_k
    polozenie_k = lambda n, t_: (BR[n][0], BR[n][1], KST[n] + 9 * math.sin(t_ * math.pi / 3 * 1 + FAZ[n]), .20 + .20 * math.sin(t_ * 2 * math.pi / 3 + FAZ[n]), 0)
    try:
        for n in range(nk):
            poloz(a, n, t)
    finally:
        polozenie_k = st
    return ton(a * SWI * winieta(.42), 1.35, i, .7)


# na tło idą kawałki bez fragmentów logo: same promienie w kolorach klubu
KAW_T = []
BEZ = np.float32([.115, .013, .017]) * (1 + .75 * prom)[..., None] * (1.5 - .95 * prog(80, 760, od))[..., None]
_kaw = KAW


def samo_(t, i):
    global KAW
    if not KAW_T:
        for q in _kaw:
            a, b = X0 + q[5] * B - Z, Y0 + q[6] * B - Z
            KAW_T.append([BEZ[b:b + N, a:a + N] * 1.3 if (q[5] + q[6]) % 3 else np.zeros((N, N, 3), 'float32') + np.float32([.55, .54, .51]) if (q[5] + q[6]) % 2 else np.zeros((N, N, 3), 'float32') + np.float32([.02, .02, .023]), *q[1:]])
    KAW = KAW_T
    try:
        return samo(t, i)
    finally:
        KAW = _kaw


start('67-puzzle', klatka, SEK, 7.2, samo_, 'puzzle')
