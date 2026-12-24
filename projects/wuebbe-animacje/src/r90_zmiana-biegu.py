"""90 Zmiana biegu: zębatka z logo przeskakuje o ząb, a przy każdym skoku kolejne zdjęcie wychodzi z jej środka na cały kadr.
Zdjęcia: drzewo, grabie, sennebogen, zniwa-dron, pnie, jcb-pnie (../zdjecia, strona firmy)."""
from foto import *

SEK = 8.5
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
NA = ['drzewo', 'grabie', 'sennebogen', 'zniwa-dron', 'pnie', 'jcb-pnie']
KA = [plakat(n, lambda a: kolorki(a, 1.15, 1.04, .015, .92)) for n in NA[:-1]]
_P = dict(sk=1.66, sx=1152, sy=560, X=540, Y=1725)
KA.append(plakat('jcb-pnie', lambda a: kolorki(a, 1.15, 1.04, .015, .92), **_P, gora=20, dol=130, y_a=9, y_b=585))
# zdjęcie kończy się tuż nad dachem ciągnika: wyżej dokładam mgłę w kolorze nieba i kurzu z tego samego kadru
_h = KA[-1]
gy = int(1725 + (9 - 560) * 1.66 + ZAP)
_T = cv2.GaussianBlur(_h[gy - 6:gy + 4].mean(0)[None], (0, 0), sigmaX=60, sigmaY=.1)
_g = np.clip((gy - np.arange(_h.shape[0], dtype='float32')) / 620, 0, 1)[:, None, None]
_mg = szum(9, _h.shape[1], _h.shape[0], 420, 4)[:_h.shape[0], :_h.shape[1], None] - .5
_M = (_T * (1 - .8 * _g) + np.array([.20, .165, .14], 'float32') * .8 * _g) * (1 - .62 * _g) * (1 + 1.5 * _mg * np.clip(_g * 3, 0, 1))
w = np.clip((np.arange(_h.shape[0]) - gy + 10) / 12, 0, 1)[:, None, None].astype('float32')
KA[-1] = (_h * w + _M * (1 - w)).clip(0, None).astype('float32')
L = Logo(780, 540, 462)
Z = Znak(L, .5, 90)
RI, KO = L.duze('ring', .6), L.duze('kolo', .6)
WIN = winietaf(.36)
CX, CY, RZ = 540, 930, 1000 / 1080                   # środek i skala dużej zębatki
RD = 322                                             # otwór zębatki w układzie pliku
TK = [.55, 1.45, 2.30, 3.10, 3.90]                   # chwile skoku
DYM = [szum(20 + j, 540, 960, 260, 5)[:960, :540] for j in range(2)]


def kolo_(R, cx, cy, mk=1.2):
    return np.clip((R - np.hypot(xx - cx, yy - cy)) / mk + .5, 0, 1)[..., None]


def foto_(j, t, z=1.):
    """Zdjęcie j w ruchu: powolny najazd."""
    return ruch(KA[j], z * (1.05 + .012 * t), 10 * math.sin(t * .7 + j), 0, CX, CY)


def kurz(ob, t, moc=1.):
    """Prawdziwy pył ze zdjęcia dostaje ruch: dwie warstwy dymu w jego kolorze."""
    q = 0
    for j, d in enumerate(DYM):
        q = q + cv2.warpAffine(d, np.float32([[1.5, 0, -130 + (60 + 50 * j) * math.sin(t * 1.0472 + j)], [0, 1.5, -240 + 50 * math.cos(t * 1.0472 + j * 2)]]), (540, 960), borderMode=cv2.BORDER_REFLECT) * .5
    q = cv2.resize(prog(.45, .85, q), (W, H)) * np.exp(-((yy - 1010) / 420) ** 2) * moc * .42
    return ob * (1 - q[..., None]) + q[..., None] * np.array([.50, .36, .25], 'float32')


def klatka(t, i):
    k = sum(t >= x for x in TK)                      # ile skoków już było
    o = plynnie(t, 4.75, 5.9)                        # odlot do logo
    s = RZ + (L.s - RZ) * o
    cx, cy = CX + (L.ox - CX) * o, CY + (L.oy - CY) * o
    # skok: krótkie cofnięcie, przeskok z przestrzeleniem
    kt = 0
    for x in TK:
        kt += 60 * wych(t, x - .06, x + .34, 2.2) - 5 * math.exp(-((t - x + .10) / .05) ** 2)
    kt -= 300
    kt -= 60 * (1 - plynnie(t, 4.7, 6.1))
    tu = TK[k - 1] if k else -1
    ob = foto_(k, t)
    if k == 5:
        ob = kurz(ob, t, plynnie(t, 4.0, 5.0))
    u = wyjscie(t, tu, tu + .55)
    if k and u < 1:                                  # zdjęcie rozchodzi się z otworu na cały kadr
        m = kolo_(RD * RZ + 1100 * u ** 1.15, CX, CY, 2)
        ob = foto_(k - 1, t) * (1 - m) * (1 - .3 * u) + ob * m
        d = np.hypot(xx - CX, yy - CY) - (RD * RZ + 1100 * u ** 1.15)
        ob = ob + (np.exp(-np.abs(d) / 7) * (1 - u) * .8)[..., None]
    ob = Z.przyciemnij(ob, plynnie(t, 4.9, 6.0))
    # w otworze czeka następne zdjęcie
    if k < 5:
        p = wych(t, tu + .12, tu + .5, 1.2) if k else 1
        if p > 0:
            m = kolo_(RD * RZ * max(p, .01), CX, CY)
            ob = ob * (1 - m) + ruch(KA[k + 1], .62, 0, 0, CX, CY) * m * 1.02
    q = RI.rys(s, cx, cy, OS_X, OS_Y, -kt)
    c = rozmyj(q[..., 3], 24)
    ob = ob * (1 - .55 * cv2.warpAffine(c, np.float32([[1, 0, 0], [0, 1, 20]]), (W, H))[..., None])
    ob = naloz(ob, q)
    kk = wych(t, 4.35, 4.95, 1.6)
    if kk > 0:
        ob = naloz(ob, KO.rys(s * max(kk, .02), cx, cy, OS_X, OS_Y), min(kk * 1.5, 1))
    ob = Z.rys(ob, t, 5.0, ring=False, kolo=False, cien=False)
    return wyj(ob * WIN, i)


PY = Pyl(110, 90, (1., .82, .6), .12, 26, -9)


def tlo_(t, i):
    ob = kurz(ruch(KA[5], 1.05, 12 * math.sin(t * 1.0472), 0), t)
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


start('90-zmiana-biegu', klatka, SEK, 7.4, tlo_, 'traktor-pyl')
