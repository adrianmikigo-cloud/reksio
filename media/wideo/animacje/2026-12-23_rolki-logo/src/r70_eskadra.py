"""70 Eskadra: siedem odrzutowców przelatuje w kluczu z czerwonym i białym dymem, a dym zwija się w logo na niebie."""
from silnik import *

SEK = 8.0
NIEBO = tlo('tlo_niebo-dzien_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
k, x, y = polozenie(.80, 800)
M = maski(k, x, y)
WAR = np.dstack([np.maximum(M['BIA'], M['fight-team']), M['CZE'], np.maximum(M['CZA'] * (1 - M['BIA']) * (1 - M['CZE']), 0)]).astype('float32')
otok = cv2.GaussianBlur(cv2.dilate(np.maximum(M['CZE'], M['fight-team']), np.ones((9, 9))), (0, 0), 5)
r = np.random.default_rng(70)
S = 2


# --- odrzutowiec widziany od spodu, nos w górę
def samolot(dl=176):
    n = dl * 8
    s = n / 2.15

    def p(pts, lus=True):
        a = np.array(pts, 'float32')
        out = [a]
        if lus:
            out.append(a * [-1, 1])
        return [((q * s + [n / 2, n / 2]) * 16).round().astype('int32') for q in out]

    kr, kol = np.zeros((n, n), 'uint8'), np.zeros((n, n, 3), 'uint8')

    def rys(pts, c, lus=True):
        for q in p(pts, lus):
            cv2.fillPoly(kr, [q], 255, cv2.LINE_AA, 4)
            cv2.fillPoly(kol, [q], c, cv2.LINE_AA, 4)

    rys([(.06, -.30), (.12, -.22), (.62, .40), (.62, .54), (.08, .50)], (176, 180, 188))
    rys([(.44, .18), (.62, .40), (.62, .54), (.44, .525)], (214, 34, 34))
    rys([(.08, .515), (.60, .55), (.60, .535), (.08, .49)], (120, 124, 132))
    rys([(.06, .60), (.33, .84), (.33, .95), (.06, .90)], (188, 192, 198))
    rys([(.22, .742), (.33, .84), (.33, .95), (.22, .933)], (214, 34, 34))
    kad = [(0, -1.02), (.022, -.93), (.05, -.78), (.072, -.55), (.085, -.30), (.125, -.24), (.13, .10), (.112, .55), (.085, .92), (0, .92)]
    rys(kad, (205, 208, 214))
    rys([(.088, -.27), (.122, -.235), (.122, -.12), (.088, -.14)], (40, 42, 48))
    rys([(0, -1.02), (.022, -.93), (.035, -.86), (0, -.86)], (60, 62, 70))
    rys([(-.028, -.50), (.028, -.50), (.028, .74), (-.028, .74)], (214, 34, 34), False)
    rys([(.0, .90), (.07, .90), (.06, .965), (0, .965)], (34, 34, 40))
    X = (np.arange(n) - n / 2) / s
    cyl = np.where(np.abs(X) < .13, .62 + .46 * np.sqrt(np.clip(1 - (X / .135) ** 2, 0, 1)), .80 - .10 * np.abs(X))
    cyl = cyl + .10 * np.clip(X, -.6, .6)
    a = cv2.resize(kr, (dl, dl), interpolation=cv2.INTER_AREA).astype('float32') / 255
    c = lin((kol * cyl[None, :, None]).clip(0, 255).astype('float32') / 255)
    return np.dstack([cv2.resize(c.astype('float32'), (dl, dl), interpolation=cv2.INTER_AREA), a])


JET = samolot()
nJ = JET.shape[0]


def postaw(a, X, Y, kat, sk=1.):
    c, s = math.cos(kat) * sk, math.sin(kat) * sk
    A = np.float32([[c, -s, X - c * nJ / 2 + s * nJ / 2], [s, c, Y - s * nJ / 2 - c * nJ / 2]])
    o = cv2.warpAffine(JET, A, (W, H), flags=cv2.INTER_LINEAR)
    return a * (1 - o[..., 3:]) + o[..., :3] * 1.05


# --- klucz: x, opóźnienie, kolor dymu (0 biały, 1 czerwony)
KLU = [(540 + d * 138, .13 * abs(d), 1 if abs(d) % 2 else 0) for d in range(-3, 4)]
V0, TS = 1330., .10
YS = 2060.


def kiedy(yq, op):
    return TS + op + (YS - yq) / V0


# --- szumy: skręty dymu i kłębki
N1 = [szum(710 + i, 900, 1300, s, 3) - .5 for i, s in enumerate((160, 160, 46, 46))]
KLB = [szum(720 + i, 1200, 1600, s, 4) for i, s in enumerate((120, 56))]
MAPA = mapy_ruchu(46, 703, 9., .001, ((330, .9), (150, 1.), (64, .5)))[-1].astype('float32')
MAPA = cv2.resize(MAPA, (W // S, H // S), interpolation=cv2.INTER_CUBIC)
HX, HY = xx[::S, ::S] + .5, yy[::S, ::S] + .5
TWH = TS + np.interp(HX, [q[0] for q in KLU], [q[1] for q in KLU]) + (YS - HY) / V0    # kiedy klucz minął dany punkt
TWH = TWH.astype('float32')
SUN = np.float32([.62, -.78])


def plynh(tex, dx, dy, sk=1.):
    return plyn(tex, dx, dy, W // S, H // S, sk)


def smugi(t):
    """Dym za samolotami: na początku ostry, potem szerszy i poskręcany. Zwraca gęstość białą i czerwoną."""
    D = np.zeros((H // S, W // S, 2), 'float32')
    sx = plynh(N1[0], 40, 90 + t * 8) * 2
    sd = plynh(N1[2], 90, 20 + t * 14) * 2
    for X, op, c in KLU:
        w = t - kiedy(HY[:, :1] - 78, op)
        g = np.clip(w / .03, 0, 1)
        if g.max() <= 0:
            continue
        w = np.maximum(w, 0)
        sig = 8 + 46 * (1 - np.exp(-w * .75))
        d = HX - X - sx * 120 * np.minimum(w, 3) * .55 - sd * 60 * (1 - np.exp(-w * 1.5))
        D[..., c] += np.exp(-np.abs(d / sig) ** 2.4) * g * (1.9 / (1 + w * 1.05))
    return D


def podpis(t):
    """Na koniec trzy samoloty podkreślają logo; czas przelotu zależy od x."""
    D = np.zeros((H // S, W // S, 2), 'float32')
    sd = plynh(N1[3], 30 + t * 10, 60) * 2
    for j, c in enumerate((1, 0, 1)):
        w = t - (4.55 + .10 * abs(j - 1) + (HX - (-120)) / 1250)
        g = np.clip(w / .03, 0, 1)
        w = np.maximum(w, 0)
        sig = 7 + 9 * (1 - np.exp(-w * .9))
        Y = LINIA(HX, j) + sd * 16 * (1 - np.exp(-w))
        D[..., c] += np.exp(-np.abs((HY - Y) / sig) ** 2.4) * g * (1.7 / (1 + w * .10))
    return D


def LINIA(X, j):
    return 1322 + (j - 1) * 40 - 46 * np.sin((np.asarray(X) / W) * np.pi) * .0 + ((np.asarray(X) - 540) / 540) ** 2 * -26 + 26


def dym(a, G, t):
    """Nakłada dym: biały, czerwony i grafitowy, z kłębkami oświetlonymi słońcem."""
    n1, n2 = plynh(KLB[0], 50 + t * 9, 80 - t * 5), plynh(KLB[1], 200 - t * 12, 40 + t * 7)
    kl = .55 * n1 + .45 * n2
    suma = G.sum(2)
    al = 1 - np.exp(-2.6 * suma * (.55 + .9 * kl))
    wys = cv2.GaussianBlur(np.minimum(suma, 1.1) * (.35 + 1.3 * kl), (0, 0), 2.0)
    wy2 = cv2.GaussianBlur(wys, (0, 0), 7)
    g = lambda q, o: cv2.Sobel(q, cv2.CV_32F, 1 - o, o) / 8
    s = -(g(wys, 0) * SUN[0] + g(wys, 1) * SUN[1]) * 5.5 - (g(wy2, 0) * SUN[0] + g(wy2, 1) * SUN[1]) * 14
    s = np.clip(.72 + s, 0, 1.25)[..., None]
    u = G / np.maximum(suma, 1e-4)[..., None]
    ja = np.float32([[1.02, 1.03, 1.06], [.84, .030, .036], [.050, .054, .070]])
    ci = np.float32([[.46, .55, .74], [.36, .010, .020], [.012, .014, .024]])
    kol = (u[..., :, None] * (ci[None, None] * (1 - s[..., None]) + ja[None, None] * s[..., None])).sum(2)
    al = cv2.resize(al, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    kol = cv2.resize(kol, (W, H), interpolation=cv2.INTER_CUBIC)
    al = np.clip(al, 0, 1)
    return a * (1 - al) + kol * al


def niebo(t):
    z = 1.05
    A = np.float32([[z, 0, -W * (z - 1) / 2 - 10 * math.sin(t * .35)], [0, z, -H * (z - 1) / 2 - 8 + t * 2.4]])
    return cv2.warpAffine(NIEBO, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * 1.04


def klatka(t, i):
    a = niebo(t)
    # dym zwija się w znak: przesunięcie z pola wirów maleje do zera
    e = np.clip((t - TWH - .30) / 2.15, 0, 1)
    e = e * e * (3 - 2 * e)
    gas = 1 - np.clip((t - TWH - .55) / 1.7, 0, 1) ** 1.2
    G = np.zeros((H // S, W // S, 3), 'float32')
    G[..., :2] = smugi(t) * gas[..., None]
    if e.max() > 0:
        q = (1 - e) ** 1.25
        fal = 4.5 + 26 * q
        dx = MAPA[..., 0] * q + plynh(N1[1], 70 + t * 10, 30) * 2 * fal + plynh(N1[3], 10, 80 + t * 12) * 2 * (3.2 + 10 * q)
        dy = MAPA[..., 1] * q + plynh(N1[0], 20, 60 + t * 9) * 2 * fal + plynh(N1[2], 60 - t * 13, 10) * 2 * (3.2 + 10 * q)
        dx, dy = dx.astype('float32'), dy.astype('float32')
        L = cv2.remap(WAR, HX + dx, HY + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        L = cv2.GaussianBlur(L, (0, 0), .8)
        G = G + L * (np.clip((e - .10) / .55, 0, 1) * 1.55)[..., None] * np.float32([1.15, 1.15, .95])
        ot = cv2.remap(otok, HX + dx, HY + dy, cv2.INTER_LINEAR)
        cie = cv2.resize(ot * np.clip((e - .3) / .6, 0, 1).astype('float32'), (W, H))[..., None]
        a = a * (1 - .42 * cie)
    a = dym(a, G, t)
    if t > 4.5:
        P = np.zeros((H // S, W // S, 3), 'float32')
        P[..., :2] = podpis(t)
        a = dym(a, P, t + 3)
        for j in range(3):
            X = -120 + 1250 * (t - 4.55 - .10 * abs(j - 1)) + 78
            if X < W + 150:
                h = float(LINIA(X + 20, j) - LINIA(X - 20, j)) / 40
                a = postaw(a, X, float(LINIA(X, j)), math.pi / 2 + math.atan(h), .52)
    for X, op, c in KLU:
        Y = YS - V0 * (t - TS - op)
        if Y > -160:
            a = postaw(a, X + 5 * math.sin(t * 5 + X), Y, .02 * math.sin(t * 4 + X))
    z = 1.0 + .10 * (1 - float(prog(.2, 3.6, t)))
    a = kamera(a, z, 3 * math.sin(t * 1.3), 3 * math.sin(t * 1.7), 1.6 * (1 - float(prog(.2, 3.6, t))))
    return ton(a * winieta(.22), 1.35, i, .5)


# samo tło: niebo, po którym co chwilę przelatuje klucz z dymem na ukos
def samo(t, i):
    a = niebo(3 + 2 * math.sin(t * math.pi / 3))
    G = np.zeros((H // S, W // S, 3), 'float32')
    sd, sx = plynh(N1[3], 30 + 60 * math.sin(t * math.pi / 3), 60) * 2, plynh(N1[0], 40, 90) * 2
    kx, ky = math.cos(-1.05), math.sin(-1.05)                           # w prawo i do góry
    jety = []
    for j in range(-2, 3):
        for o in (0, 6.):
            t0 = .2 + .10 * abs(j) - o
            wzd = (HX - 540) * kx + (HY - 960) * ky
            pop = -(HX - 540) * ky + (HY - 960) * kx - j * 118 - 60
            w = t - t0 - (wzd + 1250) / 1250
            g = np.clip(w / .03, 0, 1) * np.clip((4.6 - w) / 2.6, 0, 1)
            w = np.maximum(w, 0)
            sig = 8 + 40 * (1 - np.exp(-w * .6))
            G[..., 0 if j % 2 == 0 else 1] += np.exp(-np.abs((pop - sd * 34 * (1 - np.exp(-w)) - sx * 60 * np.minimum(w, 3) * .5) / sig) ** 2.4) * g * 1.8 / (1 + w * .9)
            s = -1250 + 1250 * (t - t0) + 78
            q = j * 118 + 60
            jety.append((540 + s * kx - q * ky, 960 + s * ky + q * kx))
    a = dym(a, G, 3 + 2 * math.sin(t * math.pi / 3))
    for X, Y in jety:
        if -150 < X < W + 150 and -150 < Y < H + 150:
            a = postaw(a, X, Y, -1.05 + math.pi / 2, .9)
    return ton(a * winieta(.22), 1.35, i, .5)


start('70-eskadra', klatka, SEK, 7.4, samo, 'eskadra')
