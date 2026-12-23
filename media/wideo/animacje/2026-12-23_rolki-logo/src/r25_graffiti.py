"""25 Graffiti: puszka z farbą maluje logo na betonie w przejściu podziemnym. Mgiełka, zacieki, odpryski."""
from silnik import *

SEK = 8.0
k, x, y = polozenie()
M = maski(k, x, y)
sc = tlo('tlo_sciana-betonowa_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(25)
lum = sc.mean(-1)
SWI = rozmyj(lum, 40)                              # światło na ścianie
FAK = np.clip((lum - rozmyj(lum, 9)) / (SWI + .02), -.5, .5)
ZI = r.random((H, W), dtype='float32')
ZI2 = cv2.GaussianBlur(ZI, (0, 0), .9)
ZI2 = (ZI2 - ZI2.min()) / (ZI2.max() - ZI2.min())
Xf, Yf = lambda v: x + v * k, lambda v: y + v * k


@njit(fastmath=True, cache=True)
def przejazd(T, D, P, R):
    """T: pierwszy czas, gdy dysza (P: x, y, t) jest bliżej niż R; D: najmniejsza odległość względem R."""
    h, w = T.shape
    for a in range(P.shape[0]):
        x0, y0, t0 = P[a]
        for j in range(max(0, int(y0 - R)), min(h, int(y0 + R) + 1)):
            for i in range(max(0, int(x0 - R)), min(w, int(x0 + R) + 1)):
                d = math.hypot(i - x0, j - y0) / R
                if d < 1:
                    if t0 + .05 * d < T[j, i]:
                        T[j, i] = t0 + .05 * d
                    if d < D[j, i]:
                        D[j, i] = d


def lamana(pk, t0, t1, krok=9.):
    """Gładka droga dyszy przez punkty: (x, y, t) co krok px, z ręcznym drżeniem."""
    pk = np.array(pk, float)
    for _ in range(2):                             # zaokrąglenie rogów (Chaikin)
        a, b = pk[:-1], pk[1:]
        q = np.empty((2 * len(a), 2))
        q[::2], q[1::2] = .8 * a + .2 * b, .2 * a + .8 * b
        pk = np.r_[pk[:1], q, pk[-1:]]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pk, axis=0).T))]
    n = max(4, int(s[-1] / krok))
    u = np.linspace(0, s[-1], n)
    X, Y = np.interp(u, s, pk[:, 0]), np.interp(u, s, pk[:, 1])
    f = u / s[-1]
    return np.c_[X + 2.5 * np.sin(u / 47), Y + 2.5 * np.cos(u / 39), t0 + (t1 - t0) * f]


def zygzak(x0, x1, y0, y1, n):
    """Szybkie zamalowanie pola tam i z powrotem."""
    p = []
    for j in range(n + 1):
        v = y0 + (y1 - y0) * j / n
        p += [(x0, v), (x1, v)] if j % 2 == 0 else [(x1, v), (x0, v)]
    return p


def kontur(m, start_, odw=False):
    cc, _ = cv2.findContours((m > .5).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cc, key=len)[:, 0].astype(float)
    c = np.roll(c, -int(np.argmin(np.hypot(c[:, 0] - start_[0], c[:, 1] - start_[1]))), 0)[::14]
    c = np.r_[c, c[:2]]
    return c[::-1] if odw else c


srod = cv2.erode((M['obwodka'] > .5).astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))).astype('float32')
# etap: maska, kolor, droga dyszy, promień strumienia, czas, czy „od ręki” (poza szablonem)
BI, CZ, CA = np.array([.90, .885, .86], 'float32'), np.array([.70, .018, .022], 'float32'), np.array([.010, .010, .012], 'float32')
ET = [
    (None, CA, zygzak(Xf(330), Xf(850), Yf(150), Yf(560), 3) + zygzak(Xf(850), Xf(330), Yf(720), Yf(900), 1), 122, .25, 1.38),
    (M['ring'] * (1 - M['obwodka']), CZ, zygzak(Xf(160), Xf(330), Yf(290), Yf(560), 4), 74, 1.42, 1.85),
    (M['ring'] * (1 - M['obwodka']), CZ, zygzak(Xf(850), Xf(1020), Yf(290), Yf(560), 4), 74, 1.95, 2.38),
    (M['rama'] + M['reksio'] * M['obwodka'], BI, kontur(srod, (540, 430)), 40, 2.48, 3.38),
    (M['reksio'], CZ, zygzak(Xf(200), Xf(985), Yf(615), Yf(775), 2), 66, 3.50, 4.22),
    (M['piesci-biale'] * (1 - M['reksio']), BI, [(Xf(380), Yf(300)), (Xf(450), Yf(210)), (Xf(560), Yf(400)), (Xf(760), Yf(440)), (Xf(690), Yf(330)), (Xf(790), Yf(230)), (Xf(820), Yf(330)), (Xf(430), Yf(430))], 62, 4.32, 4.88),
    (M['piesci-czerwone'] * (1 - M['reksio']), CZ, [(Xf(400), Yf(330)), (Xf(500), Yf(420)), (Xf(740), Yf(600)), (Xf(480), Yf(600)), (Xf(640), Yf(460)), (Xf(760), Yf(300)), (Xf(800), Yf(350))], 66, 4.95, 5.42),
    (M['fight-team'], BI, [(Xf(300), Yf(925)), (Xf(880), Yf(935))], 88, 5.52, 5.98),
]
CZERN = np.clip(cv2.GaussianBlur(cv2.dilate((M['obwodka'] > .5).astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))).astype('float32'), (0, 0), 9), 0, 1)
NAP = np.maximum(M['reksio'], cv2.morphologyEx((M['fight-team'] > .5).astype('uint8'), cv2.MORPH_CLOSE, np.ones((9, 61), 'uint8')).astype('float32'))
CZERN = np.maximum(CZERN, np.clip(cv2.GaussianBlur(cv2.dilate((NAP > .5).astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37))).astype('float32'), (0, 0), 8), 0, 1))
CZTL = np.clip(cv2.GaussianBlur(cv2.dilate((M['ALL'] > .5).astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))).astype('float32'), (0, 0), 5), 0, 1)
WAR, DR = [], []
for m, c, dr, R, t0, t1 in ET:
    P = lamana(dr, t0, t1)
    T, D = np.full((H, W), 99., 'float32'), np.full((H, W), 9., 'float32')
    przejazd(T, D, P, R * 1.75)
    D = D * 1.75                                   # 1 = brzeg głównego strumienia
    gest = 1 - prog(.62, 1.30, D + .30 * (ZI2 - .5))
    kropki = (ZI > .30 + .62 * np.clip(D - .55, 0, 1.2)) * (1 - prog(.9, 1.75, D))
    if m is None:                                  # czarny podkład malowany od ręki
        kry = np.maximum(gest * CZERN, .85 * kropki * CZERN * (ZI2 > .45))
        kry = np.maximum(kry, .55 * (ZI > .985) * (D < 1.7))
    else:
        mm = cv2.GaussianBlur(np.clip(m, 0, 1), (0, 0), 1.5)
        kry = mm * np.clip(np.maximum(gest, .75 * kropki) * 1.05, 0, 1)
        konc = prog(t1 - .1, t1 + .1, np.full_like(T, 9)) * 0
        # nic nie zostaje niedomalowane: szablon dokrywa resztę pod koniec etapu
        T = np.where((mm > .02) & (gest < .9), np.minimum(T, t1 - .12 + .2 * ZI2), T)
        kry = np.maximum(kry, mm * .97)
        pod = np.exp(-(odl(m) / 16.) ** 2) * (D < 1.4) * (ZI > .80) * .34 * (1 - prog(.5, 1.4, D))
        kry = np.maximum(kry, pod)                 # drobny pył obok krawędzi
    WAR.append((np.clip(kry, 0, 1).astype('float32'), c, T))
    DR.append((P, c, R))
# zacieki: x, y, długość, start, etap (kolor)
ZAC = [(Xf(236), Yf(560), 210, 2.0, 1), (Xf(985), Yf(556), 150, 2.5, 1), (Xf(262), Yf(782), 150, 4.0, 1), (Xf(905), Yf(765), 230, 4.3, 1), (Xf(620), Yf(985), 170, 6.0, 3), (Xf(362), Yf(985), 95, 5.9, 3), (Xf(800), Yf(985), 120, 6.05, 3)]
BLASK = np.clip(cv2.GaussianBlur(CZTL, (0, 0), 1), 0, 1)

# ---- puszka
PW, PH = 150, 430


def puszka(kol):
    v, u = np.mgrid[0:PH, 0:PW].astype('float32')
    s = (u - PW / 2) / (PW / 2 - 6)
    c = np.sqrt(np.clip(1 - s ** 2, 0, 1))
    m = (np.abs(s) < 1) * (v > 92) * (v < PH - 4)
    lak = kol * (.35 + .75 * c)[..., None] + (np.exp(-((s + .45) / .13) ** 2) * .55 + np.exp(-((s - .72) / .08) ** 2) * .20)[..., None]
    et = (v > 170) & (v < 350)
    lak = np.where(et[..., None], np.array([.80, .79, .77], 'float32') * (.30 + .72 * c)[..., None] + (np.exp(-((s + .45) / .13) ** 2) * .25)[..., None], lak)
    lak = np.where((((v > 178) & (v < 184)) | ((v > 336) & (v < 342)))[..., None], kol * (.4 + .7 * c)[..., None], lak)
    lak = np.where(((v > 206) & (v < 314) & (np.abs(s * 60) < 40 - np.abs(v - 260) * .35))[..., None], np.array([.015, .015, .018], 'float32') + .05 * c[..., None], lak)
    met = np.array([.42, .41, .40], 'float32') * (.25 + .8 * c)[..., None] + (np.exp(-((s + .4) / .10) ** 2) * .8)[..., None]
    lak = np.where(((v < 112) | (v > PH - 16))[..., None], met, lak)
    # kopuła i dysza
    s2 = (u - PW / 2) / (12 + 45 * np.sqrt(np.clip((v - 62) / 32, 0, 1)))
    kop = (np.abs(s2) < 1) * (v > 62) * (v <= 94)
    c2 = np.sqrt(np.clip(1 - s2 ** 2, 0, 1))
    lak = np.where(kop[..., None], np.array([.40, .39, .38], 'float32') * (.25 + .8 * c2)[..., None] + (np.exp(-((s2 + .4) / .15) ** 2) * .5)[..., None], lak)
    s3 = (u - PW / 2) / 17
    dys = (np.abs(s3) < 1) * (v > 28) * (v <= 64)
    c3 = np.sqrt(np.clip(1 - s3 ** 2, 0, 1))
    lak = np.where(dys[..., None], np.array([.72, .70, .67], 'float32') * (.35 + .7 * c3)[..., None], lak)
    lak = np.where((np.hypot(u - PW / 2, v - 42) < 4)[..., None], .01, lak)
    a = np.clip(m + kop + dys, 0, 1).astype('float32')
    a = cv2.GaussianBlur(a, (0, 0), .8)
    return np.dstack([lak * a[..., None], a]).astype('float32')


PU = {id(c): puszka(c if c[0] > .1 else np.array([.03, .03, .034], 'float32')) for c in (BI, CZ, CA)}
CP = {id(c): c for c in (BI, CZ, CA)}


def reka(t):
    """Gdzie jest dysza: na drodze etapu albo w locie do następnego. Zwraca x, y, kolor, czy pryska."""
    for j, (P, c, R) in enumerate(DR):
        t0, t1 = P[0, 2], P[-1, 2]
        if t < t0:
            if j == 0:
                q = np.clip((t0 - t) / .30, 0, 1)
                return P[0, 0] - 700 * q ** 2, P[0, 1] + 500 * q ** 2, c, 0.
            A, B = DR[j - 1][0][-1], P[0]
            q = float(prog(A[2], t0, t))
            return A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q + 40 * math.sin(math.pi * q), c if q > .5 else DR[j - 1][1], 0.
        if t <= t1:
            return float(np.interp(t, P[:, 2], P[:, 0])), float(np.interp(t, P[:, 2], P[:, 1])), c, 1.
    A = DR[-1][0][-1]
    q = max(t - A[2], 0) / .5
    return A[0] + 900 * q ** 2, A[1] + 700 * q ** 2, DR[-1][1], 0.


r2 = np.random.default_rng(5)
MG = [np.pad(szum(70 + j, 1000, 1000, 160, 4), ((0, H), (0, W)), mode='wrap') for j in range(2)]


def sciana(t):
    """Beton w świetle lampy, która lekko drży."""
    return sc * (.90 + .025 * math.sin(7.3 * t) * math.sin(2.1 * t))


def klatka(t, i):
    ob = sciana(t)
    sw = np.clip(.16 + SWI * 1.75, .10, 1.5)[..., None]
    for kry, c, T in WAR:
        a = kry * prog(0, .06, t - T)
        if a.max() <= 0:
            continue
        mok = np.exp(-np.clip(t - T, 0, 9) / 1.4)
        f = c * (1 + .45 * FAK)[..., None] * sw + (mok * .035 * (1 + 2 * FAK))[..., None] * sw
        a = a * (1 - .25 * prog(.12, .4, -FAK))
        ob = ob * (1 - a[..., None]) + f * a[..., None]
    war = np.zeros((H, W, 3), 'uint8')
    wm = np.zeros((H, W), 'uint8')
    for cx, cy, dl, t0, e in ZAC:
        q = t - t0
        if q > 0:
            d = dl * (1 - math.exp(-q / 1.2))
            c = ET[e][1]
            kk = tuple(int(255 * v) for v in c)
            for n, kl in ((war, kk), (wm, 255)):
                cv2.line(n, (int(cx * 16), int((cy - 12) * 16)), (int(cx * 16), int((cy + d) * 16)), kl, 6, cv2.LINE_AA, 4)
                cv2.circle(n, (int(cx * 16), int((cy + d) * 16)), int(5.5 * 16), kl, -1, cv2.LINE_AA, 4)
    wa = (wm.astype('float32') / 255)[..., None]
    ob = ob * (1 - wa) + war.astype('float32') / 255 * sw * wa
    px, py, c, pr_ = reka(t)
    # mgiełka farby przy ścianie
    c_ = c if c[0] > .1 else np.array([.03, .03, .035], 'float32')
    n = MG[0][int(300 * t) % 900:, int(500 * t) % 900:][:H, :W]
    d = np.hypot(xx - px, yy - py)
    if pr_:
        a = (np.exp(-(d / 105) ** 2) * (.25 + .5 * n) * .75)[..., None]
        ob = ob * (1 - a) + c_ * sw * .9 * a
    # smuga pyłu ciągnie się za dyszą
    for j in range(1, 7):
        x2, y2, c2, p2 = reka(max(t - .07 * j, 0))
        if p2:
            c2 = c2 if c2[0] > .1 else np.array([.03, .03, .035], 'float32')
            d2 = np.hypot(xx - x2, yy - y2 + 9 * j)
            a = (np.exp(-(d2 / (90 + 16 * j)) ** 2) * n * .16 * (1 - j / 7))[..., None]
            ob = ob * (1 - a) + c2 * sw * a
    # puszka i jej cień
    s = 1.05
    kat = 9 + 7 * math.sin(3.1 * t) + (0 if pr_ else 6 * math.sin(20 * t) * (2.4 > abs(t - 2.4)))
    A = cv2.getRotationMatrix2D((PW / 2, 42), -kat, s)
    A[0, 2] += px + 34 - PW / 2
    A[1, 2] += py + 26 - 42
    if -300 < px < W + 200 and py < H + 100:
        pu = cv2.warpAffine(PU[id(c)], A, (W, H), flags=cv2.INTER_LINEAR)
        ci = cv2.warpAffine(rozmyj(pu[..., 3], 20), np.array([[1, 0, 26], [0, 1, 74]], 'float32'), (W, H))
        ob = ob * (1 - .55 * ci[..., None])
        ob = ob * (1 - pu[..., 3:]) + pu[..., :3] * (.34 + .62 * np.clip(SWI * 1.6, 0, 1))[..., None]
    # kropelki w strumieniu
    if pr_:
        g = np.random.default_rng(i)
        nn = 90
        f, q = g.uniform(0, 6.28, nn), np.abs(g.normal(0, 62, nn)) + 12
        b = np.zeros((H, W, 3), 'float32')
        punkty(b, px + np.cos(f) * q, py + np.sin(f) * q, np.full((nn, 1), .5) * np.ones(3), g.uniform(.8, 2., nn))
        b = np.clip(b, 0, 1)
        ob = ob * (1 - b) + c_ * sw * b
    e = float(prog(5.9, 6.8, t))                   # na koniec lampa mocniej oświetla gotowe dzieło
    ob = ob * (1 + .22 * e * np.exp(-(((xx - 540) / 560) ** 2 + ((yy - 760) / 720) ** 2)))[..., None]
    ob += .06 * rozmyj(np.clip(ob - .7, 0, 4), 20)
    zo = 1.16 - .13 * wyjscie(t, .2, 6.2)
    fx = (px - 540) * .05 * (1 - e) if t < 6 else 0.
    ob = kamera(ob, zo, -np.clip(fx, -26, 26) * float(1 - prog(5.4, 6.0, t)), 0)
    return ton(ob, 1.35, i)


KURZ = np.c_[r.uniform(0, W, 130), r.uniform(0, 1500, 130), r.normal(4, 9, 130), r.normal(-3, 7, 130), r.gamma(2, .6, 130) + .8, r.uniform(0, 6.28, 130)]


def samo(t, i):
    ob = sciana(t * 1.0)
    b = np.zeros((H, W, 3), 'float32')
    X, Y = (KURZ[:, 0] + KURZ[:, 2] * t) % W, (KURZ[:, 1] + KURZ[:, 3] * t) % 1500
    m = (.10 + .08 * np.sin(1.3 * t + KURZ[:, 5])) * np.exp(-(((X - 540) / 420) ** 2 + ((Y - 200) / 700) ** 2))
    punkty(b, X, Y, m[:, None] * np.array([1., .92, .8]), KURZ[:, 4])
    return ton(kamera(ob + b, 1.03 + .008 * math.sin(.9 * t), 3 * math.sin(.7 * t), 0), 1.35, i)


if __name__ == '__main__':
    start('25-graffiti', klatka, SEK, 7.4, samo, 'sciana-betonowa')
