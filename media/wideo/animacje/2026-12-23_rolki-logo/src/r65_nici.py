"""65 Nić i gwoździe: setki gwoździ na czarnej desce, a między nimi nić. Najpierw geometryczny wzór, potem logo.

Każda nić to prawdziwy odcinek między dwoma gwoździami na obrysie kształtu; razem jest ich kilka tysięcy.
"""
from silnik import *

SEK = 8.0
DESKA = tlo('tlo_deska-czarna_9x16.jpg') * 1.25
k, x, y = polozenie(.82, 855)
M = maski(k, x, y)
r = np.random.default_rng(65)
SS = 2                                                                 # nici rysowane w podwójnej rozdzielczości


def srodek(m, a, b, n=26):
    u = np.linspace(.04, .96, n)[:, None]
    q = a + (b - a) * u
    ix, iy = np.clip(q[:, 0].round().astype(int), 0, W - 1), np.clip(q[:, 1].round().astype(int), 0, H - 1)
    return m[iy, ix].min() > .5


GW, NICI = [], []                                                      # gwoździe: x, y, start; nici: x0, y0, x1, y1, t0, t1, r, g, b


def wypelnij(m, kol, t0, t1, odstep, gest, maxdl=420, prog_=60, co=1, rozm=1.):
    """Gwoździe na obrysie każdej części i cięciwy, które leżą w środku kształtu."""
    b = (m > .5).astype('uint8')
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    gr = cv2.dilate(b, np.ones((3, 3), 'uint8')).astype('float32')
    for c in range(1, n):
        if st[c, 4] < prog_:
            continue
        x0, x1 = st[c, 0], st[c, 0] + st[c, 2]
        a0 = t0 + (t1 - t0) * .45 * (x0 / W) + r.uniform(0, .12)
        a1 = min(t1, a0 + (t1 - t0) * .62)
        cc, _ = cv2.findContours((lab == c).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        P, obw = [], []
        for q in cc:
            q = q[:, 0, :].astype('float32')
            if len(q) < 12:
                continue
            od = max(3, round(len(q) / odstep))
            g = q[np.linspace(0, len(q), od, endpoint=False).astype(int)]
            P.append(g)
            obw += [(g[i], g[(i + 1) % len(g)]) for i in range(len(g))]
        if not P:
            continue
        P = np.concatenate(P)
        GW.extend([(p[0], p[1], a0 - .35 + .3 * i / len(P), rozm) for i, p in enumerate(P) if i % co == 0])
        ile = int(gest * st[c, 4] / 1.7)
        dl, od, proby = 0., [], 0
        while dl < ile and proby < 60000:
            proby += 1
            i, j = r.integers(0, len(P), 2)
            L = math.hypot(*(P[i] - P[j]))
            if L < 5 or L > maxdl or r.random() < (L / maxdl) * .5:
                continue
            if srodek(gr, P[i], P[j]):
                od.append((P[i], P[j]))
                dl += L
        od = od + obw + obw
        for i, (p, q) in enumerate(od):
            s = a0 + (a1 - a0) * i / len(od)
            v = r.uniform(.62, 1.12)
            NICI.append((*p, *q, s, s + .055, *(np.array(kol) * v)))


# tło: wzór z nici na kole (tabliczka mnożenia na 220 gwoździach)
KO = []
NK, RK, CK = 220, 512, (540, 850)
kat = np.arange(NK) / NK * 2 * np.pi - np.pi / 2
PK = np.c_[CK[0] + RK * np.cos(kat), CK[1] + RK * np.sin(kat)]
for i in range(NK):
    j = (i * 3 + 0) % NK
    if j != i:
        KO.append((*PK[i], *PK[j], .10 + 1.35 * i / NK, .10 + 1.35 * i / NK + .10, .36, .020, .026))
for i in range(NK):
    j = (i + 74) % NK
    KO.append((*PK[i], *PK[j], .75 + 1.15 * i / NK, .75 + 1.15 * i / NK + .10, .13, .13, .145))
GW.extend([(p[0], p[1], -1, 1) for p in PK])
CZ = cv2.erode((M['tarcza'] > .5).astype('float32'), np.ones((9, 9))) * (1 - cv2.dilate(((M['BIA'] + M['CZE']) > .3).astype('float32'), np.ones((3, 3))))
lit = 1 - M['reksio']
wypelnij(np.maximum(M['ring'] * (1 - M['obwodka']), M['reksio']), (.74, .030, .034), 1.75, 4.6, 13, 1.9)
wypelnij(M['rama'], (.90, .89, .86), 1.55, 4.0, 13, 2.0)
wypelnij(M['fight-team'], (.90, .89, .86), 2.2, 4.5, 11, 2.6, rozm=.8)
wypelnij(M['piesci-biale'] * lit, (.90, .89, .86), 1.8, 4.0, 6, 3.2, 60, 20, 5, .62)
wypelnij(M['piesci-czerwone'] * lit, (.78, .034, .038), 2.0, 4.2, 6, 3.2, 60, 20, 5, .62)
GW, NICI, KO = np.array(GW, 'float32'), np.array(NICI, 'float32'), np.array(KO, 'float32')
NICI = NICI[np.argsort(NICI[:, 4])]
print(len(GW), 'gwoździ', len(NICI), 'nici')
SZER = r.uniform(.7, 1.0, len(NICI))


def rysuj(N, t, gr, tryb):
    """Nici napięte do chwili t. Zwraca kolor i krycie (8 bitów na kanał wystarcza, bo nici się nakładają)."""
    im = np.zeros((H * SS, W * SS, 3), 'uint8')
    kr = np.zeros((H * SS, W * SS), 'uint8')
    m = N[:, 4] < t
    for a in N[m]:
        u = min((t - a[4]) / (a[5] - a[4]), 1.)
        p = (int((a[0] + .5) * SS * 16), int((a[1] + .5) * SS * 16))
        q = (int((a[0] + (a[2] - a[0]) * u + .5) * SS * 16), int((a[1] + (a[3] - a[1]) * u + .5) * SS * 16))
        kol = tuple(int(v) for v in 255 * np.clip(a[6:9], 0, 1) ** (1 / 2.2))
        cv2.line(im, p, q, kol, gr, cv2.LINE_AA, 4)
        cv2.line(kr, p, q, 255, gr, cv2.LINE_AA, 4)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    kr = cv2.resize(kr, (W, H), interpolation=cv2.INTER_AREA)
    return lin(im.astype('float32') / 255), kr.astype('float32') / 255


yy, xx = np.mgrid[0:H, 0:W].astype('float32')
SW = np.exp(-(((xx - 330) / 900) ** 2 + ((yy - 480) / 1100) ** 2))[..., None]


def gwozdzie(a, t, G):
    """Główki z cieniem i odblaskiem."""
    m = G[:, 2] < t
    P = G[m]
    if not len(P):
        return a
    s = np.zeros((H, W, 1), 'float32')
    s = np.repeat(s, 3, 2)
    e = np.minimum((t - P[:, 2]) / .08, 1)
    c = np.ones((len(P), 3), 'float32') * e[:, None].astype('float32')
    punkty(s, P[:, 0] + 5, P[:, 1] + 7, c, 3.6 * P[:, 3])
    a = a * (1 - .55 * np.clip(s, 0, 1))
    g = np.zeros((H, W, 3), 'float32')
    punkty(g, P[:, 0], P[:, 1], c, 2.6 * P[:, 3])
    w = np.clip(g * 1.5, 0, 1)
    a = a * (1 - w) + w * np.float32([.30, .29, .28])
    b = np.zeros((H, W, 3), 'float32')
    punkty(b, P[:, 0] - .9, P[:, 1] - 1.1, c * np.float32([.95, .88, .78]), 1.15 * P[:, 3])
    return a + b


def cien(kr, dx, dy, s, moc):
    c = cv2.warpAffine(kr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
    return 1 - moc * np.clip(cv2.GaussianBlur(c, (0, 0), s), 0, 1)[..., None]


def klatka(t, i):
    a = DESKA * (.55 + 1.0 * SW)
    im, kr = rysuj(KO, t, 2, 0)
    gas = 1 - .52 * float(prog(1.8, 3.8, t))                            # wzór schodzi na drugi plan
    a = a * cien(kr, 5, 8, 2.2, .55)
    a = a * (1 - kr[..., None] * gas) + im * gas * (.75 + .5 * SW)
    if t > 1.2:
        im, kr = rysuj(NICI, t, 3, 1)
        q = float(prog(2.0, 4.2, t))
        a = a * (1 - .80 * q * CZ[..., None])
        a = a * cien(kr, 7, 11, 4, .75)
        a = a * (1 - kr[..., None]) + im * (.82 + .42 * SW)
        a = a * (1 + .10 * (kr - cv2.GaussianBlur(kr, (0, 0), 3)))[..., None]
    a = gwozdzie(a, t, GW)
    b = float(prog(4.7, 5.2, t) * (1 - prog(5.6, 6.8, t)))
    if b > 0:
        a = a * (1 + .55 * b * np.exp(-(((xx + yy * .4) - 100 - 1700 * (t - 4.7) / 2.0) / 120) ** 2))[..., None]
    p = 1 - float(prog(0, 5.0, t))
    a = kamera(a, 1.03 + .42 * p, 0, 30 * p, -9 * p, W / 2, 850)
    return ton(a * winieta(.45), 1.35, i, .7)


# samo tło: koło z gwoździ, na którym wzór ciągle się przeplata (mnożnik płynnie rośnie)
KG = np.array([(p[0], p[1], -1, 1) for p in PK], 'float32')


def samo(t, i):
    a = DESKA * (.55 + 1.0 * SW)
    f = 2.0 + t * .30
    z = kat + np.pi / 2
    q = np.c_[CK[0] + RK * np.cos(z * f - np.pi / 2), CK[1] + RK * np.sin(z * f - np.pi / 2)]
    N = np.c_[PK, q, np.full(NK, -1.), np.full(NK, -.9), np.tile([.42, .022, .028], (NK, 1))].astype('float32')
    N[::3, 6:9] = [.34, .34, .36]
    im, kr = rysuj(N, 5, 2, 0)
    a = a * cien(kr, 5, 8, 2.2, .55)
    a = a * (1 - kr[..., None]) + im * (.75 + .5 * SW)
    return ton(gwozdzie(a, t, KG) * winieta(.45), 1.35, i, .7)


start('65-nici', klatka, SEK, 7.2, samo, 'nici')
