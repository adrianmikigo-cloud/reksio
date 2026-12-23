"""13 Płynny metal: krople chromu spadają, zlewają się i same układają w logo, na końcu metal nabiera kolorów."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
caly = np.maximum.reduce([M[i] for i in ('obwodka', 'ring', 'reksio', 'fight-team')])
SD = odl(caly)
SD = SD + .5
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)


CZY = kol / np.maximum(kr, .02)
BIA = prog(.25, .8, CZY.min(-1))[..., None]


def faza(d, R):
    s = np.clip(d / R, 0, 1)
    return R * np.sqrt(np.clip(1 - (1 - s) ** 2, 0, 1))


# końcowy relief: każda część ma własną zaokrągloną krawędź
lit = M['reksio']
ram = np.clip(M['obwodka'] - M['tarcza'], 0, 1) * (1 - lit)
HK = np.zeros((H, W), 'float32')
for m, R in ((M['ring'] * (1 - M['obwodka']), 8), (ram, 13), (M['piesci-biale'], 6), (M['piesci-czerwone'], 6), (lit, 11), (M['fight-team'], 8)):
    HK = np.maximum(HK, faza(odl(m), R) * (m > .3))
HK = cv2.GaussianBlur(HK, (0, 0), 1.9)
KGY, KGX = [g.astype('float32') for g in np.gradient(HK)]
FAL = [np.pad(szum(60 + j, 1200, 2100, 260, 3), ((0, H), (0, W)), mode='wrap') for j in range(2)]
ODL = np.hypot(xx - 540, yy - 830)


def studio(n=700):
    """Otoczenie odbite w chromie: ciemne studio, okno światła u góry, czerwona i biała listwa po bokach."""
    v, u = np.mgrid[-1.6:1.6:n * 1j, -1.6:1.6:n * 1j].astype('float32')
    e = .055 + .50 * prog(-.05, -1.15, v) + .16 * prog(.30, 1.3, v)
    e = e * (1 - .93 * np.exp(-((v - .10) / .13) ** 2))
    g = lambda a, b, s: prog(a - s, a + s, u) * (1 - prog(b - s, b + s, u))
    h = lambda a, b, s: prog(a - s, a + s, v) * (1 - prog(b - s, b + s, v))
    bia = 2.6 * g(-.85, -.25, .05) * h(-1.05, -.55, .05) + 1.5 * g(.05, .62, .05) * h(-1.1, -.72, .05) + 1.3 * g(-1.25, -1.10, .03) * h(-.6, .8, .1) + .8 * g(-.4, .5, .1) * h(.72, .84, .03)
    cz = 1.9 * g(1.02, 1.22, .03) * h(-.8, .9, .1) + .5 * g(.55, .75, .06) * h(.45, 1.1, .1)
    return np.dstack([(e + bia) * 1.0 + cz, (e + bia) * 1.01 + cz * .05, (e + bia) * 1.05 + cz * .04]).astype('float32')


ENV = studio()
r = np.random.default_rng(9)
#        chwila wpadnięcia, x, promień kropli
KR = [(.32, 540, 92), (.55, 470, 70), (.74, 622, 78), (.92, 520, 60), (1.08, 585, 88), (1.24, 480, 66), (1.38, 560, 74), (1.52, 610, 56)]


def smin(a, b, q):
    h_ = np.clip(.5 + .5 * (b - a) / q, 0, 1)
    return b + (a - b) * h_ - q * h_ * (1 - h_)


def klatka(t, i):
    # pole odległości cieczy: dodatnie w środku
    obj = sum(math.pi * R * R * float(prog(t0 - .02, t0 + .20, t)) for t0, _, R in KR)
    rad = math.sqrt(obj * 2.1 / math.pi + 1e-3)
    m = np.clip((t - 1.55 - ODL / 2600) / 1.15, 0, 1)
    m = m * m * (3 - 2 * m)
    if m.min() < 1:
        dr = 0.
        for t0, a, R in KR:                        # kałuża drży po każdej kropli
            q = t - t0
            if q > 0:
                dr = dr + .16 * R * math.exp(-q / .28) * np.sin(ODL / 34 - 17 * q) * np.exp(-ODL / 420)
        kat = np.arctan2(yy - 830, xx - 540)
        d = rad * (1 + .05 * np.sin(3 * kat + 2.2 * t) + .035 * np.sin(5 * kat - 3.1 * t)) - ODL if rad > 4 else np.full((H, W), -500., 'float32')
        d = d.astype('float32')
        for t0, a, R in KR:
            q = t0 - t
            if -.02 < q < .55:
                yk = 830 - (q * 1500 + 1700 * q * q) - rad * .2
                roz = 1 + .5 * min(q + .1, .5)
                e = R - np.hypot((xx - a) * roz, (yy - yk) / roz)
                d = -smin(-d, -e, 60)
        d = d * (1 - m) + SD * m + 13 * np.sin(math.pi * m) * (FAL[0][int(200 + 90 * t):, int(120 * t):][:H, :W] - .5) * 2
    else:
        d, dr = SD, 0.
    R = 150 * (1 - m) ** 1.6 + 12
    h_ = faza(d, R) + dr * (d > 0) * .4
    sg = 1.2 + 5 * float((1 - m).mean())
    h_ = cv2.GaussianBlur(h_.astype('float32'), (0, 0), sg)
    gy, gx = np.gradient(h_)
    e = float(prog(2.65, 3.35, t))
    # drobne płynięcie powierzchni
    f = FAL[1][int(60 * t):, int(300 + 45 * t):][:H, :W]
    fy, fx = np.gradient(cv2.GaussianBlur(f, (0, 0), 5) * (170 * (1 - .82 * e)))
    gx = gx * (1 - e) + KGX * e + fx * .6
    gy = gy * (1 - e) + KGY * e + fy * .6
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx * nz, -gy * nz
    ob_ = .55 * math.sin(.75 * (t - 1.0))          # światło obchodzi logo dookoła
    Rx = 2 * nz * nx + (xx - 540) / 1100 + (yy - 830) / 1800 * e + ob_ * .8
    Ry = 2 * nz * ny + (yy - 1130) / 900 * e + (yy - 1050) / 1500 * (1 - e)
    sk = ENV.shape[0] / 3.2
    odb = cv2.remap(ENV, ((Rx + 1.6) * sk).astype('float32'), ((Ry + 1.6) * sk).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = np.clip(d + .5, 0, 1)[..., None]
    # barwienie: kolor rozlewa się od środka tarczy
    c = prog(0, 170, (t - 3.35) * 900 - ODL)[..., None]
    lum = odb.mean(-1, keepdims=True)
    lak = CZY * (.50 + .80 * np.clip(lum, 0, 1.1)) + odb * .16
    lak = lak * (1 - BIA) + (.55 + .55 * odb) * BIA                # rama i podpis zostają satynowym chromem
    kon = float(prog(5.3, 6.4, t)) * .55           # na koniec spokojniej, barwy zbliżone do znaku
    lak = lak * (1 - kon) + (CZY * (1 - BIA) + BIA * (.80 + .45 * odb) + odb * .05 * (1 - BIA)) * kon
    met = odb * (1.2 + .35 * e) * (1 - c) + lak * c
    czolo = np.exp(-(((t - 3.35) * 900 - ODL - 60) / 60) ** 2)[..., None]
    met += czolo * odb * .8
    # tło: ciemny, lekko lśniący blat
    tl = (.0025 + .0135 * np.exp(-(((yy - 860) / 560) ** 2 + ((xx - 540) / 480) ** 2)))[..., None] * np.array([1., .95, 1.0], 'float32')
    cie = rozmyj(np.roll(a[..., 0], (16, 8), (0, 1)), 16)[..., None]
    pod = rozmyj((met * a), 60) * .13 + rozmyj(met * a, 14) * .03
    ob = (tl + pod * .55) * (1 - .75 * cie)
    ob = ob * (1 - a) + met * a
    ob += .15 * rozmyj(np.clip(ob - 1.3, 0, 4), 9) + .12 * rozmyj(np.clip(ob - 1.3, 0, 4), 30)
    ob = kamera(ob, 1.10 - .10 * wyjscie(t, 1.4, 3.6) + .035 * max(0, t - 3.6) / 4)
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('13-plynny-metal', klatka, SEK, 7.0)
