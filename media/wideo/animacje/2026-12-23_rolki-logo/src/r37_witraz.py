"""37 Witraż: słońce zapala szybkę po szybce, a kolorowe smugi rzucają logo na kamienną podłogę."""
from silnik import *

SEK = 8.
k, x, y = polozenie(.765, 840)
M = {n: np.clip(m, 0, 1) for n, m in maski(k, x, y).items()}
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
B0 = tlo('tlo_kamienna-sala_9x16.jpg')
SALA = cv2.warpAffine(B0, np.float32([[1.2, 0, 540 - 1.2 * 540], [0, 1.2, 0]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
SALA = np.clip(SALA, 0, None)
LSA = SALA.mean(-1)
POSADZKA = prog(1424, 1436, yy)
SMU = szum(4, W, H, 260, 5)
SM2 = szum(5, W, H, 60, 3)
DYM = szum(6, 540, 960, 200, 4)

# ---------------------------------------------------------------- okno i ołów
A, RR, YS, DOL = 452., 497., 742., 1318.
ax = np.abs(xx - 540)
DW = np.where(yy > YS, np.minimum(A - ax, DOL - yy), np.minimum(RR - np.hypot(ax + RR - A, YS - yy), DOL - yy))
OKNO = prog(-.8, .8, DW)
kat = np.arctan2(xx - 540, 820 - yy)
ro = np.hypot(xx - 540, yy - 820)


def linia(d, sz):
    return prog(sz + .8, sz - .8, np.abs(d))


def okresowa(v, okres):
    return (v / okres - np.round(v / okres)) * okres


def zbuduj(z_logo, ziarno):
    """Szyby (przepuszczalność), ołów, numer szybki i kolejność zapalania."""
    r = np.random.default_rng(ziarno)
    sl = np.maximum(linia(okresowa((xx - 540) + .62 * (yy - 820), 104) / 1.18, 2.1), linia(okresowa((xx - 540) - .62 * (yy - 820), 104) / 1.18, 2.1))
    ram = prog(47, 45, DW)
    sl = sl * (1 - ram)
    pod = np.where(yy > YS, okresowa(yy - 30, 74), okresowa(kat * 520, 74))
    pod = np.where((yy > DOL - 47) & (ax < A - 47), okresowa(xx - 540, 74), pod)
    sl = np.maximum(sl, linia(pod, 2.1) * ram)
    sl = np.maximum(sl, linia(DW - 46, 2.8))
    if z_logo:
        al = M['ALL']
        sl = sl * (1 - al)
        rk = 1 - M['reksio']
        for m, sz in ((np.maximum(M['obwodka'], al * 0), 3.0), (M['tarcza'], 2.2), (M['ring'] * (1 - M['obwodka']), 2.2), (M['fight-team'], 2.0)):
            sl = np.maximum(sl, linia(odl(m), sz) * rk)
        sl = np.maximum(sl, linia(odl(M['reksio']), 2.8))
        ciecie = linia(ro * np.sin(okresowa(kat, math.pi / 12)), 1.3) * M['rama']
        ciecie = np.maximum(ciecie, linia(ro * np.sin(okresowa(kat + .2, math.pi / 5)), 1.1) * M['CZA'] * (ro > 235))
        ciecie = np.maximum(ciecie, linia(okresowa(xx - 540 + .25 * (yy - 820), 82), 1.1) * M['ring'] * (1 - M['obwodka']) * rk)
        sl = np.maximum(sl, ciecie * .9)
    n, lab = cv2.connectedComponents(((sl < .5) & (DW > 0)).astype('uint8'), connectivity=4)
    sr = np.zeros((n, 2), 'float32')
    li = np.maximum(np.bincount(lab.ravel(), minlength=n), 1)
    sr[:, 0] = np.bincount(lab.ravel(), xx.ravel(), n) / li
    sr[:, 1] = np.bincount(lab.ravel(), yy.ravel(), n) / li
    ix, iy = np.clip(sr[:, 0].astype(int), 0, W - 1), np.clip(sr[:, 1].astype(int), 0, H - 1)
    dwp = np.bincount(lab.ravel(), DW.ravel(), n) / li
    pal = np.array([[.016, .055, .36], [.012, .10, .22], [.035, .030, .26], [.014, .040, .20]] if z_logo else
                   [[.020, .070, .50], [.95, .030, .034], [1.0, .40, .045], [.016, .16, .30], [.030, .05, .42], [.90, .80, .55]], 'float32')
    kol = pal[r.integers(0, len(pal), n)] * (.62 if z_logo else .8)
    br = dwp < 44
    nr = np.where(sr[:, 1] > YS, np.round(sr[:, 1] / 74), np.round(np.arctan2(sr[:, 0] - 540, 820 - sr[:, 1]) * 7)).astype(int)
    kol[br] = np.where((nr[br] % 2 == 0)[:, None], np.array([.62, .018, .022], 'float32'), np.array([.80, .30, .032], 'float32'))
    kol *= r.uniform(.72, 1.25, n)[:, None]
    czas = -.55 + 2.3 * ((sr[:, 0] - 90) / 900 * .45 + (sr[:, 1] - 240) / 1080 * .55) + r.random(n) * .55
    T = kol[lab].astype('float32')
    if z_logo:
        def srodek(m):
            return np.bincount(lab.ravel(), m.ravel(), n) / li > .5
        L_, C_, F_, R_, G_ = (srodek(m) for m in (M['rama'], M['CZA'] + M['piesci-biale'] + M['piesci-czerwone'], M['fight-team'], M['reksio'], M['ring'] * (1 - M['obwodka'])))
        czas[C_] = 1.35 + .3 * r.random(C_.sum())
        czas[L_] = 1.5 + 1.0 * np.abs(np.arctan2(sr[L_, 0] - 540, 820 - sr[L_, 1])) / math.pi
        czas[G_] = 2.2 + .5 * np.abs(sr[G_, 0] - 540) / 440
        czas[R_] = 2.55 + .75 * (sr[R_, 0] - 130) / 820
        czas[F_] = 3.05 + .55 * (sr[F_, 0] - 250) / 580
        od = r.uniform(.86, 1.12, n).astype('float32')[lab][..., None]
        rk = 1 - M['reksio']
        for m, c in ((M['obwodka'], [.93, .87, .74]), (M['tarcza'], [.013, .016, .026]), (M['piesci-biale'], [.98, .93, .82]), (M['piesci-czerwone'], [.92, .020, .024]),
                     (M['ring'] * (1 - M['obwodka']), [.80, .016, .020]), (M['reksio'], [.95, .020, .024]), (M['fight-team'], [.97, .92, .80])):
            T = T * (1 - m[..., None]) + m[..., None] * np.array(c, 'float32') * od
    # struktura szkła: smugi, pęcherzyki, falowanie
    pe = np.zeros((H, W), 'float32')
    for _ in range(420):
        cv2.circle(pe, (int(r.random() * W), int(r.random() * H)), int(1 + r.random() * 2.4), float(r.uniform(-.25, .3)), -1, cv2.LINE_AA)
    st = .74 + .42 * SMU + .16 * (SM2 - .5) + cv2.GaussianBlur(pe, (0, 0), .8)
    kraw = cv2.distanceTransform(((sl < .5) & (DW > 0)).astype('uint8'), cv2.DIST_L2, 5)
    st = st * (.70 + .30 * prog(0, 9, kraw))
    gx = cv2.Sobel(cv2.GaussianBlur(sl, (0, 0), 1.2), cv2.CV_32F, 1, 1, ksize=3)
    pol = np.clip(cv2.Sobel(cv2.GaussianBlur(sl, (0, 0), 1.3), cv2.CV_32F, 0, 1, ksize=3), 0, 1) * .05
    return T * (st * OKNO * (1 - sl))[..., None], sl * OKNO, lab, czas.astype('float32'), pol + 0 * gx


SZ1 = zbuduj(True, 37)
SZ2 = zbuduj(False, 11) if (len(sys.argv) < 2 or sys.argv[1] in ('t', 'tlo')) else None
WNEKA = prog(-34, -26, DW) * (1 - OKNO)                                           # kamienna wnęka dookoła okna
FAZA = np.clip(.5 + .5 * cv2.Sobel(DW.astype('float32'), cv2.CV_32F, 0, 1, ksize=3) / 8, 0, 1)

# ---------------------------------------------------------------- droga światła od okna do posadzki
OK4 = np.float32([[88, 240], [992, 240], [992, 1318], [88, 1318]])


def cel(t):
    d = 26 * math.sin(t * .5) - 10
    return np.float32([[-330 + d * 2, 2230], [1330 + d * 2, 2230], [1010 + d, 1508], [60 + d, 1508]])


r_ = np.random.default_rng(5)
NP = 260
PY = np.c_[r_.random(NP) * W, r_.random(NP) * 1500 + 380, r_.normal(6, 8, NP), r_.normal(-9, 7, NP), r_.random(NP) * 6.3, .9 + r_.random(NP) * 1.9]


def klatkaw(t, i, SZ, g, zoom, mocs=1.):
    T, sl, lab, czas, pol = SZ
    lit = g[lab][..., None]
    okno = T * lit * 2.25
    noc = T * np.array([.030, .040, .065], 'float32') * 1.6
    # podłoga i smugi
    Hc = cel(t)
    maly = cv2.resize(okno, (270, 480), interpolation=cv2.INTER_AREA)
    S4 = np.diag([.25, .25, 1]).astype('float32')
    P = cv2.getPerspectiveTransform(OK4, Hc)
    rzut = cv2.warpPerspective(cv2.GaussianBlur(okno, (0, 0), 3.0), P, (W, H), flags=cv2.INTER_LINEAR)
    vol = np.zeros((480, 270, 3), 'float32')
    n = 34
    for j in range(n):
        u = (j + .5 + .3 * math.sin(j * 7.1)) / n
        Q = OK4 * (1 - u) + Hc * u
        P4 = S4 @ cv2.getPerspectiveTransform(OK4, Q.astype('float32')) @ np.linalg.inv(S4)
        vol += cv2.warpPerspective(maly, P4, (270, 480), flags=cv2.INTER_LINEAR) * (1.25 - .7 * u) / n
    j1, j2 = int(30 * t) % 540, int(12 * t) % 960
    dy_ = np.roll(np.roll(DYM, -j1, 1), j2, 0)
    vol *= (.45 + 1.1 * cv2.resize(dy_, (270, 480), interpolation=cv2.INTER_AREA))[..., None]
    vol = cv2.resize(cv2.GaussianBlur(vol, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC)
    pos = POSADZKA[..., None]
    blask = rozmyj(okno, 70)
    zewn = rozmyj(okno, 26)
    ob = SALA * (np.array([.38, .46, .62], 'float32') * .60 + 2.6 * blask + .22 * float(g.mean()) * np.array([1, .9, .75], 'float32'))
    ob = ob * (1 - WNEKA[..., None]) + WNEKA[..., None] * (SALA * .4 + .02 * SM2[..., None]) * (np.array([.4, .5, .7], 'float32') * .5 + 7.5 * zewn * (.35 + .9 * (1 - FAZA))[..., None])
    alb = np.clip(LSA / .035, .25, 2.4)[..., None]
    ob += rzut * pos * alb * .40 * mocs
    odb = cv2.GaussianBlur(cv2.flip(okno, 0)[max(0, H - 2 * 1428):], (0, 0), 1) if False else 0
    ob = ob * (1 - OKNO[..., None]) + OKNO[..., None] * (okno + noc + (sl * .010 + pol * (.4 + g.mean()))[..., None] * np.array([1, .95, .9], 'float32') + rozmyj(okno, 7) * .10) + odb
    ob += vol * .34 * mocs * (1 - .72 * OKNO)[..., None]
    X = (PY[:, 0] + PY[:, 2] * t + 12 * np.sin(t * .9 + PY[:, 4])) % W
    Y = PY[:, 1] + PY[:, 3] * t
    ix, iy = np.clip(X.astype(int), 0, W - 1), np.clip(Y.astype(int), 0, H - 1)
    c = vol[iy, ix] * (1.6 + 1.4 * np.sin(t * 2.1 + PY[:, 4] * 3))[:, None] * (1 - .8 * OKNO[iy, ix])[:, None]
    punkty(ob := np.ascontiguousarray(ob.astype('float32')), X, Y, c.astype('float64'), PY[:, 5])
    ob += rozmyj(okno, 16) * .10
    return ton(kamera(ob, zoom, 0, 0, 0, 540, 840), 1.3, i)


def klatka(t, i):
    cz = SZ1[3]
    u = t - cz
    g = prog(0, .32, u) * (1 + .75 * np.exp(-np.clip(u - .2, 0, 9) / .22))
    g = g * (.80 + .20 * float(prog(3.2, 4.4, t))) * (1 + .05 * math.sin(t * 1.7))
    g = g * (1 + .22 * np.exp(-((SZ1[4].shape[1] * 0 + cz * 0 + t - 5.2) / .35) ** 2))
    return klatkaw(t, i, SZ1, g.astype('float32'), 1.0 + .05 * float(prog(0, 8, t)), .9 + .1 * float(prog(3, 4.5, t)))


def samo(t, i):
    """Pętla: witraż bez logo, chmury przesuwają się przed słońcem."""
    cz = SZ2[3]
    g = .72 + .28 * np.sin(2 * math.pi * (t % 6) / 6 + cz * 1.3)
    return klatkaw(2 * math.sin(2 * math.pi * t / 6), i, SZ2, g.astype('float32'), 1.0)


if __name__ == '__main__':
    start('37-witraz', klatka, SEK, 7.4, samo, 'witraz')
