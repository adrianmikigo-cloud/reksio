"""10 Tętno: linia EKG bije dwa razy, trzecie uderzenie rysuje logo, potem serce bije dalej."""
from silnik import *

SEK = 7.6
k, x, y = polozenie(cy=830)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
CZ, BI = np.array([1., .05, .045], 'float32'), np.array([.80, .90, 1.], 'float32')
BAZA = y + 545 * k                                # wysokość linii na starcie: środek tarczy
DOL = 1395.                                       # linia pod logo na koniec
SERCE = [3.22 + .86 * j for j in range(6)]        # uderzenia po ułożeniu logo
yy, xx = np.mgrid[0:H, 0:W].astype('float32')


def ekg(f):
    """Jedno uderzenie serca, f = 0..1."""
    g = lambda m, s: np.exp(-((f - m) / s) ** 2)
    return .10 * g(.18, .035) - .13 * g(.345, .011) + 1.0 * g(.375, .0125) - .32 * g(.408, .013) + .20 * g(.62, .05)


# siatka monitora
siatka = np.zeros((H, W), 'float32')
for j in range(0, W, 27):
    siatka[:, j] = np.maximum(siatka[:, j], .35 if j % 135 else 1)
for j in range(6, H, 27):
    siatka[j] = np.maximum(siatka[j], .35 if (j - 6) % 135 else 1)
siatka = cv2.GaussianBlur(siatka, (0, 0), .6)
rad = np.exp(-(np.hypot((xx - 540) / 620, (yy - 830) / 760)) ** 2)

# rysowanie konturów: od czubka tarczy w obie strony, reszta zaraz za nim
SZCZ = (x + 590 * k, y + 42 * k)
T3 = 1.92                                         # linia dochodzi do środka i strzela w górę
Z = [(np.clip(M['obwodka'], 0, 1), T3 + .10, T3 + .72, SZCZ, True, 0), (M['tarcza'], T3 + .16, T3 + .78, (x + 590 * k, y + 82 * k), True, 0)]
for n, i in enumerate(czesci(M['ring'])[1]):
    Z.append(((czesci(M['ring'])[0] == i).astype('float32'), T3 + .45 + .05 * n, T3 + .95, None, True, 1))
Z += [(M['piesci-biale'], T3 + .40, T3 + 1.0, None, True, 0), (M['piesci-czerwone'], T3 + .50, T3 + 1.05, None, True, 1)]
lr, nr = czesci(M['reksio'])
Z += [((lr == i).astype('float32'), T3 + .52 + .05 * n, T3 + .95 + .05 * n, None, True, 1) for n, i in enumerate(nr)]
lf, nf = czesci(M['fight-team'])
Z += [((lf == i).astype('float32'), T3 + .75 + .02 * n, T3 + 1.08 + .02 * n, None, True, 0) for n, i in enumerate(nf)]
CZAS, KRAW, BAR = np.full((H, W), 1e3, 'float32'), np.full((H, W), 1e3, 'float32'), np.zeros((H, W), 'float32')
for m, a, b, st, ob_, c in Z:
    t_, d, _ = tor(m, a, b, st, ob_, 20)
    bl = d < KRAW
    CZAS[bl], KRAW[bl], BAR[bl] = t_[bl], d[bl], c
LINIA = np.exp(-(KRAW / 1.5) ** 2)
KONT = (BAR[..., None] * CZ + (1 - BAR[..., None]) * BI)
del Z, lr, lf, KRAW, BAR
caly = np.maximum.reduce([M[i] for i in ('obwodka', 'ring', 'reksio', 'fight-team')])
OBR = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(M['obwodka'], (0, 0), 1.6), cv2.CV_32F, ksize=5)), (0, 0), 1.2)
OBR /= OBR.max()
POSW = rozmyj(caly, 70)


def krzywa(im, X, Y, g, moc):
    """Linia o jasności zmiennej wzdłuż toru."""
    P = np.round(np.c_[X, Y] * 16).astype('int32')
    for a in range(len(P) - 1):
        if moc[a] > .01:
            cv2.line(im, tuple(int(v) for v in P[a]), tuple(int(v) for v in P[a + 1]), float(moc[a]), g, cv2.LINE_AA, 4)


def linia_u8(X, Y, g, moc):
    """cv2 wygładza tylko 8-bitowe linie, więc jasność nakładamy osobno po osi x."""
    im = np.zeros((H, W), 'uint8')
    cv2.polylines(im, [np.round(np.c_[X, Y] * 16).astype('int32')], False, 255, g, cv2.LINE_AA, 4)
    j = np.interp(np.arange(W), X, moc, left=0, right=0)
    return im.astype('float32') / 255 * j[None].astype('float32')


def bicie(t):
    """Skurcz: mocne „lub” i słabsze „dub”."""
    s = 0.
    for t0 in SERCE:
        s += gasnie(t, t0, .13, .045) + .42 * gasnie(t, t0 + .21, .14, .05)
    return s


def klatka(t, i):
    b = bicie(t)
    wyp = float(prog(SERCE[0] - .02, SERCE[0] + .16, t))
    tetn = 0.
    for t0 in (.36, 1.14, T3):
        tetn += gasnie(t, t0, .20, .04)
    ob = np.array([.0025, .0010, .0014], 'float32') + (siatka * (.012 + .030 * rad * (1 + 2.2 * (tetn + b))))[..., None] * np.array([1., .12, .12], 'float32')
    ob = ob + (rad * (.006 + .045 * (.6 * tetn + b)))[..., None] * np.array([1., .06, .06], 'float32')
    # linia EKG, część pierwsza: głowica biegnie do środka kadru
    lin_ = np.zeros((H, W), 'float32')
    gx = gy = None
    if t < T3 + .8:
        hx = -40 + (540 + 40) * min(t / T3, 1)
        X = np.arange(-40, hx + .01, 1.5)
        tt = (X + 40) / 580 * T3                   # kiedy głowica była w danym miejscu
        A = np.zeros_like(X)
        for t0, am in ((.36, 250), (1.14, 330)):
            f = (tt - t0) / .80 + .375
            A += np.where((f > 0) & (f < 1), ekg(np.clip(f, 0, 1)) * am, 0)
        Y = BAZA - A
        mo = np.exp(-np.maximum(t - tt - .12, 0) / .85) * (1 - prog(T3 + .1, T3 + .6, t))
        if len(X) > 2:
            lin_ += linia_u8(X, Y, 6, mo)
        gx, gy = hx, Y[-1] if len(Y) else BAZA
        if t >= T3:                                # strzał w górę do czubka tarczy
            u = wyjscie(t, T3, T3 + .10)
            gy = BAZA + (SZCZ[1] - BAZA) * u
            Yp = np.linspace(BAZA, gy, 40)
            im = np.zeros((H, W), 'uint8')
            cv2.line(im, (540 * 16, int(BAZA * 16)), (540 * 16, int(gy * 16)), 255, 6, cv2.LINE_AA, 4)
            lin_ += im.astype('float32') / 255 * math.exp(-max(t - T3 - .08, 0) / .16)
    # linia pod logo: monitor przewija się dalej w rytmie uderzeń
    poj = float(prog(SERCE[0] - .25, SERCE[0] + .1, t))
    if poj > 0:
        okr = 2 * .86
        X = np.arange(0, W + .01, 1.5)
        faz = (t - SERCE[0] + .43) / okr
        hx = (faz % 1) * W
        wiek = ((hx - X) / W) % 1 * okr
        tt = t - wiek
        f = np.mod((tt - SERCE[0]) / .86 + .375, 1)
        A = ekg(f) * 150 * (tt > SERCE[0] - .43)
        mo = np.exp(-wiek / .75) * poj * (wiek < okr * .93)
        lin_ += linia_u8(X, DOL - A, 5, mo)
        gx, gy = hx, DOL - np.interp(hx, X, A)
    ob += lin_[..., None] * (CZ * 2.4 + lin_[..., None] ** 2 * np.array([.5, .7, .65], 'float32'))
    ob += (.9 * rozmyj(lin_, 6) + 1.5 * rozmyj(lin_, 24))[..., None] * CZ
    # rysowany kontur
    if t > T3:
        a = t - CZAS
        c = np.where(a > 0, 1., 0.).astype('float32') * LINIA
        swiezy = np.where(a > 0, np.exp(-np.maximum(a, 0) / .10), 0).astype('float32') * LINIA
        e = ((c * .85) * (1 - wyp))[..., None] * KONT + (swiezy * 2.6)[..., None] * np.array([1., .92, .88], 'float32')
        ob += e + .7 * rozmyj(e, 5) + 1.0 * rozmyj(e, 22)
    # wypełnienie kolorem na pierwszym uderzeniu i pulsowanie
    if wyp > 0:
        s = 1 + .040 * b
        Mz = cv2.getRotationMatrix2D((540, 830), 0, s)
        kk, rr = cv2.warpAffine(kol, Mz, (W, H), flags=cv2.INTER_CUBIC), cv2.warpAffine(kr, Mz, (W, H), flags=cv2.INTER_CUBIC)[..., None]
        ob += (POSW * (.030 + .42 * b) * (1 - rr[..., 0]) * wyp)[..., None] * np.array([1., .07, .06], 'float32')
        ob = ob * (1 - np.clip(rr, 0, 1) * wyp) + np.maximum(kk, 0) * wyp * (1 + .55 * gasnie(t, SERCE[0], .22, .05) + .12 * b)
        for t0 in SERCE:                           # echo tarczy rozchodzi się od serca
            q = t - t0
            if 0 < q < .8:
                sk = 1 + 1.15 * (1 - math.exp(-q / .38))
                E = cv2.warpAffine(OBR, cv2.getRotationMatrix2D((540, 830), 0, sk), (W, H), flags=cv2.INTER_LINEAR)
                ob += (E * .85 * (1 - q / .8) ** 1.6 * (1 - rr[..., 0]))[..., None] * CZ
    if gx is not None and gx > 0:                  # głowica
        d = np.hypot(xx - gx, yy - gy)
        sil = 1. if t < T3 + .10 else poj
        ob += ((3.2 * np.exp(-(d / 7) ** 2) + .55 * np.exp(-d / 20) + .10 * np.exp(-d / 90)) * sil)[..., None] * np.array([1., .55, .50], 'float32')
    ob = ob * WIN
    ob = kamera(ob, 1.06 - .05 * wyjscie(t, T3, T3 + 1.2) + .015 * max(0, t - 3.2) / 4, cy=830)
    return ton(ob, 1.35, i)


WIN = winieta(.45)
if __name__ == '__main__':
    film('10-tetno', klatka, SEK, 4.30)
