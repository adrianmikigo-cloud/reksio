"""87 Park maszyn: prawdziwe maszyny firmy wjeżdżają po kolei do zielonego studia, za nimi obraca się piła z logo.
Zdjęcia: jcb-pole, sennebogen, albach, noc, deere (../zdjecia, strona firmy), wycięte z tła."""
from foto import *

SEK = 9.0
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
POD = 1400                                           # linia kół
L = Logo(800, 540, 520)
Z = Znak(L, 0)
RI = L.duze('ring', .55)
KO = L.duze('kolo', .55)

# studio: ciemna zieleń, światło z góry za maszyną, podłoga z odblaskiem
s = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 860) / 640) ** 2) * 1.3)
ST = (np.array([.0035, .0085, .0042], 'float32') + s[..., None] * np.array([.042, .105, .020], 'float32')).astype('float32')
pd = prog(1290, 1480, yy)
fl = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 1500) / 260) ** 2) * 1.2)
ST = ST * (1 - .55 * pd[..., None]) + (pd * fl)[..., None] * np.array([.062, .100, .040], 'float32')
r = np.random.default_rng(87)
bet = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('float32'), (0, 0), 1.6)
bet2 = szum(3, W, H, 220, 4)[:H, :W]
ST *= (1 + pd * (.10 * bet / bet.std() + .5 * (bet2 - .5)))[..., None]
ST = ST.clip(0, None).astype('float32')
WIN = winietaf(.35)

# nazwa, wycinek, skala, punkt podparcia (x, y), jasność
M_ = [('jcb-pole', (40, 100, 640, 600), 1.72, 335, 558, .95), ('sennebogen', (110, 20, 890, 520), 1.34, 500, 490, .92),
      ('albach', (230, 100, 1000, 660), 1.32, 630, 634, .92), ('noc', (150, 60, 1000, 620), 1.22, 560, 585, 1.0), ('deere', (100, 150, 790, 570), 1.52, 440, 530, .95)]
MA = []
for n, (x0, y0, x1, y1), sk, px, py, js in M_:
    m = maskaz(n)
    if n == 'jcb-pole':
        m[:, round(618 * FZ):] = 0
    w = wytnij(n, x0, y0, x1, y1, ton_=lambda a: kolorki(a, 1.15, 1., .01, js), m=m)
    MA.append((w, sk, px, py))
    _ = maska
    from foto import _cache
    _cache.clear()
WE = [.0, 1.15, 2.30, 3.45, 4.60]                    # wjazdy
DW = .80


def ustaw(j, t):
    """Przesunięcie maszyny w poziomie i prędkość."""
    def f(t):
        x = 1350 * (1 - wyjscie(t, WE[j] - .12, WE[j] + DW)) if j else 1350 * (1 - wyjscie(t, WE[j] - .45, WE[j] + DW - .2))
        x += 26 * (1 - (t - WE[j]) / 1.2) if t > WE[j] - .5 else 0
        if j < 4 and t > WE[j + 1] - .22:
            u = (t - WE[j + 1] + .22) / .62
            x -= 1500 * min(u, 1.2) ** 2.4
        elif j == 4:
            x = max(x, 0) if t < WE[4] + 1.2 else 0
        return x
    return f(t), (f(t + .01) - f(t - .01)) / .02 / FPS


def klatka(t, i):
    o = plynnie(t, 5.7, 7.0)
    ob = ST * (1 + .10 * math.sin(t * 1.3))
    # wielka piła w tle: przy każdym wjeździe obraca się o ząb dalej
    kt = 0
    for w in WE:
        kt += 72 * wych(t, w - .1, w + .75, 1.2)
    kt += 6 * t
    kt = kt - (72 * 5 + 6 * 7.0)
    if t > 7:
        kt = 0
    s0 = 1130 / 1080
    s = s0 + (L.s - s0) * o
    X, Y = 540 + (L.ox - 540) * o, 830 + (L.oy - 830) * o
    rg = RI.rys(s, X, Y, OS_X, OS_Y, -kt)
    kl = KO.rys(s, X, Y, OS_X, OS_Y)
    ob = naloz(ob, rg, .12 + .88 * o, 1.)
    ob = naloz(ob, kl, .10 + .90 * o, 1.)
    ob = Z.rys(ob, t, 5.9, ring=False, kolo=False, cien=False)
    for j, (w, sk, px, py) in enumerate(MA):
        if t < WE[j] - .5 or (j < 4 and t > WE[j + 1] + .55):
            continue
        dx, v = ustaw(j, t)
        if abs(dx) > 1400:
            continue
        sk = sk * (1 + .02 * (t - WE[j])) if j < 4 else sk * (1 + .02 * min(t - WE[j], 1.2) + .015 * plynnie(t, 5.8, SEK + 2))
        q = w.rys(sk, 540 + dx, POD + (55 if j == 4 else 0) * o, px, py, -.0008 * v * 0)
        q = smuga(q, abs(v) * .8)
        a = q[..., 3]
        # cień na podłodze: rozmyty, spłaszczony obrys
        c = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA)
        c = cv2.warpAffine(c, np.float32([[1, 0, 0], [0, .16, (POD + 26) / 4 * .84 + 2]]), (270, 480))
        c = cv2.GaussianBlur(c, (0, 0), 7)
        ob = ob * (1 - .85 * np.clip(cv2.resize(c, (W, H)) * 1.5, 0, 1)[..., None])
        # odbicie w podłodze
        P2 = POD + 6
        f = cv2.warpAffine(q, np.float32([[1, 0, 0], [0, -1, 2 * P2]]), (W, H))
        f = cv2.GaussianBlur(f, (0, 0), 7)
        ob = naloz(ob, f, 1 * (.16 * np.clip(1 - (yy - P2) / 260, 0, 1) * (yy > P2))[..., None])
        ob = naloz(ob, q)
    return wyj(ob * WIN, i)


def tlo_(t, i):
    ob = ST * (1 + .10 * math.sin(t * 1.05))
    x = 540 + 420 * math.sin(t * 1.05)
    ob = ob + (np.exp(-((xx - x - (yy - 800) * .25) / 190) ** 2) * (1 - .6 * pd))[..., None] * np.array([.010, .026, .006], 'float32')
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


PY = Pyl(110, 87, (.8, 1., .5), .10, 14, -16)
start('87-park-maszyn', klatka, SEK, 7.9, tlo_, 'studio-zielone')
