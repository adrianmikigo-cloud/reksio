"""64 Kręgi w zbożu: nocą nad pole nadlatuje spodek, kładzie łany i zostawia logo widoczne z góry.

Położone zboże to smugi wzdłuż pola kierunków, jaśniejsze zależnie od kąta do światła. Stojące łany rzucają cień na brzegach.
"""
from silnik import *

SEK = 8.0
k, x, y = polozenie(.84, 850)
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
POLE = tlo('tlo_pole-zboza_9x16.jpg')
r = np.random.default_rng(64)


@njit(fastmath=True, cache=True)
def smugi(S, U, V, L):
    """Szum rozmazany wzdłuż pola kierunków: leżące źdźbła."""
    h, w = S.shape
    out = np.empty((h, w), np.float32)
    for j in range(h):
        for i in range(w):
            s, n = S[j, i], 1.
            for z in (-1., 1.):
                a, b = float(i), float(j)
                for q in range(L):
                    ia, ib = int(a), int(b)
                    u, v = U[ib, ia], V[ib, ia]
                    a += u * z
                    b += v * z
                    if a < 0 or b < 0 or a >= w - 1 or b >= h - 1:
                        break
                    s += S[int(b), int(a)]
                    n += 1
            out[j, i] = s / n
    return out


def lan(kat, L=17):
    S = r.random((H, W)).astype('float32')
    S = S * .75 + cv2.GaussianBlur(r.random((H, W)).astype('float32'), (0, 0), 1.6) * 1.2
    a = smugi(S, np.cos(kat).astype('float32'), np.sin(kat).astype('float32'), L)
    a = (a - a.mean()) / a.std()
    return np.clip(1 + a * .26, .25, 1.9)


dx, dy = xx - W / 2, yy - 850
wir = np.arctan2(dy, dx) + math.pi / 2 + .25 + .22 * (szum(641, W, H, 160, 3) - .5) * 2
prom = wir + math.pi / 2 - .1
LEZY_B, LEZY_C = lan(wir), lan(prom)
# połysk zależny od kąta źdźbeł do światła, przygładzony, żeby litery były równe
POL_B = .90 + .16 * np.abs(np.sin(wir - .7))
POL_C = .90 + .16 * np.abs(np.sin(prom - .7))
BIA, CZE = np.clip(M['BIA'], 0, 1), np.clip(M['CZE'], 0, 1)
KTO = np.clip(BIA + CZE, 0, 1)
ZDZ = np.float32([1.0, .80, .46])
STOI = POLE * 1.0
zi = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('float32'), (0, 0), .8)
STOI = STOI * np.clip(1 + zi[..., None] * .55, .3, 2)
POSZARP = szum(645, W, H, 26, 3) - .5

# ------------------------------------------------ lot spodka: zakosami przez znak
T0, T1, RS = .75, 3.95, 158


def lot(t):
    u = np.clip((t - T0) / (T1 - T0), 0, 1)
    X = 540 + 455 * np.cos(np.pi * 5 * u) * (1 - .10 * np.sin(u * np.pi))
    Y = 455 + 800 * u
    a = np.clip((T0 - t) / T0, 0, 1)
    X = X - 640 * a ** 1.6
    Y = Y - 330 * a ** 1.3
    b = np.clip((t - T1) / .9, 0, 1)
    X = X + 1500 * b ** 2.2 - 60 * b
    Y = Y - 1900 * b ** 2.0 + 60 * np.sin(b * np.pi)
    sk = 1 + .55 * a + 1.1 * b ** 1.6
    return X, Y, sk


tt = np.linspace(0, T1 + .1, 420)
TC = np.full((H // 4, W // 4), 99., 'float32')
for q in tt:
    X, Y, _ = lot(q)
    d = np.hypot(xx[::4, ::4] - X, yy[::4, ::4] - Y)
    TC = np.where((d < RS) & (TC > 90), q, TC)
TC = cv2.resize(cv2.GaussianBlur(np.where(TC > 90, T1 + .1, TC).astype('float32'), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC) + POSZARP * .16

# ------------------------------------------------ spodek z góry
RT = 150
_j, _i = np.mgrid[-RT - 12:RT + 12, -RT - 12:RT + 12].astype('float32') + .5
_r = np.hypot(_i, _j) / RT
_h = np.where(_r < .40, .55 + .30 * np.sqrt(np.clip(1 - (_r / .40) ** 2, 0, 1)), .55 * np.sqrt(np.clip(1 - _r ** 2.6, 0, 1))) * RT
_h = cv2.GaussianBlur(_h.astype('float32'), (0, 0), 1.4)
SN = np.dstack([-cv2.Sobel(_h, cv2.CV_32F, 1, 0) / 8, -cv2.Sobel(_h, cv2.CV_32F, 0, 1) / 8, np.full_like(_h, -1)])
ENVS = otoczenie(((.10, .14, .26), (.02, .025, .05)), [(.02, .42, .20, .10, (1.5, 1.7, 2.1)), (.30, .36, .06, .30, (.5, .8, 1.3)), (.80, .30, .10, .10, (1.4, .25, .2))], ostrosc=8)
SP = odbicia(SN, ENVS, 0.) * np.where(_r < .40, .9, 1.)[..., None] * np.float32([.8, .85, .9])
SP *= (1 - .45 * np.exp(-((_r - .41) / .018) ** 2) - .35 * np.exp(-((_r - .72) / .012) ** 2))[..., None]
SPK = prog(1.0, .975, _r)
KSZ = np.arctan2(_j, _i)


def spodek(t):
    a = SP.copy()
    for n in range(14):
        kt = n / 14 * 2 * np.pi + t * 1.1
        d = np.hypot(_i - np.cos(kt) * RT * .86, _j - np.sin(kt) * RT * .86)
        s = .25 + .75 * max(0, math.cos(n / 14 * 4 * math.pi - t * 7)) ** 2
        kol = np.float32([1.0, .16, .12]) if n % 2 else np.float32([.75, 1.0, .95])
        a += (np.exp(-(d / 5.5) ** 2) * 3.4 + np.exp(-(d / 15) ** 2) * .5)[..., None] * kol * s
    a += np.exp(-(_r / .30) ** 2)[..., None] * np.float32([.20, .50, .48])
    return a


FALA = szum(646, 1500, 2600, 520, 3)
DR = np.c_[r.uniform(T0, T1 + .2, 900), r.uniform(0, 2 * np.pi, 900), r.uniform(120, 520, 900), r.uniform(.5, 1.2, 900), r.uniform(.8, 2.0, 900)]


def polo_scena(t, lezy, dzien, poziom=1.):
    """Pole o zmroku. lezy: 0..1 stopień położenia łanów, dzien: jak mocno świeci znak."""
    f = plyn(FALA, 100 + t * 150, 60 + t * 60)
    wiatr = 1 + .42 * (f - .5) * 2
    noc = np.float32([.25, .36, .66]) * .80 * poziom
    stoi = STOI * wiatr[..., None] * noc
    # cień i ścianka na brzegu położonego pasa
    dziura = lezy * KTO
    ci = cv2.warpAffine(dziura, np.float32([[1, 0, 7], [0, 1, 9]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    cien = np.clip(dziura - ci, 0, 1)
    sw = cv2.warpAffine(dziura, np.float32([[1, 0, -5], [0, 1, -7]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    skraj = np.clip(sw - dziura, 0, 1) * (1 - KTO)
    swB = (LEZY_B * POL_B)[..., None] * ZDZ * (noc * 1.6 + np.float32([.92, .98, 1.12]) * dzien * .95)
    swC = (LEZY_C * POL_C)[..., None] * (ZDZ * noc * 1.15 * (1 - .93 * dzien / .8) + np.float32([.72, .020, .024]) * dzien * 1.2)
    q = dziura[..., None]
    lez = (swB * BIA[..., None] + swC * CZE[..., None]) / np.maximum(KTO, .001)[..., None]
    tar = 1 - .72 * M['CZA'][..., None] * float(dzien)
    return (stoi * tar * (1 + skraj[..., None] * .7)) * (1 - q) + lez * q * (1 - .55 * cien)[..., None]


def naloz(a, t, X, Y, s):
    S, z = spodek(t), RT + 12
    Mx = np.float32([[s, 0, X - z * s], [0, s, Y - z * s]])
    kr = cv2.warpAffine(SPK, Mx, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    return a * (1 - kr) + cv2.warpAffine(S * SPK[..., None], Mx, (W, H), flags=cv2.INTER_LINEAR)


def klatka(t, i):
    lezy = prog(0, .32, t - TC)
    pada = np.exp(-((t - TC - .13) / .11) ** 2) * KTO
    dz = float(prog(4.35, 5.5, t))
    a = polo_scena(t, lezy, dz * .80)
    a += pada[..., None] * np.float32([.30, .52, .46]) * .8
    X, Y, sk = (float(v) for v in lot(t))
    X += 5 * math.sin(t * 9)
    d = np.hypot(xx - X, yy - Y)
    moc = float(prog(0, .3, t) * (1 - prog(T1 + .05, T1 + .7, t)))
    a *= 1 + (np.exp(-(d / 330 / sk) ** 2) * 5.2 * moc)[..., None] * np.float32([.70, 1.1, 1.0])
    a += (np.exp(-(d / 235 / sk) ** 4) * .075 * moc)[..., None] * np.float32([.5, 1.1, 1.0])
    # plewy wyrzucane spod spodka
    w = t - DR[:, 0]
    m = (w > 0) & (w < DR[:, 3])
    if m.any():
        Q = DR[m]
        px, py, _ = lot(Q[:, 0])
        ruch = Q[:, 2] * (1 - np.exp(-2.4 * w[m])) / 1.2
        c = ((1 - w[m] / Q[:, 3]) ** 1.3 * .55)[:, None] * np.float32([1.0, .82, .48])
        punkty(a, px + np.cos(Q[:, 1]) * (90 + ruch), py + np.sin(Q[:, 1]) * (90 + ruch), c.astype('float32'), Q[:, 4])
    if t < T1 + .95:
        a = naloz(a, t, X, Y, sk)
    a += rozmyj(np.maximum(a - .85, 0), 20) * .8
    zo = 1.55 - .55 * float(prog(.3, 4.3, t))
    lx, ly = (X - W / 2) * .55, (Y - 850) * .55
    q = 1 - float(prog(2.2, 4.3, t))
    lim = (zo - 1) * W / 2
    a = kamera(a, zo, float(np.clip(-lx * q, -lim, lim)), float(np.clip(-ly * q, -lim * 1.2, lim * 1.2)), 5 * (1 - float(prog(.3, 4.6, t))))
    return ton(a * winieta(.45), 1.35, i, .8)


def samo(t, i):
    a = polo_scena(t, np.zeros((H, W), 'float32'), 0., 1.1)
    X, Y = 540 + 300 * math.sin(t * math.pi / 3), 520 + 190 * math.sin(t * 2 * math.pi / 3)
    d = np.hypot(xx - X, yy - Y)
    a *= 1 + (np.exp(-(d / 420) ** 2) * 4.6)[..., None] * np.float32([.70, 1.1, 1.0])
    a = naloz(a, t, X, Y, .9)
    a += rozmyj(np.maximum(a - .85, 0), 20) * .8
    return ton(a * winieta(.45), 1.35, i, .8)


start('64-zboze', klatka, SEK, 7.2, samo, 'pole-zboza')
