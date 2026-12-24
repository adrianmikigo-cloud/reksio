"""66 Kula dyskotekowa: lustrzana kula rozrzuca po ścianie światełka, a one zlatują się i układają logo."""
from silnik import *

SEK = 8.0
KLUB = tlo('tlo_klub-nocny_9x16.jpg')
r = np.random.default_rng(66)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
k, x, y = polozenie(.80, 900)
M = maski(k, x, y)
SW, KR = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)

# --- kula: lustrzane płytki liczone promieniem
RB = 205
bx, by = np.meshgrid(np.arange(-RB - 8, RB + 9), np.arange(-RB - 8, RB + 9))
bx, by = bx.astype('float32'), by.astype('float32')
rb = np.hypot(bx, by) / RB
KULA = np.clip((1 - rb) * RB / 1.4 + .5, 0, 1)
nz = np.sqrt(np.clip(1 - rb * rb, 0, 1))
nx, ny = bx / RB, by / RB
RZ = 22                                                                 # rzędów płytek
sz = np.arcsin(np.clip(ny, -1, 1))
rz = np.floor((sz / np.pi + .5) * RZ)
szs = ((rz + .5) / RZ - .5) * np.pi
ILE = np.maximum(6, np.round(2 * RZ * np.cos(szs)))
LOS = r.random((RZ + 1, 60, 3)).astype('float32')
SWI = [((-.55, -.62, .56), (1.0, .93, .82), 120), ((.70, -.35, .62), (1.0, .16, .15), 90), ((.1, .75, .65), (.85, .10, .12), 60), ((-.85, .15, .5), (.55, .62, .80), 60)]
SWI = [(np.array(v) / np.linalg.norm(v), np.float32(c), p) for v, c, p in SWI]


def kula(t, obr):
    dl = np.arctan2(nx, nz) + obr
    f = (dl / (2 * np.pi)) % 1 * ILE
    ko = np.floor(f)
    # płaskie lusterka: jedna normalna na płytkę
    dls = (ko + .5) / ILE * 2 * np.pi - obr
    L = LOS[rz.astype(int), ko.astype(int) % 60]
    wx, wy, wz = np.cos(szs) * np.sin(dls) + (L[..., 0] - .5) * .05, np.sin(szs) + (L[..., 1] - .5) * .05, np.cos(szs) * np.cos(dls)
    # odbicie widoku
    rx, ry, rz_ = 2 * wz * wx, 2 * wz * wy, 2 * wz * wz - 1
    pas = .5 + .5 * np.sin(rx * 5.0 + 1.1) * np.sin(ry * 6.0 + .7)
    o = np.float32([.055, .050, .060])[None, None] * (1 + 3.0 * pas[..., None]) + np.float32([.28, .02, .025]) * (np.clip(rx * .7 + .1, 0, 1) ** 2)[..., None]
    o = o + np.float32([.10, .11, .15]) * (np.clip(-rx * .8, 0, 1) ** 2)[..., None]
    for v, c, p in SWI:
        s = np.clip(rx * v[0] + ry * v[1] + rz_ * v[2], 0, 1) ** p
        o = o + (s * 9)[..., None] * c
    # fugi między płytkami
    fr, fs = f - ko, (sz / np.pi + .5) * RZ - rz
    sf = np.minimum(np.minimum(fr, 1 - fr) * 2 * np.pi / ILE * np.cos(sz) * RB * np.maximum(nz, .25), np.minimum(fs, 1 - fs) * np.pi / RZ * RB * np.maximum(nz, .25))
    fuga = prog(.5, 1.7, sf)
    o = o * (.12 + .88 * fuga)[..., None] * (.35 + .65 * nz ** .6)[..., None]
    return o.astype('float32')


def dorysuj_kule(a, t, X, Y, obr, lina=True):
    o = kula(t, obr)
    n = o.shape[0]
    x0, y0 = int(X) - n // 2, int(Y) - n // 2
    ay, by_ = max(0, y0), min(H, y0 + n)
    if by_ <= ay:
        return a, o, x0, y0
    if lina and Y > 0:
        yk = max(int(Y) - RB, 0)
        a[:yk, int(X) - 3:int(X) + 3] = np.float32([.05, .045, .05])
        a[:yk, int(X) - 2:int(X) - 1] = np.float32([.25, .22, .22])
    q = KULA[ay - y0:by_ - y0][..., None]
    ax_, bx_ = max(0, x0), min(W, x0 + n)
    a[ay:by_, ax_:bx_] = a[ay:by_, ax_:bx_] * (1 - q[:, ax_ - x0:bx_ - x0]) + o[ay - y0:by_ - y0, ax_ - x0:bx_ - x0] * q[:, ax_ - x0:bx_ - x0]
    return a, o, x0, y0


def poswiata(o, x0, y0, moc=1.):
    """Blask od błyszczących lusterek."""
    j = np.zeros((H, W, 3), 'float32')
    n = o.shape[0]
    ay, by_, ax_, bx_ = max(0, y0), min(H, y0 + n), max(0, x0), min(W, x0 + n)
    if by_ <= ay or bx_ <= ax_:
        return j
    q = np.clip(o - 1.2, 0, 6) * KULA[..., None]
    j[ay:by_, ax_:bx_] = q[ay - y0:by_ - y0, ax_ - x0:bx_ - x0]
    return (rozmyj(j, 5) * .7 + rozmyj(j, 26) * 1.6 + rozmyj(j, 80) * 1.6) * moc


# --- światełka: kwadraciki, każde ma cel w logo
def cele(m, od):
    g = np.mgrid[od // 2:H:od, od // 2:W:od].reshape(2, -1).T
    q = m[g[:, 0], g[:, 1]] > .5
    return g[q][:, ::-1].astype('float32')


OD = 9
CC, CB = cele(np.maximum(M['CZE'], 0), OD), cele(M['BIA'], OD)
CEL = np.r_[CC, CB]
KOL = np.r_[np.tile(np.float32([.86, .032, .036]), (len(CC), 1)), np.tile(np.float32([.90, .88, .84]), (len(CB), 1))]
n = len(CEL)
print(n, 'światełek')
BX, BY = 540., 330.                                                     # kula na początku wisi u góry
kat, odl = r.uniform(0, 2 * np.pi, n).astype('float32'), (r.uniform(0, 1, n) ** .6 * 1500 + 180).astype('float32')
KS = np.where(r.random(n) < .55, 1, 0)
KT = np.where(KS[:, None], np.float32([.80, .74, .68]), np.float32([.86, .05, .05])) * r.uniform(.45, 1.2, (n, 1)).astype('float32')
ST = (1.7 + 1.3 * np.clip((CEL[:, 1] - 450) / 800, 0, 1) + r.uniform(0, .55, n)).astype('float32')
LOT = r.uniform(.75, 1.05, n).astype('float32')
SR = r.random(n)


def swiatelka(a, X, Y, kol, bok, kt, jas):
    """Obrócone kwadraty z miękkim brzegiem, dodawane do obrazu."""
    im = np.zeros((H, W, 3), 'float32')
    m = (X > -30) & (X < W + 30) & (Y > -30) & (Y < H + 30) & (jas > .02)
    for px, py, c, b, o, j in zip(X[m], Y[m], kol[m], bok[m], kt[m], jas[m]):
        co, si = math.cos(o) * b, math.sin(o) * b
        q = np.array([[px - co + si, py - si - co], [px + co + si, py + si - co], [px + co - si, py + si + co], [px - co - si, py - si + co]])
        cv2.fillConvexPoly(im, (q * 16).round().astype('int32'), [float(v * j) for v in c], cv2.LINE_8, 4)
    return im


def pole(t, obr):
    """Gdzie są światełka, gdy krążą po ścianie."""
    o = odl * 1.0
    f = kat + obr * .55
    # na ścianie robią się z nich wydłużone ślady: rzut kuli na płaszczyznę
    return BX + np.cos(f) * o * .82, 760 + np.sin(f) * o * 1.02, f


SCI = KLUB * np.float32([.62, .55, .62])


def tlo_klubu(t, moc):
    a = SCI * moc
    # miękkie snopy z góry
    f = np.zeros((H // 4, W // 4), 'float32')
    for j in range(5):
        o = .75 * math.sin(t * .55 + j * 1.7) + (j - 2) * .28
        g = np.arctan2(xx[::4, ::4] - BX, yy[::4, ::4] + 260)
        f += np.exp(-((g - o) / .055) ** 2)
    f = cv2.resize(f, (W, H)) * prog(1700, 200, yy)
    return a + f[..., None] * np.float32([.060, .012, .014])


def klatka(t, i):
    obr = 1.15 * t
    zj = float(prog(-.6, .9, t))
    wy = float(prog(3.6, 5.0, t))
    Yk = -260 + (BY + 260) * zj - wy * 130
    zn = float(prog(4.15, 4.9, t))
    a = tlo_klubu(t, 1.15 - .55 * float(prog(2.2, 4.4, t)))
    # ciemniejsza tarcza i cień pod znakiem
    if t > 2.6:
        q = float(prog(2.6, 4.4, t))
        a = a * (1 - .86 * q * M['tarcza'][..., None]) * (1 - .45 * q * np.exp(-(((xx - 540) / 620) ** 4 + ((yy - 900) / 560) ** 4)))[..., None]
    px, py, f = pole(t, obr)
    u = np.clip((t - ST) / LOT, 0, 1)
    e = u * u * (3 - 2 * u)
    e = e ** 1.3
    # po łuku: światełka skręcają do celu
    luk = np.sin(e * np.pi) * 150 * (SR - .5)
    X = px + (CEL[:, 0] - px) * e + luk
    Y = py + (CEL[:, 1] - py) * e - np.abs(luk) * .6
    bok = 7.5 * (1 - e) + 3.9 * e + 2.2 * np.sin(e * np.pi)
    kt = f * (1 - e)
    kol = KT * (1 - e[:, None]) + KOL * e[:, None] * 1.05
    na = np.clip((t - .25 - SR * 3) / .5, 0, 1) * (SR < .20)               # po ścianie krąży co piąte światełko
    na = np.maximum(na * (1 - .55 * np.sin(e * np.pi)), prog(.55, .97, u))    # reszta zapala się dopiero przy celu
    mig = 1 + .25 * np.sin(t * 3 + SR * 50) * (1 - e)
    if zn < 1:
        im = swiatelka(a, X, Y, kol, bok, kt, na * mig * (.55 + .45 * e))
        im = cv2.GaussianBlur(im, (0, 0), 1.3)
        a = a + im * (1 - zn) * 1.0 + rozmyj(im, 16) * .55 * (1 - .4 * zn)
    if zn > 0:
        # światełka zlewają się w gładki znak
        a = a * (1 - KR * zn) + SW * zn * .94
        a = a + rozmyj(SW * KR, 30) * .07 * zn
        b = gasnie(t, 4.75, .45, .15)
        a = a + rozmyj(SW, 14) * .35 * b
    a, o, x0, y0 = dorysuj_kule(a, t, BX, Yk, obr)
    a = a + poswiata(o, x0, y0, 1 - .45 * wy)
    # drobne światełka wciąż krążą, ale omijają znak
    if t > 3.4:
        q = float(prog(3.4, 5.2, t))
        sm = slice(0, n, 26)
        im = swiatelka(a, px[sm], py[sm], KT[sm], np.full(len(px[sm]), 7.), f[sm], np.full(len(px[sm]), .55 * q))
        a = a + cv2.GaussianBlur(im, (0, 0), 1.6) * (1 - .97 * cv2.GaussianBlur(cv2.dilate(M['ALL'], np.ones((25, 25))), (0, 0), 8))[..., None]
    z = 1.10 - .10 * float(prog(0, 4.6, t))
    return ton(kamera(a, z, 0, 0, 0) * winieta(.42), 1.35, i, .9)


def samo(t, i):
    obr = 1.15 * t
    a = tlo_klubu(t, 1.15)
    px, py, f = pole(t, obr)
    s = slice(0, n, 5)
    im = swiatelka(a, px[s], py[s], KT[s], np.full(len(px[s]), 8.), f[s], np.full(len(px[s]), .8) * (1 + .25 * np.sin(t * 3 + SR[s] * 50)))
    im = cv2.GaussianBlur(im, (0, 0), 1.4)
    a = a + im + rozmyj(im, 18) * .5
    a, o, x0, y0 = dorysuj_kule(a, t, BX, BY + 10 * math.sin(t), obr)
    return ton((a + poswiata(o, x0, y0)) * winieta(.42), 1.35, i, .9)


start('66-disco', klatka, SEK, 7.4, samo, 'disco')
