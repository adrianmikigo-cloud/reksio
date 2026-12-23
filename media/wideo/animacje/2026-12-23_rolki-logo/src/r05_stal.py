"""05 Stal: palnik obrysowuje logo, lecą iskry, metal stygnie od białego przez czerwień do kolorów klubu."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
stal = tlo('tlo_stal_9x16.jpg') * winieta(.55) * .62
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'ring', 'reksio', 'fight-team', 'piesci-biale', 'piesci-czerwone')}


def P(a, b):
    return x + a * k, y + b * k


# kolejność cięcia: tarcza od góry w obie strony, ring, pięści, litery, podpis
lr, nr = czesci(M['reksio'])
lf, nf = czesci(M['fight-team'])
Z = [(M['obwodka'], .10, 1.55, P(590, 42), True)]
lg, ng = czesci(M['ring'])
Z += [((lg == j).astype('float32'), 1.05 + .06 * n, 1.95, None, True) for n, j in enumerate(ng)]
Z += [(M['piesci-biale'], 1.5, 2.3, None, False), (M['piesci-czerwone'], 1.6, 2.35, None, False)]
Z += [((lr == j).astype('float32'), 1.75 + .16 * n, 2.65 + .16 * n, None, True) for n, j in enumerate(nr)]
Z += [((lf == j).astype('float32'), 2.75 + .07 * n, 3.2 + .07 * n, None, True) for n, j in enumerate(nf)]
CZAS = np.full((H, W), 1e3, 'float32')            # kiedy piksel został podgrzany
KRAW = np.full((H, W), 1e3, 'float32')
CALY = np.zeros((H, W), 'float32')
WYP = np.full((H, W), 1e3, 'float32')             # kiedy kształt jest już wycięty
tory = []
for m, a, b, st, ob_ in Z:
    c, d, tt = tor(m, a, b, st, ob_, 24)
    bl = d < KRAW
    CZAS[bl], KRAW[bl] = c[bl], d[bl]
    WYP[(m > .02) & (WYP > 900)] = b
    CALY = np.maximum(CALY, m)
    tory += [q for q in tt if len(q) > 50]
WYP[WYP > 900] = 3.2
WYP = cv2.GaussianBlur(WYP, (0, 0), 3)
SZ = szum(6, W, H, 40, 4)

# iskry z każdego palnika
r = np.random.default_rng(4)
isk = []
GL = []
for q in tory:
    q = q[np.argsort(q[:, 0])]
    T = np.arange(q[0, 0], q[-1, 0], 1 / 240)
    X, Y = np.interp(T, q[:, 0], q[:, 1]), np.interp(T, q[:, 0], q[:, 2])
    GL.append((T, X, Y))
    waga = min(1, len(q) / 900)
    ile = r.poisson(max(.15, 3.2 * waga), len(T))
    n = ile.sum()
    TT, XX, YY = (np.repeat(v, ile) for v in (T, X, Y))
    kat = r.uniform(-math.pi, 0, n) + r.normal(0, .5, n)
    v = r.gamma(2.2, 260, n) * (.6 + .5 * waga)
    isk.append(np.c_[XX, YY, np.cos(kat) * v, np.sin(kat) * v - 120, TT + r.uniform(0, 1 / 240, n), r.gamma(2.6, .19, n).clip(.08, 1.5), r.uniform(.5, 1.6, n)])
# ostatni snop, gdy logo jest gotowe
n = 900
kat = r.uniform(-math.pi, math.pi, n)
b_ = r.integers(0, len(tory), n)
px = np.array([tory[j][r.integers(len(tory[j]))] for j in b_])
v = r.gamma(2, 300, n)
isk.append(np.c_[px[:, 1], px[:, 2], np.cos(kat) * v, np.sin(kat) * v - 200, 3.62 + r.uniform(0, .09, n), r.gamma(3, .24, n).clip(.1, 1.9), r.uniform(.5, 1.7, n)])
ISK = np.concatenate(isk).astype('float64')
print('iskry', len(ISK))


def zar(c):
    """Barwa rozgrzanego metalu dla temperatury 0..1."""
    c = np.clip(c, 0, 1.2)[..., None]
    return np.concatenate([2.6 * c ** 1.7, 1.55 * c ** 3.6, 1.0 * c ** 8], -1)


def klatka(t, i):
    a = t - CZAS
    sz = 2.6 + 8 * (1 - np.exp(-np.maximum(a, 0) / .35))
    ciepl = np.where(a > 0, np.exp(-np.maximum(a, 0) / .62), 0) * np.exp(-(KRAW / sz) ** 2)
    ciepl = ciepl + np.where(a > 0, np.exp(-np.maximum(a, 0) / .05), 0) * np.exp(-(KRAW / 7) ** 2) * .5
    # po zamknięciu konturu całe pole rozgrzewa się i stygnie
    b = t - WYP
    pole = np.clip(b / .12, 0, 1) * np.exp(-np.maximum(b, 0) / .50) * CALY
    raz = gasnie(t, 3.60, .50, .06) * CALY
    ciepl = np.maximum(ciepl, np.maximum(pole * .78, raz * .92) * (.80 + .4 * SZ))
    # kolory wychodzą spod żaru dopiero, gdy metal stygnie
    wid = np.clip((b - .05) / .55, 0, 1)[..., None]
    wid = np.maximum(wid, float(prog(3.6, 3.7, t)))
    ob = stal * (1 - kr * wid) + kol * wid
    rowek = np.where(a > 0, 1, 0) * np.exp(-(KRAW / 2.0) ** 2) * (1 - wid[..., 0])
    ob = ob * (1 - .85 * rowek[..., None])
    z = zar(ciepl).astype('float32')
    ob = ob * (1 - np.clip(ciepl * 1.3, 0, 1)[..., None]) + z
    # palniki i iskry
    buf = np.zeros((H, W, 3), 'float32')
    iskry(buf, ISK, t, 1500., 1.5, .024, 1.5)
    lampa = np.zeros((H // 4, W // 4), 'float32')
    ile = max(1, sum(1 for T, _, _ in GL if T[0] <= t <= T[-1])) ** .6
    for T, X, Y in GL:
        if T[0] <= t <= T[-1]:
            j = min(int((t - T[0]) * 240), len(T) - 1)
            s = min(1, len(T) / 200)
            cv2.circle(lampa, (int(X[j] / 4), int(Y[j] / 4)), 2, float(6. / ile * s * (1 + .25 * math.sin(97 * t + X[j]))), -1)
    lam = cv2.GaussianBlur(lampa, (0, 0), 1.6) * 1.6 + cv2.GaussianBlur(lampa, (0, 0), 11) * 3.2
    swi = cv2.GaussianBlur(lampa, (0, 0), 60) * 62
    lam, swi = cv2.resize(lam, (W, H)), cv2.resize(swi, (W, H))
    ob += (stal * swi[..., None] * 1.6 + .03 * swi[..., None]) * np.array([1., .80, .55], 'float32') * (1 - .6 * kr * wid)
    ob += lam[..., None] * np.array([1., .88, .70], 'float32')
    ob += .50 * rozmyj(z, 7) + .42 * rozmyj(z, 30) + .38 * rozmyj(z, 95) * (1 + 3 * stal)
    ob += buf * 1.5 + 1.1 * rozmyj(buf, 3) + 2.2 * rozmyj(buf, 11)
    ob = kamera(ob, 1.05 - .05 * wyjscie(t, 0, 4) + .012 * max(0, t - 4) / 3 + .02 * gasnie(t, 3.6, .22), 4 * gasnie(t, 3.6, .12) * math.sin(70 * t), 0)
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('05-stal', klatka, SEK, 6.7)
