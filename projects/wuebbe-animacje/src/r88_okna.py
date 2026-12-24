"""88 Okna: każda litera WÜBBE jest oknem na inne zdjęcie; kamera przejeżdża przez litery i odsłania całe logo.
Zdjęcia: jcb-pnie, sennebogen, zniwa, pnie, forwarder (../zdjecia, strona firmy)."""
from foto import *

SEK = 9.0
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
NA = ['jcb-pnie', 'sennebogen', 'zniwa', 'pnie', 'forwarder']
KF = [plakat(n, lambda a: kolorki(a, 1.14, 1.04, .02, .98)) for n in NA]
KD = [cv2.resize(zmiekcz(k, 26, .20, (.8, 1., .72)), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) for k in KF]
L = Logo(800, 540, 500)
Z = Znak(L, .55, 95)
JAS = (.40 + .42 * prog(700, 1300, yy))[..., None].astype('float32')
SL = [3.6, 2.6, 2.8, 2.8, 2.8]
LI = [L.duze(n, sl, (x - 330, 1160, x + 330, 1720)) for n, sl, (x, _) in zip(('W', 'U', 'B1', 'B2', 'E'), SL, [(300, 0), (790, 0), (1232, 0), (1622, 0), (1990, 0)])]
SR = [(300, 1510), (790, 1455), (1232, 1510), (1622, 1510), (1990, 1510)]   # środki liter w pliku
WIN = winietaf(.34)
S1 = [1.78, 2.05, 2.62, 2.62, 2.72]                  # skala, przy której litera wypełnia kadr
KC = [(0, 0), (.95, 0), (1.55, 1), (2.15, 1), (2.75, 2), (3.35, 2), (3.95, 3), (4.5, 3), (5.05, 4), (5.6, 4)]


def poz(t):
    """Kamera: (x, y, skala) w układzie pliku logo i numer litery (ułamkowy)."""
    j = 4.
    for (a, x), (b, y) in zip(KC, KC[1:]):
        if t <= b:
            u = plynnie(t, a, b)
            j = x + (y - x) * u
            break
    k = int(min(j, 3.999))
    f = j - k
    x = SR[k][0] * (1 - f) + SR[k + 1][0] * f
    y = SR[k][1] * (1 - f) + SR[k + 1][1] * f
    s = (S1[k] * (1 - f) + S1[k + 1] * f) * (1 - .22 * math.sin(math.pi * f))
    # start z wnętrza litery W, koniec: całe logo
    p = 1 - wyjscie(t, .1, 1.0)
    s = s * (1 + 7 * p ** 1.6)
    x += -118 * p ** .8 if p > 0 else 0
    q = plynnie(t, 5.45, 6.75)
    lx, ly = 1145 + (540 - L.cx) / L.s, 970 + (960 - L.cy) / L.s
    ls = math.exp(math.log(s) * (1 - q) + math.log(L.s) * q)
    w = (1 / ls - 1 / s) / (1 / L.s - 1 / s) if q > 0 else 0
    return x * (1 - w) + lx * w, y * (1 - w) + ly * w, ls, j


def klatka(t, i):
    X, Y, s, j = poz(t)
    q = plynnie(t, 5.45, 6.75)
    k = int(min(j, 3.999))
    f = j - k
    f = f * f * (3 - 2 * f)
    zo = 1.10 - .05 * math.sin(t * .5)
    d = ruch(KD[k], zo / 1, 0, 0, W / 8, H / 8, zap=ZAP / 4)[:H // 4, :W // 4] * (1 - f) + ruch(KD[k + 1], zo, 0, 0, W / 8, H / 8, zap=ZAP / 4)[:H // 4, :W // 4] * f
    ob = cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)
    b = plynnie(t, 6.3, 7.1)
    e = plynnie(t, 6.5, 8.0)                          # na koniec tło wraca do ostrości
    if e > 0:
        ob = ob * (1 - e) + Z.przyciemnij(ruch(KF[4], 1.05 + .010 * (t - 6.5)) * JAS, 1) * e
    al = 0
    for n in range(5):
        gx, gy = 540 + (SR[n][0] - X) * s, 960 + (SR[n][1] - Y) * s
        if abs(gx - 540) > 540 + 330 * s:
            continue
        m = LI[n].rys(s, 540, 960, X, Y)[..., 3:]
        if s > SL[n]:
            m = np.clip((m - .5) * s / SL[n] + .5, 0, 1)      # ostry brzeg także w dużym zbliżeniu
        # zdjęcie w oknie: przy pełnym zbliżeniu cały kadr, w całym logo mniejszy wycinek
        zz = 1.04 * (1 - q) + .46 * q
        fo = ruch(KF[n], zz, 84 * math.tanh((gx - 540) / 420) * (1 - q) + (gx - 540) * q, (gy - 960) * q)
        al = al + m
        ob = ob * (1 - m) + (fo * (1 - b) + b) * m
        # jasny brzeg okna, żeby litera odcinała się od tła
        if b < 1:
            r_ = max(3, min(9, 3 * s)) if s < 6 else 9
            e = np.clip(m[..., 0] - cv2.erode(m[..., 0], np.ones((int(r_), int(r_)))), 0, 1)
            ob = ob * (1 - .85 * e[..., None] * (1 - b)) + .85 * e[..., None] * (1 - b)
    ob = Z.przyciemnij(ob, 0) if b == 0 else ob
    if t > 6.2:
        ob = Z.rys(ob, t, 6.3, litery=False, cien=False)
        ob = naloz(ob, Z.gm, plynnie(t, 7.0, 7.6))
        ob = naloz(ob, Z.pod, plynnie(t, 7.2, 7.8))
    return wyj(ob * WIN, i)


PY = Pyl(100, 88, (1., .9, .6), .12, 18, -10)


def tlo_(t, i):
    ob = ruch(KF[4], 1.06 + .025 * math.sin(t * 1.05), 14 * math.sin(t * 1.05), 0)
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


start('88-okna', klatka, SEK, 8.4, tlo_, 'jesien-forwarder')
