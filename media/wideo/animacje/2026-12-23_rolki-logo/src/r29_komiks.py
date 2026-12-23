"""29 Komiks: trzy kadry (BACH! ŁUP! TRZASK!), wybuch na całą stronę i logo jak na okładce zeszytu."""
from silnik import *
import json

SEK = 7.0
k, x, y = polozenie()
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(29)
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], 'float32')
CZER, CIEM, ZOL, POM, CZA, KREM, NIEB = map(hexa, ('DA2E2E', 'AE1C20', 'FFCB2B', 'F59A1C', '161314', 'F5EDDA', '2B3A55'))
KO = json.loads((TU / 'komiks.json').read_text())   # litery Bangers (SIL OFL 1.1) jako ścieżki
el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))


def gruby(m, n):
    """Kształt powiększony o n px z miękką krawędzią."""
    return np.clip(n + .5 - np.maximum(-odl(m), 0) + (m > .5), 0, 1).astype('float32')


def raster(w, h, s=15., kat=.42, x0=0., y0=0.):
    """Raster drukarski: pole 0..1, kropka powstaje tam, gdzie pole < gęstość."""
    v, u = np.mgrid[0:h, 0:w].astype('float32')
    u, v = u - x0, v - y0
    a = (u * math.cos(kat) + v * math.sin(kat)) * 2 * math.pi / s
    b = (-u * math.sin(kat) + v * math.cos(kat)) * 2 * math.pi / s
    return .5 - .25 * (np.cos(a) + np.cos(b))


def kropki(R, g, ostr=6.):
    return np.clip((g - R) * ostr + .5, 0, 1) * (g > .02)


def klad(ob, m, c):
    m = m[..., None]
    return ob * (1 - m) + c * m


def promienie(w, h, cx, cy, n, r0, r1, ziarno, sz=.5):
    """Linie pędu zbiegające się do środka: trójkąty o losowej grubości i długości."""
    g = np.random.default_rng(ziarno)
    o = np.zeros((h, w), 'uint8')
    R = math.hypot(w, h) * 1.2
    for j in range(n):
        a = 2 * math.pi * (j + g.uniform(-.4, .4)) / n
        d = sz * 2 * math.pi / n * g.uniform(.25, 1.1)
        q = g.uniform(r0, r1)
        p = [(cx + q * math.cos(a), cy + q * math.sin(a)), (cx + R * math.cos(a - d), cy + R * math.sin(a - d)), (cx + R * math.cos(a + d), cy + R * math.sin(a + d))]
        cv2.fillPoly(o, [np.round(np.array(p) * 16).astype('int32')], 255, cv2.LINE_AA, 4)
    return o.astype('float32') / 255


def wybuch(w, h, cx, cy, rx, ry, n, gl, ziarno):
    """Kolczasty dymek."""
    g = np.random.default_rng(ziarno)
    p = []
    for j in range(2 * n):
        a = math.pi * j / n + g.uniform(-.25, .25) * math.pi / n
        q = (1 + g.uniform(-.06, .16)) if j % 2 == 0 else (gl + g.uniform(-.05, .05))
        p.append((cx + rx * q * math.cos(a), cy + ry * q * math.sin(a)))
    o = np.zeros((h, w), 'uint8')
    cv2.fillPoly(o, [np.round(np.array(p) * 16).astype('int32')], 255, cv2.LINE_AA, 4)
    return o.astype('float32') / 255


def naklej(ob, sp, cx, cy, s, kat=0.):
    """Naklejka RGBA (mnożona przez krycie) w skali s, obrócona, środek w (cx, cy)."""
    if s <= .01:
        return ob
    h, w = sp.shape[:2]
    A = cv2.getRotationMatrix2D((w / 2, h / 2), kat, s)
    A[0, 2] += cx - w / 2
    A[1, 2] += cy - h / 2
    q = cv2.warpAffine(sp, A, (ob.shape[1], ob.shape[0]), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR)
    return ob * (1 - q[..., 3:]) + q[..., :3]


def slowo(tx, szer, kol=ZOL, kol2=POM):
    """Napis dźwiękonaśladowczy: wypełnienie z rastrem, obrys, gruby cień."""
    a, b, c, d = KO[tx]['box']
    s = szer / (c - a)
    w, h = int(szer + 150), int((d - b) * s + 150)
    m = maska(KO[tx]['d'], s, 60 - a * s, 60 - b * s, 1, w, h)
    o = gruby(m, 11)
    ci = np.zeros_like(o)
    for j in range(0, 26, 2):
        ci = np.maximum(ci, cv2.warpAffine(o, np.array([[1, 0, j], [0, 1, j * 1.05]], 'float32'), (w, h)))
    bi = gruby(np.maximum(ci, o), 8)
    v = np.mgrid[0:h, 0:w][0].astype('float32')
    ob = np.zeros((h, w, 3), 'float32')
    ob = klad(ob, bi, np.ones(3, 'float32'))
    ob = klad(ob, ci, CZA)
    f = klad(np.ones((h, w, 3), 'float32') * kol, kropki(raster(w, h, 13), 1.15 * (v - 60) / (h - 150) - .22), kol2)
    pl = np.clip(m - cv2.warpAffine(m, np.array([[1, 0, 5], [0, 1, 6]], 'float32'), (w, h)), 0, 1)
    f = klad(f, pl, np.ones(3, 'float32'))
    ob = klad(ob, m, f)
    return np.dstack([ob, np.maximum(bi, ci)]).astype('float32')


# ---- pięści z logo w dużym zbliżeniu
P_A = np.array([(80, 85), (100, 66), (150, 76), (200, 100), (212, 195), (300, 265), (400, 310), (580, 366), (500, 560), (330, 455), (200, 330), (110, 262), (50, 235), (30, 212), (24, 190)]) / 1.3 + (340, 160)
P_B = np.array([(420, 205), (418, 130), (440, 95), (530, 66), (590, 100), (614, 185), (585, 235), (505, 282), (505, 330), (280, 450), (127, 560), (45, 365), (325, 268)]) / 1.3 + (340, 160)


def piesc(P, S, x0, y0, w, h):
    m = [maska(sciezka(i), S, -x0 * S, -y0 * S, 1, w, h) for i in ('piesci-biale', 'piesci-czerwone')]
    f = np.zeros((h, w), 'uint8')
    cv2.fillPoly(f, [np.round((P - (x0, y0)) * S * 16).astype('int32')], 255, cv2.LINE_AA, 4)
    f = f.astype('float32') / 255
    ob_ = np.clip(cv2.GaussianBlur(cv2.dilate(f, el(int(5 * S))), (0, 0), 1), 0, 1)
    b, c = m[0] * ob_, m[1] * ob_
    f = np.maximum(np.maximum(f, b), c)
    zew = gruby(f, 9)
    ram = gruby(f, 20)
    v, u = np.mgrid[0:h, 0:w].astype('float32')
    o = klad(np.zeros((h, w, 3), 'float32'), ram, np.ones(3, 'float32'))
    o = klad(o, zew, CZA)
    cie = kropki(raster(w, h, 14), .62 * np.exp(-np.maximum(odl(1 - np.clip(b + c, 0, 1)), 0) / 34) * (f > .5))
    o = klad(o, cie * f, hexa('6E1518'))
    o = klad(o, c, CZER)
    o = klad(o, b, np.ones(3, 'float32'))
    return np.dstack([o, ram]).astype('float32')


FA = piesc(P_A, 3.0, 340, 180, 760, 760)
FB = piesc(P_B, 2.9, 600, 185, 760, 620)


def ringel(S, w, h):
    """Narożnik ringu z logo."""
    m = maska(sciezka('ring'), S, -36 * S, -268 * S, 1, w, h)
    t_ = maska(sciezka('obwodka'), S, -36 * S, -268 * S, 1, w, h)
    m = m * (1 - t_)
    o = klad(np.zeros((h, w, 3), 'float32'), gruby(m, 22), np.ones(3, 'float32'))
    o = klad(o, gruby(m, 11), CZA)
    v = np.mgrid[0:h, 0:w][0].astype('float32')
    f = klad(np.ones((h, w, 3), 'float32') * CZER, kropki(raster(w, h, 14), 1.2 * v / h - .35), CIEM)
    o = klad(o, m, f)
    return np.dstack([o, gruby(m, 22)]).astype('float32')


FC = ringel(1.75, 480, 610)

# ---- kadry: wielokąt, tło, chwila wejścia, skąd wjeżdża
KAD = [
    dict(p=[(38, 70), (1042, 70), (1042, 585), (38, 672)], t=-.30, zz=(-1, -.2)),
    dict(p=[(38, 706), (1042, 619), (1042, 1190), (38, 1262)], t=.52, zz=(1, .1)),
    dict(p=[(38, 1296), (1042, 1224), (1042, 1850), (38, 1850)], t=1.24, zz=(-.2, 1)),
]
RA = raster(W, H, 17)


def tlo_kadru(j):
    if j == 0:
        c = (700., 330.)
        g = np.clip(np.hypot(xx - c[0], yy - c[1]) / 900, 0, 1)
        o = klad(np.ones((H, W, 3), 'float32') * ZOL, kropki(RA, 1.15 * g - .18), POM)
        o = klad(o, promienie(W, H, *c, 74, 300, 560, 1), CZER)
    elif j == 1:
        c = (380., 930.)
        g = np.clip(np.hypot(xx - c[0], yy - c[1]) / 900, 0, 1)
        o = klad(np.ones((H, W, 3), 'float32') * CZER, kropki(RA, 1.2 * g - .15), CIEM)
        o = klad(o, promienie(W, H, *c, 84, 330, 620, 2, .42), KREM)
    else:
        c = (300., 1560.)
        g = np.clip(np.hypot(xx - c[0], yy - c[1]) / 900, 0, 1)
        o = klad(np.ones((H, W, 3), 'float32') * KREM, kropki(RA, 1.1 * g - .12), hexa('E9C98C'))
        o = klad(o, promienie(W, H, *c, 66, 360, 640, 3, .46), CZA)
    return o


for j, K in enumerate(KAD):
    m = np.zeros((H, W), 'uint8')
    cv2.fillPoly(m, [np.round(np.array(K['p']) * 16.).astype('int32')], 255, cv2.LINE_AA, 4)
    K['m'] = m.astype('float32') / 255
    K['ram'] = gruby(K['m'], 9)
    K['tlo'] = tlo_kadru(j)
SL = [slowo('BACH!', 500), slowo('ŁUP!', 440, np.ones(3, 'float32'), hexa('FFD9A0')), slowo('TRZASK!', 640)]
PAP = np.ones((H, W, 3), 'float32') * KREM
PAP = klad(PAP, kropki(raster(W, H, 11, .3), .16 * np.ones((H, W), 'float32')), hexa('E6D9BC'))


def skok(t, a, d=.30):
    """0..1 z przestrzałem, jak uderzenie pieczątki."""
    u = (t - a) / d
    return 0. if u <= 0 else 1 - math.exp(-5 * u) * math.cos(7.5 * u)


def pyk(t, a, s0, d=.16):
    """Wyskakuje od razu w skali s0 i dochodzi do 1 z małym przestrzałem."""
    u = (t - a) / d
    return 0. if u <= 0 else 1 - (1 - s0) * math.exp(-3.2 * u) * math.cos(3.4 * u)


def strona(t):
    ob = PAP.copy()
    for j, K in enumerate(KAD):
        a = t - K['t']
        if a <= 0:
            continue
        q = 1 - wyjscie(a, 0, .20)
        dx, dy = K['zz'][0] * 1150 * q, K['zz'][1] * 1150 * q
        ud = K['t'] + .20                          # chwila ciosu
        ws = 20 * math.exp(-max(t - ud, 0) / .10) * (t > ud)
        sx, sy = ws * math.sin(70 * t), ws * math.cos(57 * t)
        z = 1.0 + .05 * (t - K['t'])
        c = K['tlo']
        A = np.array([[z, 0, 540 * (1 - z)], [0, z, yc(K) * (1 - z)]], 'float32')
        c = cv2.warpAffine(c, A, (W, H), borderMode=cv2.BORDER_REPLICATE)
        w = wyjscie(t, ud - .10, ud + .12)
        if j == 0:
            c = naklej(c, FA, 700 + 620 * (1 - w) + sx - 24 * (t - ud), 455 + 260 * (1 - w) + sy, 1.02 + .5 * (1 - w))
            c = naklej(c, SL[0], 345, 205, 1.0 * skok(t, ud + .02), 9 + 2 * math.sin(3 * t))
        elif j == 1:
            c = naklej(c, FB, 330 - 620 * (1 - w) + sx + 24 * (t - ud), 1010 + 200 * (1 - w) + sy, 1.05 + .5 * (1 - w))
            c = naklej(c, SL[1], 800, 800, 1.0 * skok(t, ud + .02), -8 + 2 * math.sin(3 * t + 1))
        else:
            c = naklej(c, FC, 300 + sx * 1.2, 1600 + 300 * (1 - w) + sy, 1.0 + .4 * (1 - w), 4)
            c = naklej(c, SL[2], 690, 1385, .98 * skok(t, ud + .02), 6 + 2 * math.sin(3 * t + 2))
        B = np.array([[1, 0, dx], [0, 1, dy]], 'float32')
        m, rm = (K['m'], K['ram']) if q < .002 else (cv2.warpAffine(v, B, (W, H)) for v in (K['m'], K['ram']))
        if q >= .002:
            c = cv2.warpAffine(c, B, (W, H), borderMode=cv2.BORDER_REPLICATE)
        ob = klad(klad(ob, rm, CZA), m, c)
    return ob


def yc(K):
    return float(np.mean([p[1] for p in K['p']]))


# ---- finał: promienie, wybuch, logo z grubym konturem i rastrem
KT, RO = np.arctan2(yy - 800, xx - 540), np.hypot(xx - 540, yy - 800)
NP = 15


def okladka_tlo(t):
    a = (KT + 2 * math.pi / NP * t / 6.) * NP
    s = np.clip(np.sin(a) * RO / NP * .8 + .5, 0, 1)
    ob = CZER + (CIEM - CZER) * s[..., None]
    g = np.clip(RO / 1150 - .30 + .05 * math.sin(2 * math.pi * t / 3), 0, 1)
    return klad(ob, kropki(RA, .95 * g), hexa('5E1014'))


def dymek(rx, ry, n, gl, z, c1, c2):
    w, h = 1500, 1900
    m = wybuch(w, h, 750, 950, rx, ry, n, gl, z)
    R = raster(w, h, 17)
    v, u = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot((u - 750) / rx, (v - 950) / ry)
    o = klad(np.zeros((h, w, 3), 'float32'), gruby(m, 12), CZA)
    ci = cv2.warpAffine(gruby(m, 12), np.array([[1, 0, 20], [0, 1, 24]], 'float32'), (w, h))
    al = np.maximum(gruby(m, 12), ci)
    o = klad(klad(np.zeros((h, w, 3), 'float32'), al, CZA), m, klad(np.ones((h, w, 3), 'float32') * c1, kropki(R, 1.35 * d - .52), c2))
    return np.dstack([o, al]).astype('float32')


D1, D2 = dymek(545, 640, 17, .80, 4, ZOL, POM), dymek(455, 520, 15, .84, 9, np.ones(3, 'float32'), hexa('FFE9A8'))
CC = np.clip(np.maximum(M['ring'] * (1 - M['obwodka']), np.maximum(M['reksio'], M['piesci-czerwone'] * (1 - M['reksio']))), 0, 1)
BB = np.clip(np.maximum(np.maximum(M['rama'] * (1 - M['tarcza']), M['fight-team']), M['piesci-biale']) * (1 - M['reksio']) * (1 - CC), 0, 1)


def znak():
    al = np.clip(M['ALL'], 0, 1)
    pel = np.maximum(al, M['obwodka'])
    kon = gruby(pel, 13)
    ci = np.zeros_like(kon)
    for j in range(0, 25, 2):
        ci = np.maximum(ci, cv2.warpAffine(kon, np.array([[1, 0, j * .8], [0, 1, j]], 'float32'), (W, H)))
    o = klad(np.zeros((H, W, 3), 'float32'), ci, CZA)
    o = klad(o, kon, CZA)
    R = raster(W, H, 12)
    ta = np.clip(M['tarcza'], 0, 1) * (1 - BB) * (1 - CC)
    o = klad(o, ta * kropki(R, .55 * np.clip((yy - 700) / 420, 0, 1) + .16 * np.clip((xx - 540) / 260, 0, 1)), hexa('5B1417'))
    # litery: ciemniejszy raster od dołu, wszystko nadal w kolorze znaku
    gr = np.zeros((H, W), 'float32')
    ys = np.nonzero(M['reksio'].max(1) > .5)[0]
    gr = np.maximum(gr, M['reksio'] * (.85 * (yy - ys[0]) / np.ptp(ys) - .28))
    rn = M['ring'] * (1 - M['obwodka']) * (1 - M['reksio'])
    yr = np.nonzero(rn.max(1) > .5)[0]
    gr = np.maximum(gr, rn * (.75 * (yy - yr[0]) / np.ptp(yr) - .22))
    o = klad(o, CC, klad(np.ones((H, W, 3), 'float32') * CZER, kropki(R, gr), CIEM))
    pl = np.clip(M['reksio'] - cv2.warpAffine(M['reksio'], np.array([[1, 0, 3.5], [0, 1, 4.5]], 'float32'), (W, H)), 0, 1)
    o = klad(o, pl, hexa('FF9A8A'))
    o = klad(o, BB, np.ones(3, 'float32'))
    return np.dstack([o, np.maximum(ci, kon)]).astype('float32')


FRONT = wybuch(1500, 1900, 750, 950, 545, 640, 17, .80, 4)      # czoło wybuchu bez konturu: papier, żółty, czerwień, bez zbędnych mignięć
ZN = znak()
ZN = np.roll(ZN, round(H / 2 - CY), 0)             # środek znaku w środku naklejki
GW = []
for j in range(16):
    a = 2 * math.pi * (j + r.uniform(-.3, .3)) / 16
    GW.append((a, r.uniform(700, 1250), r.uniform(.20, .55), r.uniform(-200, 200), j % 3))


def gwiazdka(c):
    m = wybuch(170, 170, 85, 85, 66, 66, 5, .46, 3)
    o = klad(klad(np.zeros((170, 170, 3), 'float32'), gruby(m, 9), CZA), m, c)
    return np.dstack([o, gruby(m, 9)]).astype('float32')


GS = [gwiazdka(c) for c in (ZOL, np.ones(3, 'float32'), CZER)]
FALA = [cv2.GaussianBlur(np.random.default_rng(j).normal(0, 1, (H // 8, W // 8, 2)).astype('float32'), (0, 0), 3.2) for j in range(4)]
FALA = [cv2.resize(f / f.std() * .9, (W, H), interpolation=cv2.INTER_CUBIC) for f in FALA]
ZIARNO = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('float32'), (0, 0), .8) * .030
TW = 2.18                                          # wybuch na całą stronę


def druk(ob, i):
    """Kreska lekko „żyje” jak w animacji rysunkowej, do tego papier i przesunięta czerwona farba."""
    f = FALA[(i // 5) % 4]
    ob = cv2.remap(ob.astype('float32'), xx + f[..., 0], yy + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ob[..., 0] = np.roll(ob[..., 0], 2, 1)
    ob = ob * (1 + ZIARNO)[..., None] * np.array([1., .992, .97], 'float32')
    ob *= (1 - .13 * np.clip(np.hypot((xx - 540) / 800, (yy - 960) / 1250) - .55, 0, 1))[..., None]
    return (np.clip(ob, 0, 1) * 255 + .5).astype('uint8')


def klatka(t, i):
    if t < TW + .46:
        ob = strona(t)
        dr = 0.
        if dr > .3:
            ob = cv2.warpAffine(ob, np.array([[1, 0, dr * math.sin(80 * t)], [0, 1, dr * math.cos(67 * t)]], 'float32'), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if t >= TW:
        q = min((t - TW) / .46, 1) ** .8
        tl = okladka_tlo(t)
        if q < 1:                                  # kolczasty front odsłania okładkę
            s = .02 + 2.3 * q
            f = cv2.warpAffine(FRONT, np.array([[s, 0, 540 - 750 * s], [0, s, 800 - 950 * s]], 'float32'), (W, H))
            s *= .95
            f2 = cv2.warpAffine(FRONT, np.array([[s, 0, 540 - 750 * s], [0, s, 800 - 950 * s]], 'float32'), (W, H))
            ob = klad(ob, f, ZOL)
            ob = klad(ob, f2, tl)
        else:
            ob = tl
        # odłamki i gwiazdki
        for a, v, sk, om, c in GW:
            u = t - TW - .72
            if u > 0:
                d = v * (1 - math.exp(-2.6 * u)) + 10 * u
                ob = naklej(ob, GS[c], 540 + d * math.cos(a) * .72, 800 + d * math.sin(a) + 26 * u, sk * min(u * 8, 1) * 1.5, om * (1 - math.exp(-2 * u)) + 8 * math.sin(2 * t + a))
        od = .022 * math.sin(2.4 * (t - 3))
        ob = naklej(ob, D1, 540, 800, pyk(t, TW + .42, .62) * (1 + od), 2.6 * math.sin(.8 * t))
        ob = naklej(ob, D2, 540, 800, pyk(t, TW + .42, .62) * (1 - od), -2.2 * math.sin(.9 * t + 1))
        u = (t - TW - .72) / .10
        if u > 0:
            s = pyk(t, TW + .72, 1.16, .12)
            tr = 3 * math.exp(-max(t - TW - .82, 0) / .10) * (u > 1)
            ob = naklej(ob, ZN, 540 + tr * math.sin(75 * t), CY - 50 + tr * math.cos(63 * t) + 50, s * (1 + .008 * math.sin(2.4 * t)), 7 * (1 - min(u, 1)) + .5 * math.sin(1.3 * t))
    return druk(ob, i)


def samo(t, i):
    ob = okladka_tlo(t)
    f = 2 * math.pi * t / 6
    ob = naklej(ob, D1, 540, 860, 1.0 + .02 * math.sin(2 * f), 2.6 * math.sin(f))
    ob = naklej(ob, D2, 540, 860, 1.0 - .02 * math.sin(2 * f), -2.2 * math.sin(f + 1))
    return druk(ob, i)


if __name__ == '__main__':
    start('29-komiks', klatka, SEK, 6.0, samo, 'komiks')
