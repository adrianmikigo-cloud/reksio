"""19 Gra: automat z lat 80. Runda 1, trzy ciosy, K.O., a potem logo przechodzi z wielkich pikseli do pełnej ostrości."""
from silnik import *

SEK = 8.0
PX = 8
w, h = W // PX, H // PX                            # 135 x 240 dużych pikseli
k, x, y = polozenie()
pel, pk = logo('reksio_logo_primary_ciemne-tlo', k, x, y)

LIT = {
    'A': '01110 10001 10001 11111 10001 10001 10001', 'C': '01111 10000 10000 10000 10000 10000 01111', 'D': '11110 10001 10001 10001 10001 10001 11110',
    'I': '111 010 010 010 010 010 111', 'J': '00111 00010 00010 00010 00010 10010 01100', 'K': '10001 10010 10100 11000 10100 10010 10001',
    'L': '10000 10000 10000 10000 10000 10000 11111', 'N': '10001 11001 10101 10101 10011 10001 10001', 'O': '01110 10001 10001 10001 10001 10001 01110',
    'P': '11110 10001 10001 11110 10000 10000 10000', 'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110',
    'T': '11111 00100 00100 00100 00100 00100 00100', 'U': '10001 10001 10001 10001 10001 10001 01110', 'W': '10001 10001 10001 10101 10101 11011 10001',
    'Y': '10001 10001 01010 00100 00100 00100 00100', 'Z': '11111 00001 00010 00100 01000 10000 11111', 'E': '11111 10000 10000 11110 10000 10000 11111', 'G': '01111 10000 10000 10011 10001 10001 01111',
    '1': '010 110 010 010 010 010 111', '0': '01110 10011 10011 10101 11001 11001 01110', '2': '01110 10001 00001 00110 01000 10000 11111', '3': '11110 00001 00001 01110 00001 00001 11110',
    '4': '10010 10010 10010 11111 00010 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110', '6': '01110 10000 11110 10001 10001 10001 01110', '7': '11111 00001 00010 00100 00100 00100 00100',
    '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00001 01110', '!': '1 1 1 1 1 0 1', '.': '0 0 0 0 0 0 1', ' ': '000 000 000 000 000 000 000', 'Ś': '01111 10000 10000 01110 00001 00001 11110',
}
B = {'biel': (236, 236, 230), 'czer': (218, 46, 46), 'ciemn': (124, 20, 26), 'czarn': (20, 20, 24), 'skor': (226, 166, 122), 'skc': (176, 112, 80), 'zolt': (250, 204, 72), 'gran': (28, 26, 48), 'szar': (112, 112, 124), 'nieb': (74, 96, 170), 'niec': (42, 54, 108)}


def tekst(c, s, cx, gy, kol, z=1, cien=(12, 10, 18)):
    """Napis z pikselowych liter 5x7, wyśrodkowany na cx; z to powiększenie."""
    gl = [[[int(q) for q in rz] for rz in LIT[a].split()] for a in s]
    dl = sum(len(g[0]) + 1 for g in gl) - 1
    X = int(round(cx - dl * z / 2))
    for a, g in zip(s, gl):
        g = np.array(g, 'uint8')
        if a == 'Ś':
            g = np.vstack([[[0, 0, 0, 1, 0], [0, 0, 1, 0, 0]], g]).astype('uint8')
        m = np.kron(g, np.ones((z, z), 'uint8')) > 0
        for (ox, oy), kk in (((z if z > 1 else 1, z if z > 1 else 1), cien), ((0, 0), kol)):
            Y0 = gy + oy - (2 * z if a == 'Ś' else 0)
            X0 = X + ox
            a0, b0 = max(0, -Y0), max(0, -X0)
            wy = c[max(Y0, 0):Y0 + m.shape[0], max(X0, 0):X0 + m.shape[1]]
            mm = m[a0:a0 + wy.shape[0], b0:b0 + wy.shape[1]]
            if wy.size and mm.size:
                wy[mm] = kk
        X += (len(gl[0][0]) * 0 + g.shape[1] + 1) * z


def pr(c, x0, y0, x1, y1, kol):
    x0, y0, x1, y1 = [int(round(q)) for q in (x0, y0, x1, y1)]
    c[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = kol


def duszek(poza, pal, faza=0):
    """Zawodnik 56x72 patrzący w prawo. Poza: gard, prosty, sierp, cios (dostał), lezy."""
    c = np.zeros((72, 64, 3), 'uint8')
    MAG = (255, 0, 255)
    c[:] = MAG
    sk, skc, sp, spc, rek, rekc, wl = pal
    b = faza                                       # kołysanie
    ox = {'gard': 0, 'prosty': 5, 'sierp': 4, 'cios': -5}.get(poza, 0)
    X, Y = 22, 71
    # nogi i buty
    pr(c, X - 9, Y - 22, X - 2, Y - 5, skc); pr(c, X - 11, Y - 6, X - 1, Y, B['czarn']); pr(c, X - 11, Y - 7, X - 2, Y - 5, B['biel'])
    pr(c, X + 4, Y - 22, X + 11, Y - 5, sk); pr(c, X + 4, Y - 6, X + 15, Y, B['czarn']); pr(c, X + 4, Y - 7, X + 11, Y - 5, B['biel'])
    # spodenki
    pr(c, X - 10, Y - 34 + b, X + 12, Y - 19, sp); pr(c, X - 10, Y - 34 + b, X - 6, Y - 19, spc); pr(c, X - 10, Y - 35 + b, X + 12, Y - 32 + b, B['biel']); pr(c, X + 8, Y - 31 + b, X + 10, Y - 19, B['biel'])
    X2, Y2 = X + ox, Y + b
    # tułów
    pr(c, X2 - 9, Y2 - 55, X2 + 10, Y2 - 35, sk); pr(c, X2 - 9, Y2 - 55, X2 - 5, Y2 - 35, skc); pr(c, X2 + 1, Y2 - 49, X2 + 9, Y2 - 48, skc); pr(c, X2 + 2, Y2 - 42, X2 + 8, Y2 - 41, skc)
    # głowa
    gx = X2 + (-4 if poza == 'cios' else 1)
    gy = Y2 - 56 - (2 if poza == 'cios' else 0)
    pr(c, gx - 5, gy - 13, gx + 9, gy + 1, sk); pr(c, gx - 5, gy - 13, gx - 2, gy + 1, skc); pr(c, gx - 6, gy - 15, gx + 9, gy - 9, wl); pr(c, gx - 6, gy - 12, gx - 2, gy - 4, wl)
    if poza == 'cios':
        pr(c, gx + 4, gy - 7, gx + 8, gy - 6, B['czarn']); pr(c, gx + 5, gy - 3, gx + 9, gy - 1, B['ciemn'])
    else:
        pr(c, gx + 5, gy - 8, gx + 7, gy - 5, B['czarn']); pr(c, gx + 4, gy - 9, gx + 9, gy - 8, wl); pr(c, gx + 6, gy - 2, gx + 9, gy - 1, skc)

    def reka(ax, ay, bx, by, r_, kk, kc):
        n = 24
        for j in range(n):
            q = j / (n - 1)
            u, v = ax + (bx - ax) * q, ay + (by - ay) * q
            pr(c, u - 2, v - 2, u + 3, v + 3, skc if kk is rekc else sk)
        pr(c, bx - r_, by - r_ + 1, bx + r_ + 1, by + r_, kk); pr(c, bx - r_ + 1, by - r_, bx + r_, by + r_ + 1, kk)
        pr(c, bx - r_ + 1, by + r_ - 2, bx + r_, by + r_, kc); pr(c, bx + 0, by - r_ + 1, bx + 2, by - r_ + 3, B['biel'])
    bark = (X2 + 2, Y2 - 51)
    if poza == 'gard':
        reka(X2 + 6, Y2 - 49, X2 + 13, Y2 - 52, 5, rekc, spc); reka(*bark, X2 + 19, Y2 - 57, 5, rek, rekc)
    elif poza == 'prosty':
        reka(X2 + 6, Y2 - 48, X2 + 10, Y2 - 53, 5, rekc, spc); reka(*bark, X2 + 31, Y2 - 60, 6, rek, rekc)
    elif poza == 'sierp':
        reka(X2 + 6, Y2 - 48, X2 + 10, Y2 - 53, 5, rekc, spc); reka(*bark, X2 + 26, Y2 - 66, 6, rek, rekc)
    elif poza == 'cios':
        reka(X2 + 6, Y2 - 48, X2 + 15, Y2 - 40, 5, rekc, spc); reka(*bark, X2 + 12, Y2 - 34, 5, rek, rekc)
    m = ~(c == np.array(MAG, 'uint8')).all(-1)
    # czarny kontur
    o = cv2.dilate(m.astype('uint8'), np.ones((3, 3), 'uint8')) > 0
    c[~m] = (14, 12, 18)
    if poza == 'lezy':
        c, o = np.rot90(c, 1), np.rot90(o, 1)
    return c, o


P1 = (B['skor'], B['skc'], B['czer'], B['ciemn'], B['czer'], B['ciemn'], (44, 30, 26))
P2 = ((198, 142, 104), (150, 98, 72), B['nieb'], B['niec'], B['nieb'], B['niec'], (22, 20, 24))
DUSZ = {(n, p, f): duszek(p, P1 if n == 1 else P2, f) for n in (1, 2) for p in ('gard', 'prosty', 'sierp', 'cios', 'lezy') for f in (0, 1)}


def wklej(c, sp, X, Y, lustro=False, kat=0.):
    a, o = sp
    if lustro:
        a, o = a[:, ::-1], o[:, ::-1]
    if kat:
        M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), kat, 1)
        a = cv2.warpAffine(a, M, a.shape[1::-1], flags=cv2.INTER_NEAREST)
        o = cv2.warpAffine(o.astype('uint8'), M, o.shape[1::-1], flags=cv2.INTER_NEAREST) > 0
    X, Y = int(round(X)), int(round(Y))
    x0, y0 = max(X, 0), max(Y, 0)
    x1, y1 = min(X + a.shape[1], w), min(Y + a.shape[0], h)
    if x1 <= x0 or y1 <= y0:
        return
    q = o[y0 - Y:y1 - Y, x0 - X:x1 - X]
    c[y0:y1, x0:x1][q] = a[y0 - Y:y1 - Y, x0 - X:x1 - X][q]


r = np.random.default_rng(8)
PODL = 172                                         # linia stóp


def scena():
    c = np.zeros((h, w, 3), 'uint8')
    c[:] = (13, 11, 24)
    for j in range(6):
        c[40 + 12 * j:52 + 12 * j] = (13 + 3 * j, 11 + 2 * j, 24 + 5 * j)
    # widownia
    for rz in range(7):
        yb = 74 + rz * 7
        for q in range(-1, 24):
            X = q * 6 + (rz % 2) * 3 + int(r.integers(-1, 2))
            g = 24 + rz * 5 + int(r.integers(-5, 6))
            kk = (g, int(g * .9), int(g * 1.35))
            pr(c, X, yb, X + 4, yb + 4, kk); pr(c, X - 1, yb + 4, X + 5, yb + 8, tuple(int(v * .75) for v in kk))
    # lampy
    for X in (20, 54, 80, 114):
        pr(c, X - 6, 30, X + 7, 33, (60, 58, 70)); pr(c, X - 5, 33, X + 6, 35, (250, 240, 200))
    # ring: mata, fartuch, narożniki, liny
    for yy_ in range(150, 188):
        s = (yy_ - 150) / 38
        c[yy_, max(0, int(10 - 14 * s)):min(w, int(w - 10 + 14 * s))] = (182 - int(20 * s), 178 - int(20 * s), 172 - int(18 * s))
    for X in range(-10, 150, 18):
        for yy_ in range(150, 188):
            u = int(67 + (X - 67) * (1 + .22 * (yy_ - 150) / 38))
            if 0 <= u < w and 12 < u < w - 12:
                c[yy_, u] = (160, 156, 152)
    pr(c, 0, 188, w, 191, (232, 230, 224)); pr(c, 0, 191, w, 214, B['czer']); pr(c, 0, 210, w, 214, B['ciemn'])
    pr(c, 0, 214, w, h, (12, 10, 16))
    for j, kk in enumerate((B['czer'], B['biel'], B['czer'])):
        Y = 112 + 13 * j
        pr(c, 8, Y, w - 8, Y + 2, kk); pr(c, 8, Y + 2, w - 8, Y + 3, (40, 30, 40))
    for X, kk in ((4, B['czer']), (w - 11, B['nieb'])):
        pr(c, X, 104, X + 7, 154, (70, 68, 80)); pr(c, X + 1, 104, X + 3, 154, (120, 118, 130))
        for j in range(3):
            pr(c, X - 1, 109 + 13 * j, X + 8, 117 + 13 * j, kk)
    return c


SCENA = scena()
FLESZ = [(r.uniform(0, 8), int(r.integers(2, w - 2)), int(r.integers(74, 104))) for _ in range(46)]
#        uderzenie P1: chwila, poza, życie rywala po ciosie
CIOSY = [(1.52, 'prosty', .74), (2.02, 'prosty', .50), (2.52, 'sierp', .0)]
KO = 2.52
LOGO_T = 4.05
STOP = [(4.05, 8 * PX // 8 * 3), (4.55, 16), (4.95, 8), (5.30, 4), (5.62, 2), (5.90, 1)]


def gra(t):
    """Klatka gry w dużych pikselach; ruch co 1/15 s jak w starym automacie."""
    t = math.floor(t * 15) / 15 + 1e-6
    c = SCENA.copy()
    for f, X, Y in FLESZ:
        q = (t + f) % 2.6
        if q < .14:
            pr(c, X, Y, X + 2, Y + 2, (250, 250, 240))
        elif q < .27:
            pr(c, X, Y, X + 1, Y + 1, (140, 140, 150))
    f1, f2 = int(t * 4) % 2, int(t * 4 + 1) % 2
    wej = min(t / .55, 1)
    a, b = -50 + 63 * wej, w + 4 - 84 * wej        # lewy brzeg duszków
    p1, p2, oy, kat = 'gard', 'gard', 0, 0.
    a += 2 * math.sin(3.1 * t)
    b += 2 * math.sin(2.7 * t + 1)
    zyc = 1.
    for t0, po, zz in CIOSY:
        q = t - t0
        if -.14 < q < .17:
            p1 = po
            a += 7 if po == 'prosty' else 11
        if 0 <= q < .32:
            p2 = 'cios'
            b += 5 * math.exp(-q / .2)
        if q >= 0:
            zyc = zz
    if t >= KO:
        q = t - KO
        p2, f2 = 'cios', 0
        b += min(26 * q, 9)
        if q < .55:
            oy = -int(74 * q * (1 - q / .55) * 1.6)
            kat = -90 * min(q / .5, 1)
        else:
            kat = -90
            oy = int(-7 * abs(math.sin((q - .55) * 14)) * math.exp(-(q - .55) * 7))
        if q > .5:
            p1, f1 = 'gard', int(t * 6) % 2
    for X, dl in ((a + 6, 40), (b + 18, 40)):      # cienie
        pr(c, X, PODL - 1, X + dl, PODL + 2, (128, 124, 122))
    dol = 27 * (abs(kat) / 90)
    wklej(c, DUSZ[2, p2, f2], b, PODL - 72 + oy + dol, True, kat)
    wklej(c, DUSZ[1, p1, f1], a, PODL - 72)
    # rozbłysk trafienia
    for t0, po, _ in CIOSY:
        q = t - t0
        if 0 <= q < .2:
            X, Y, R_ = int(a + 57), PODL - (62 if po == 'prosty' else 67), int(5 + 40 * q)
            for j in range(8):
                f = j * math.pi / 4 + .3
                for s in range(R_ // 2, R_ + (3 if j % 2 else 0)):
                    pr(c, X + s * math.cos(f), Y + s * math.sin(f), X + s * math.cos(f) + 2, Y + s * math.sin(f) + 2, B['zolt'] if s > R_ * .7 else B['biel'])
    # paski życia, zegar
    for lew, v, nm in ((True, 1., 'REKSIO'), (False, zyc, 'RYWAL')):
        X0 = 5 if lew else w - 5 - 52
        pr(c, X0 - 1, 47, X0 + 53, 55, B['biel']); pr(c, X0, 48, X0 + 52, 54, (90, 16, 20))
        n = int(round(52 * v))
        kk = B['zolt'] if v > .3 else B['czer']
        pr(c, X0 if lew else X0 + 52 - n, 48, X0 + n if lew else X0 + 52, 54, kk)
        pr(c, X0 if lew else X0 + 52 - n, 48, X0 + n if lew else X0 + 52, 49, (255, 238, 170) if n else kk)
        tekst(c, nm, X0 + (18 if lew else 36), 58, B['biel'])
    tekst(c, str(99 - int(t * 1.6)), w / 2, 47, B['zolt'])
    if .25 < t < 1.02:
        tekst(c, 'RUNDA 1', w / 2, 72, B['biel'], 3, B['ciemn'])
    elif 1.02 <= t < 1.45:
        tekst(c, 'WALKA!', w / 2, 72, B['zolt'], 3, B['ciemn'])
    elif t >= KO + .35:
        q = t - KO - .35
        z = 5 if q < .07 else 4
        tekst(c, 'K.O.!', w / 2, 68, B['czer'] if int(q * 5) % 2 else B['biel'], z, B['czarn'])
    return c


yy, xx = np.mgrid[0:H, 0:W].astype('float32')
# wypukły ekran kineskopu
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
KX = (xx + nx * ny ** 2 * 15).astype('float32')
KY = (yy + ny * nx ** 2 * 20).astype('float32')
LIN = (.70 + .30 * np.sin(math.pi * ((yy % PX) + .5) / PX) ** .8)[..., None].astype('float32')
FOS = np.ones((H, W, 3), 'float32') * .90
for q in range(3):
    FOS[:, q::4, q] = 1.12
WIN = winieta(.45)
GWI = [(int(r.integers(0, w)), int(r.integers(0, h)), r.uniform(0, 6.28), int(r.integers(1, 3)), r.uniform(6, 22)) for _ in range(80)]
RZ = r.permutation(20)


def tytul(t):
    """Ekran końcowy: gwiazdy, promienie, logo w coraz drobniejszych pikselach."""
    c = np.zeros((h, w, 3), 'uint8')
    c[:] = (12, 10, 20)
    tt = math.floor(t * 15) / 15
    v, u = np.mgrid[0:h, 0:w]
    f = np.arctan2(v - 106, u - w / 2 + .5)
    pas = (np.floor((f / math.pi * 12 + tt * .55)) % 2).astype(bool)
    d = np.hypot(v - 106, u - w / 2)
    c[pas] = (30, 12, 20)
    c[pas & (d < 84)] = (46, 14, 22)
    c[~pas & (d < 84)] = (17, 13, 26)
    for X, Y, f0, z, pd in GWI:
        Y = int(Y + tt * pd) % h
        g = int(90 + 110 * (.5 + .5 * math.sin(2.2 * tt + f0)))
        pr(c, X, Y, X + z, Y + z, (g, g, int(g * .95)))
    if t > 6.0 and (t % 1.0) < .62 or t > 7.4:
        tekst(c, 'NACIŚNIJ START', w / 2, 164, B['zolt'])
    a = lin(np.kron(c, np.ones((PX, PX, 1), 'uint8')).astype('float32') / 255)
    # logo: rozdzielczość rośnie skokowo
    st = [q for q in STOP if q[0] <= t][-1]
    n = st[1]
    if n > 1:
        kr = cv2.resize(cv2.resize(pk[..., 0], (W // n, H // n), interpolation=cv2.INTER_AREA), (W // n * n, H // n * n), interpolation=cv2.INTER_NEAREST)
        L = cv2.resize(cv2.resize(pel, (W // n, H // n), interpolation=cv2.INTER_AREA), (W // n * n, H // n * n), interpolation=cv2.INTER_NEAREST)
        kr = cv2.copyMakeBorder(kr, 0, H - kr.shape[0], 0, W - kr.shape[1], cv2.BORDER_REPLICATE)[..., None]
        L = cv2.copyMakeBorder(L, 0, H - L.shape[0], 0, W - L.shape[1], cv2.BORDER_REPLICATE)
        tw = np.clip((kr - .30) / .25, 0, 1) if n <= 16 else kr
        L = np.where(kr > .02, L / np.maximum(kr, .02) * tw, 0)
        kr = tw
    else:
        L, kr = pel, pk
    if t < LOGO_T + .45:                           # rzędy wjeżdżają na zmianę z lewej i prawej
        q = (t - LOGO_T) / .42
        L, kr = L.copy(), np.broadcast_to(kr, (H, W, 1)).copy()
        for j in range(20):
            s = int(round((1 - wyjscie(q, RZ[j] / 60, .66 + RZ[j] / 60)) * 1100 / 24)) * 24 * (1 if j % 2 else -1)
            y0, y1 = 384 + j * 48, 384 + (j + 1) * 48
            for A in (L, kr):
                A[y0:y1] = np.roll(A[y0:y1], s, 1)
                if s > 0:
                    A[y0:y1, :s] = 0
                elif s < 0:
                    A[y0:y1, s:] = 0
    b = .9 * math.exp(-(t - st[0]) / .10) if n < 24 else 0.
    return a * (1 - kr) + L * (1 + b * .5), b


def klatka(t, i):
    if t < LOGO_T:
        g = gra(t)
        a = lin(np.kron(g, np.ones((PX, PX, 1), 'uint8')).astype('float32') / 255) * 1.05
        b = 0.
        q = (t - LOGO_T + .28) / .28
        if q > 0:                                  # obraz zjada mozaika
            n = [16, 40, 60, 120][min(int(q * 4), 3)]
            a = cv2.resize(cv2.resize(a, (W // n, H // n), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST) * (1 - .75 * q)
    else:
        a, b = tytul(t)
    crt = 1 - .55 * float(prog(5.7, 6.5, t))       # na koniec linie kineskopu słabną, logo jest ostre
    a = a * (1 - crt + crt * LIN * FOS * 1.16)
    dx = dy = 0
    for t0, po, _ in CIOSY:
        q = t - t0
        if 0 <= q < .4:
            s = (3 if po == 'sierp' else 1.5) * math.exp(-q / .13)
            dx += round(s * math.cos(q * 70)) * PX
            dy += round(s * math.sin(q * 60)) * PX
    a = cv2.remap(a.astype('float32'), KX - dx, KY - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = a * WIN
    a += .10 * rozmyj(np.clip(a - .25, 0, 3), 9) + .10 * rozmyj(a, 40) * (1 + b)
    if t < .22:                                    # ekran włącza się: jasna linia rozciąga się w obraz
        q = float(prog(0, .20, t + .02))
        a = a * (np.abs(yy - H / 2) < H / 2 * q + 6)[..., None] * (.4 + .6 * q) + (np.exp(-((np.abs(yy - H / 2) - H / 2 * q) / 14) ** 2) * (1 - q) * .8)[..., None]
    return ton(a, 1.35, i)


if __name__ == '__main__':
    film('19-gra', klatka, SEK, 7.6)
