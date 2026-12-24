"""83 Przecięcie: piła z logo rozcina zdjęcie jak deskę, sypią się trociny, pod spodem jest nocna praca w polu.
Zdjęcia: ../zdjecia/forwarder.jpg i ../zdjecia/noc.jpg (strona firmy)."""
from foto import *

SEK = 7.5
Y0 = 1010                                            # wysokość cięcia
A = Scena('forwarder', 2.02, 440, 520, 540, 1420, 190, 60, 150, 640, lambda a: kolorki(a, 1.12, 1., .03, .76), plan=False)
B = Scena('noc', 2.0, 445, 590, 540, 1605, 225, 0, 190, 740, lambda a: kolorki(a, 1.12, 1.02, -.02, .92))
KA = A.rys(1.0)
ZA = A.rys(1.12)
L = Logo(800, 540, 478)
Z = Znak(L, .42)
PI, KO = L.duze('ring', .55), L.duze('kolo', .55)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(83)

# brzeg deski: jasne drewno ze słojami
B_H = 26
_n = cv2.GaussianBlur(r.normal(0, 1, (B_H, W + 80)).astype('float32'), (0, 0), sigmaX=26, sigmaY=.8)
_n = _n / _n.std()
DESKA = (lin(np.array([214, 170, 112], 'float32') / 255) * (1 + .22 * _n[..., None])).clip(.02, 1).astype('float32')


def polowa(kl, gora):
    """Połowa zdjęcia z widocznym drewnianym brzegiem jako warstwa."""
    a = np.zeros((H, W, 4), 'float32')
    if gora:
        a[:Y0, :, :3], a[:Y0, :, 3] = kl[:Y0], 1
        a[Y0:Y0 + B_H, :, :3], a[Y0:Y0 + B_H, :, 3] = DESKA[:, :W] * .62, 1
    else:
        a[Y0:, :, :3], a[Y0:, :, 3] = kl[Y0:], 1
        a[Y0:Y0 + B_H, :, :3] = DESKA[::-1, :W]
    return a


TA, TB = .35, 1.75                                   # piła w kadrze
GD, DD = polowa(KA, True), polowa(KA, False)

n = 1300
tw = r.uniform(TA, TB, n)
WI = Wiory(tw, -260 + (tw - TA) / (TB - TA) * 1500 - r.uniform(60, 330, n), Y0 + r.normal(0, 6, n), -r.uniform(100, 1500, n), -r.uniform(200, 1900, n) + (r.random(n) < .35) * 1700, 84,
           rozm=(5, 27), zycie=1.8)


def xp(t):
    return -260 + (t - TA) / (TB - TA) * 1500


def pila(t):
    """Położenie, wielkość i kąt piły."""
    s0, s1 = 1000 / 1080, L.s
    x, y, s = xp(t), Y0, s0
    if t > TB:
        v = plynnie(t, TB, 3.35)
        P0, P1, P2 = (xp(TB), Y0), (1420, 420), (L.ox, L.oy)
        q = v
        x = (1 - q) ** 2 * P0[0] + 2 * q * (1 - q) * P1[0] + q * q * P2[0]
        y = (1 - q) ** 2 * P0[1] + 2 * q * (1 - q) * P1[1] + q * q * P2[1]
        s = s0 + (s1 - s0) * v
    kat = 900 * t if t < 2.2 else 900 * 2.2 + 900 * 2.4 * (1 - math.exp(-(t - 2.2) / 1.0)) / 2.4
    return x, y, s, kat


T_K = 5.6
K_K = 900 * 2.2 + 900 * (1 - math.exp(-(T_K - 2.2)))


def klatka(t, i):
    o = plynnie(t, 1.5, 3.0)                        # rozchodzenie się połówek
    zb = 1.10 - .10 * wyjscie(t, 1.5, 3.4) + .02 * plynnie(t, 3, SEK + 2)
    if t < 1.45:
        ob = KA.copy()
        kr = min(max(xp(t) + 40, 0), W)
        k = np.clip((kr - xx) / 60, 0, 1) * np.clip(1 - np.abs(yy - Y0 - 6) / 9, 0, 1)
        ob *= (1 - k * .96)[..., None]
        kb = np.clip((kr - xx) / 60, 0, 1) * np.clip(1 - np.abs(yy - Y0 - 17) / 3, 0, 1)
        ob = ob * (1 - kb[..., None]) + DESKA[12, :W][None] * kb[..., None]
    else:
        ob = B.rys(zb, 20 * math.sin(t * .4), 0, .03 * (1 - wyjscie(t, 1.5, 4.5)))
        if o < .999:
            u = o ** 1.6 * 1250
            pr = (plynnie(t + .017, 1.5, 3.0) ** 1.6 - plynnie(t - .017, 1.5, 3.0) ** 1.6) * 1250
            for q, dy, kt in ((DD, u, 7 * o), (GD, -u, -5 * o)):
                w = przy(q, 1 + .05 * o, 0, dy + (0 if q is GD else 10), 540, Y0, kt)
                w = smuga(w, 0, pr * .9)              # rozmycie ruchu rozjeżdżających się połówek
                c = cv2.resize(cv2.blur(cv2.resize(w[..., 3], None, fx=.25, fy=.25), (41, 41)), (W, H))
                ob = ob * (1 - .62 * c[..., None])
                ob = naloz(ob, w)
    # lampy ładowarki rozjarzają się po odsłonięciu
    for lx, ly, rr, mc, t0 in ((594, 222, 105, .8, 2.7), (408, 277, 70, .6, 2.85), (282, 262, 46, .5, 3.0)):
        k = mc * wyjscie(t, t0, t0 + .4) * (1 + .03 * math.sin(t * 5))
        if k > 0:
            px, py = B.pkt(lx, ly, zb, 20 * math.sin(t * .4))
            ob = ob + (np.clip(blask(px, py, rr) - .012, 0, None) * k)[..., None] * np.array([1., .95, .82], 'float32')
    x, y, s, kat = pila(t)
    if t > 2.2:
        ob = Z.przyciemnij(ob, plynnie(t, 2.4, 3.6))
    if t < 3.4:
        kat2 = kat - K_K
        dr = 30 * (1 - plynnie(t, 1.9, 3.3))
        sm, cn = 0, 0
        for j in range(14):
            q = PI.rys(s, x, y, OS_X, OS_Y, kat2 + dr * ((j + .5) / 14 - .5))
            sm = sm + q / 14
        ko = KO.rys(s, x, y, OS_X, OS_Y)
        c = rozmyj(np.maximum(sm[..., 3], ko[..., 3]), 26)
        ob = ob * (1 - .5 * cv2.warpAffine(c, np.float32([[1, 0, 10], [0, 1, 26]]), (W, H))[..., None])
        ob = naloz(naloz(ob, sm), ko)
    else:
        ob = naloz(naloz(ob, obroc(Z.ring, -(kat - K_K), L.ox, L.oy)), Z.kolo)
    ob = Z.rys(ob, t, 2.85, ring=False, kolo=False, cien=False)
    ob = WI.rys(ob.astype('float32').copy(), t)
    return wyj(ob * WIN, i)


WIN = winietaf(.36)
PY = Pyl(90, 83, (.75, .85, 1.), .10, 14, -10)


def tlo_(t, i):
    ob = B.rys(1.03 + .012 * math.sin(t * 1.05), 18 * math.sin(t * 1.05), 0, .012)
    for lx, ly, rr, mc in ((594, 222, 105, .8), (408, 277, 70, .6), (282, 262, 46, .5)):
        px, py = B.pkt(lx, ly, 1.03, 18 * math.sin(t * 1.05))
        ob = ob + (np.clip(blask(px, py, rr) - .012, 0, None) * mc * (1 + .05 * math.sin(t * 3 + lx)))[..., None] * np.array([1., .95, .82], 'float32')
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


start('83-przeciecie', klatka, SEK, 6.4, tlo_, 'ladowarka-noc')
