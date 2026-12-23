"""20 Mróz: na nocnej szybie rosną lodowe paprocie. Zatrzymują się na kształcie logo, a w środku lód zastyga w kolorach."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)
kr1 = kr[..., 0]
CZY = kol / np.maximum(kr, .02)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
caly = np.maximum.reduce([M[i] for i in ('obwodka', 'ring', 'reksio', 'fight-team')])
SD = odl(caly)
r = np.random.default_rng(20)


@njit(cache=True)
def igla(T, G, S, x0, y0, x1, y1, t0, t1, w0, w1, wys):
    """Igła lodu: zwężający się pasek z grzbietem. T najwcześniejszy czas, G wysokość, S zakaz wstępu."""
    h, w = T.shape
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L * 1.6))
    for i in range(n):
        q = i / (n - 1)
        a, b, t, R = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, t0 + (t1 - t0) * q, w0 + (w1 - w0) * q
        ia, ib = int(a), int(b)
        if ia < 0 or ib < 0 or ia >= w or ib >= h:
            continue
        if S[ib, ia]:
            return q
        z = int(R + 1.5)
        for j in range(max(0, ib - z), min(h, ib + z + 1)):
            for c in range(max(0, ia - z), min(w, ia + z + 1)):
                d = math.hypot(c - a, j - b)
                if d < R + .7:
                    v = wys * max(0., 1 - d / (R + .7))
                    if v > G[j, c]:
                        G[j, c] = v
                    if t < T[j, c]:
                        T[j, c] = t
    return 1.


def paproc(T, G, S, a, b, f, dl, t0, v, gr, r, poziom=0, zakret=0.):
    """Łodyga z bocznymi igłami pod kątem 60 stopni, jak prawdziwy kwiat mrozu."""
    kr_ = 13 if poziom == 0 else 8.5
    n = max(3, int(dl / kr_))
    for i in range(n):
        q = i / n
        c, d = a + math.cos(f) * kr_, b + math.sin(f) * kr_
        t1 = t0 + kr_ / v
        s = igla(T, G, S, a, b, c, d, t0, t1, gr * (1 - .7 * q), gr * (1 - .7 * (q + 1 / n)), 1. if poziom == 0 else .72 if poziom == 1 else .5)
        if s < 1:
            return
        if i > 0:
            for st in (-1, 1):
                if r.random() < .93:
                    ll = dl * (.36 if poziom == 0 else .30) * (1 - q) ** .8 * r.uniform(.55, 1.15) + 7
                    g = f + st * (1.047 + r.normal(0, .05))
                    if poziom < 1 and ll > 34:
                        paproc(T, G, S, a, b, g, ll, t1, v * .62, gr * .55, r, poziom + 1, -st * .010)
                    else:
                        igla(T, G, S, a, b, a + math.cos(g) * ll, b + math.sin(g) * ll, t1, t1 + ll / (v * .55), gr * .42, .35, .6 if poziom == 0 else .45)
        a, b, t0 = c, d, t1
        f += zakret + r.normal(0, .022)


# ---- mróz na szybie: rośnie od konturu logo na zewnątrz i od ramy okna do środka
T1, G1 = np.full((H, W), 99., 'float32'), np.zeros((H, W), 'float32')
ZAK = (SD > -3).astype('uint8')
cc, _ = cv2.findContours((SD > -5).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
ggy, ggx = np.gradient(cv2.GaussianBlur(SD, (0, 0), 9))
PNIE = []
for c in cc:
    c = c[:, 0]
    if len(c) < 200:
        continue
    for i in range(0, len(c), 15):
        a, b = c[i]
        f = math.atan2(-ggy[b, a], -ggx[b, a]) + r.normal(0, .22)
        PNIE.append((a + 5 * math.cos(f), b + 5 * math.sin(f), f, r.gamma(2.6, 62) + 34, .55 + r.uniform(0, .75), r.uniform(190, 330), r.uniform(2.4, 4.2), r.normal(0, .014)))
for _ in range(78):                                # rama okna
    s = r.integers(0, 4)
    if s < 2:
        a, b, f = r.uniform(0, W), (-6, H + 6)[s], (math.pi / 2, -math.pi / 2)[s]
        dl = r.gamma(4, 72) + 60
    else:
        a, b, f = (-6, W + 6)[s - 2], r.uniform(0, H), (0, math.pi)[s - 2]
        dl = r.gamma(3, 45) + 40
    PNIE.append((a, b, f + r.normal(0, .42), dl, r.uniform(-1.4, .5), r.uniform(150, 300), r.uniform(3, 5.6), r.normal(0, .02)))
for p in PNIE:
    paproc(T1, G1, ZAK, p[0], p[1], p[2], p[3], p[4], p[5], p[6], r, 0, p[7])

# ---- lód w środku logo: igły od krawędzi do środka każdej części
T2, G2 = np.full((H, W), 99., 'float32'), np.zeros((H, W), 'float32')
ZAK2 = (caly < .5).astype('uint8')
for c in cv2.findContours((SD > 2).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
    c = c[:, 0]
    for i in range(0, len(c), 19):
        a, b = c[i]
        f = math.atan2(ggy[b, a], ggx[b, a]) + r.normal(0, .5)
        paproc(T2, G2, ZAK2, a, b, f, r.gamma(3, 36) + 30, 1.55 + r.uniform(0, .5), r.uniform(150, 260), r.uniform(2, 3.4), r, 0, r.normal(0, .02))


def wypelnij(T, G, zakres, op):
    """Czas zalania szkliwem między igłami: najbliższa igła + opóźnienie z odległością."""
    zero = np.where(T < 90, 0, 255).astype('uint8')
    d, lab = cv2.distanceTransformWithLabels(zero, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros(lab.max() + 1, 'float32')
    lut[lab[zero == 0]] = T[zero == 0]
    return cv2.GaussianBlur(lut[lab] + d / op, (0, 0), 2.2), d


Z1, D1 = wypelnij(T1, G1, None, 60)
Z2, D2 = wypelnij(T2, G2, None, 75)
sz1, sz2, sz3 = szum(1, W, H, 380, 4), szum(2, W, H, 60, 4), szum(3, W, H, 5, 2)
BLONA = np.clip(1.10 - D1 / 60, 0, 1) * (.22 + .60 * sz2) * (.45 + .75 * sz1)   # szron między paprociami rzednie z odległością
G1s = cv2.GaussianBlur(G1, (0, 0), .9) + .22 * cv2.GaussianBlur(G1, (0, 0), 3) + .10 * sz3 * BLONA
G2s = cv2.GaussianBlur(G2, (0, 0), 1.0) + .10 * sz3
N1 = np.dstack(np.gradient(G1s))[..., ::-1]
faza = np.clip(SD, 0, 12) / 12
FZ = np.sqrt(np.clip(1 - (1 - faza) ** 2, 0, 1))
czm = np.zeros((H, W), 'float32')                  # relief wewnętrznych części
for m, R in ((np.clip(M['obwodka'] - M['tarcza'], 0, 1) * (1 - M['reksio']), 9), (M['reksio'], 10), (M['ring'] * (1 - M['obwodka']), 8), (M['fight-team'], 7), (M['piesci-biale'], 5), (M['piesci-czerwone'], 5)):
    q = np.clip(odl(m) / R, 0, 1)
    czm = np.maximum(czm, np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * R * (m > .3))
N2 = np.dstack(np.gradient(cv2.GaussianBlur(czm, (0, 0), 1.2) + 1.7 * G2s))[..., ::-1]

miasto = tlo('tlo_miasto-noca_9x16.jpg')
# światła miasta jako duże, miękkie krążki
jas = np.clip(miasto - .30, 0, 1)
kr_o = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (47, 47)).astype('float32')
m4 = cv2.resize(jas, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
bok = cv2.filter2D(m4, -1, cv2.resize(kr_o, (25, 25)) / 200., borderType=cv2.BORDER_REPLICATE)
bok = cv2.resize(cv2.GaussianBlur(bok, (0, 0), 1.2), (W, H))
NOC = rozmyj(miasto, 24) * .60 + bok * 1.0 + np.array([.004, .007, .014], 'float32') + (.020 * np.exp(-((yy - 500) / 700) ** 2))[..., None] * np.array([.5, .75, 1.2], 'float32')
SN = np.c_[r.uniform(0, W, 170), r.uniform(0, H, 170), r.gamma(3, 1.3, 170) + 1.2, r.uniform(0, 6.28, 170)]
ROZ = rozmyj(caly, 50)
SWIT = rozmyj(caly, 120)


_l = kol * np.array([1., 1., 1.], 'float32') * (1 - .72 * prog(.25, .8, CZY.min(-1)))[..., None]     # biel świeci słabiej niż czerwień
LUNA = rozmyj(_l, 60) * .50 + rozmyj(_l, 150) * .75


def klatka(t, i):
    a1 = prog(0, .10, t - T1)
    b1 = prog(0, .55, t - Z1) * BLONA
    a2 = prog(0, .10, t - T2) * caly
    b2 = prog(0, .40, t - Z2) * caly
    kn = float(prog(3.2, 4.4, t))
    b2 = np.maximum(b2, kn * caly)
    # za szybą: miasto i padający śnieg, obraz załamany przez szron
    N = NOC * (1 + .05 * math.sin(.8 * t))
    b = np.zeros((H, W, 3), 'float32')
    vx = 14 * np.sin(.7 * t + SN[:, 3])
    X, Y = (SN[:, 0] + vx + 12 * t) % W, (SN[:, 1] + t * (34 + 26 * SN[:, 2])) % H
    punkty(b, X, Y, (.055 + .02 * np.sin(SN[:, 3]))[:, None] * np.array([.85, .93, 1.]), SN[:, 2] * 2.2)
    N = N + b
    lod = np.clip(np.maximum(a1 * np.clip(G1s * 1.10 - .06, 0, 1), .62 * b1), 0, 1)
    zx = N1[..., 0] * a1
    zy = N1[..., 1] * a1
    N = cv2.remap(N, xx + zx * 60, yy + zy * 60, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # światło na lodzie: chłodne z góry z lewej, czerwień i biel logo od środka
    kat = -.9 + .5 * math.sin(.5 * t)
    lx, ly = math.cos(kat - 1.2), math.sin(kat - 1.2)
    bl = np.clip(-(zx * lx + zy * ly) * 2.6, 0, 1.6)
    br = np.clip((zx * lx + zy * ly) * 1.6, 0, .6)
    chl = np.array([.62, .80, 1.0], 'float32')
    osw = float(prog(1.8, 3.4, t))
    lok = LUNA * osw
    ob = N * (1 - .55 * lod[..., None]) + (lod * (.085 + .12 * sz1) + .46 * bl * (.4 + .6 * a1))[..., None] * chl
    ob = ob - (.10 * br * lod)[..., None]
    ob = ob + (lod + 1.3 * bl)[..., None] * lok * 1.5
    # czoło rosnącego lodu iskrzy
    cz = np.exp(-np.clip(t - T1, 0, 9) / .10) * (t > T1) * np.clip(G1s * 1.4, 0, 1)
    ob += (cz * .55)[..., None] * np.array([.75, .9, 1.], 'float32')
    # ciemne, czyste szkło w kształcie logo, zanim zamarznie
    ods = prog(.5, 1.6, t) * caly
    ob = ob * (1 - .45 * ods[..., None] * (1 - b2[..., None]))
    # zamarznięte logo: kolorowy lód z igłami w środku
    n2x, n2y = N2[..., 0], N2[..., 1]
    s = np.clip(-(n2x * lx + n2y * ly), 0, 2)
    ci = np.clip((n2x * lx + n2y * ly), 0, 1.2)
    ig = np.clip(G2s, 0, 1)
    L = CZY * (.70 + .36 * ig + .10 * kn)[..., None] * (1 - .22 * ci)[..., None] + (.16 * s ** 1.3 + .030 * ig)[..., None] * np.array([.80, .92, 1.], 'float32')
    ka = np.clip(np.maximum(b2, a2 * np.clip(ig * 1.5, 0, 1)), 0, 1)[..., None] * kr
    ob = ob * (1 - ka) + L * ka
    cz2 = np.exp(-np.clip(t - T2, 0, 9) / .12) * (t > T2) * ig * caly
    ob += (cz2 * .8)[..., None] * np.array([.8, .93, 1.], 'float32')
    # smuga światła po gotowym lodzie
    q = (t - 4.35) / 1.0
    if 0 < q < 1:
        g = np.exp(-(((xx * .86 + yy * .5) - (150 + 1500 * q)) / 62) ** 2)
        ob += (g * (.10 + .55 * s + .25 * bl) * np.maximum(caly, .55 * lod))[..., None] * np.array([.9, .97, 1.], 'float32')
    ob = ob * WIN
    ob += .10 * rozmyj(np.clip(ob - .7, 0, 4), 9) + .10 * rozmyj(np.clip(ob - .55, 0, 4), 36)
    ob = kamera(ob, 1.085 - .06 * wyjscie(t, 0, SEK))
    return ton(ob, 1.35, i)


WIN = winieta(.4)

if __name__ == '__main__':
    film('20-mroz', klatka, SEK, 6.8)
