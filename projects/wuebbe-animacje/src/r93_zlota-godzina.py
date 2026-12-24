"""93 Złota godzina: leśna droga w niskim słońcu. Ciepłe światło przechodzi przez kadr,
w powietrzu pył i pyłki, na końcu z blasku wyłania się logo firmy.
Zdjęcie: ../zdjecia/droga.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
NAZ = 'droga'
P = plakat(NAZ)
HH, WW = P.shape[:2]
ZAP_ = ZAP
SX, SY = 300., 640.                                # słońce w układzie plakatu

# ciepły ton zdjęcia: złota godzina
P = np.clip(P, 0, 1) ** 1.10 * np.array([1.24, 1.00, .70], 'float32') + np.array([.020, .009, .002], 'float32')
# rozbłysk wokół jasnych miejsc (halacja)
jas = np.clip((P.max(2) - .68) / .30, 0, 1)[..., None]
BLOOM = cv2.GaussianBlur((P * jas).astype('float32'), (0, 0), 34)
BLOOM2 = cv2.GaussianBlur((P * jas).astype('float32'), (0, 0), 120) * 1.6
P = P + .5 * BLOOM + .35 * BLOOM2
P = np.clip(P, 0, 3)

L = Logo(830, 540, 880)
CIEN = podklad(L, .46, 74)
C = L.cz('wszystko')
C = np.dstack([C[..., :3] * np.array([1.06, 1.00, .90], 'float32'), C[..., 3]])
AL = C[..., 3]
GLOW = cv2.GaussianBlur(AL, (0, 0), 46)
CAST = np.zeros((H, W), 'float32')                 # cienka smuga światła przez logo
for k, moc in ((7, .10), (19, .16), (52, .26)):
    CAST += moc * cv2.GaussianBlur(np.roll(AL, 40, 1), (0, 0), k)
CAST /= CAST.max() + 1e-6

PY = Pyl(150, 30, (1., .86, .60), .16, 20, -9)
WIN = winietaf(.46)
XX = np.mgrid[0:H, 0:W][1].astype('float32')
YY = np.mgrid[0:H, 0:W][0].astype('float32')
R_ = np.hypot(XX - 540, YY - 960)


def kam(t):
    """Powolny najazd i przesunięcie w prawo, do końca obraz spokojny."""
    u = plynnie(t, 0., SEK)
    return 1.055 + .030 * u, -22 + 46 * u, 8 - 16 * u


def promienie(ob, t, cx, cy, moc):
    """Miękkie smugi światła od słońca w kierunku środka kadr."""
    if moc <= .001:
        return ob
    r = np.random.default_rng(93)
    k = 9
    a = r.uniform(0, math.tau, k)
    dl = r.uniform(.55, 1.55, k)
    sz = r.uniform(.03, .12, k)
    g = np.zeros((H, W), 'float32')
    dx, dy = XX - cx, YY - cy
    d = np.hypot(dx, dy) + 1e-3
    ang = np.arctan2(dy, dx)
    dal = np.abs(np.angle(np.exp(1j * (ang[None] - a[:, None, None]))))
    wig = .5 + .5 * np.sin(d[None] * .012 + t * 1.4 + a[:, None, None] * 3)
    sm = np.exp(-(dal / sz[:, None, None]) ** 2) * np.exp(-d[None] / (420 * dl[:, None, None])) * wig
    g = sm.sum(0)
    g = np.clip(g, 0, 2.2)
    col = np.array([1.0, .80, .48], 'float32')
    return ob + moc * g[..., None] * col * .55


def flara(ob, cx, cy, moc):
    """Kulista flara i jej odbicia na osi przez środek kadru."""
    if moc <= .001:
        return ob
    q = np.zeros((H, W, 3), 'float32')
    q += (np.exp(-((XX - cx) ** 2 + (YY - cy) ** 2) / (2 * 46 ** 2)) * 1.9)[..., None] * np.array([1., .86, .62], 'float32')
    q += (np.exp(-((XX - cx) ** 2 + (YY - cy) ** 2) / (2 * 170 ** 2)) * .30)[..., None] * np.array([1., .74, .42], 'float32')
    for u, r, kol in ((-.32, 34, (.55, .90, .80)), (.22, 22, (.90, .70, 1.0)), (-.62, 52, (.85, .95, .55)), (.55, 16, (.95, .60, .45))):
        x, y = cx + (540 - cx) * (1 + u) * 1.0, cy + (960 - cy) * (1 + u)
        q += (np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (2 * r ** 2)) * .30)[..., None] * np.asarray(kol, 'float32')
    return ob + moc * q


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    dx += przes
    ob = ruch(P, z, dx, dy, 540, 960)
    cx, cy = 540 + (SX - 540) * z + dx, 960 + (SY - 960) * z + dy
    ob = promienie(ob, t, cx, cy, .30 + .10 * math.sin(t * .5))
    ob = flara(ob, cx, cy, .42 + .16 * plynnie(t, 2., 6.5))
    # smuga ciepłego światła przechodząca przez kadr
    poz = 260 + 380 * plynnie(t, .2, 6.4)
    band = np.exp(-((XX - poz - (YY - 900) * .32) / 125) ** 2)
    ob = ob + (.13 + .05 * math.sin(t * .8)) * band[..., None] * np.array([1., .84, .56], 'float32')
    ob = ob * (1 - .34 * (1 - np.exp(-((YY - 1900) / 620) ** 2))[..., None])   # dół ciemniejszy pod logo
    if znak:
        r_ = wych(t, 3.5, 5.4)
        if r_ > .002:
            ob = ob * (1 - CIEN * min(r_, 1) * 1.0)
            ob = ob + GLOW[..., None] * (.34 * min(r_, 1)) * np.array([1., .86, .55], 'float32')
            ob = ob + CAST[..., None] * (.16 * min(r_, 1)) * np.array([1., .90, .68], 'float32')
            q = C
            if abs(z - 1) > 1e-4:
                M = cv2.getRotationMatrix2D((540, 880), 0, 1 + (z - 1) * .9)
                M[:, 2] += (dx * .7, dy * .7)
                q = cv2.warpAffine(C, M, (W, H), flags=cv2.INTER_LINEAR)
            ob = naloz(ob, q, min(r_, 1.06))
    # winiety i lekkie rozjaśnienie dołu (kurz w świetle)
    return ob * WIN


def klatka(t, i):
    ob = widok(t, i)
    ob = PY.rys(ob.astype('float32').copy(), t, 1.0)
    return wyj(ob, i)


def tlo_(t, i):
    ob = widok(t, i, False, 16 * math.sin(t * .42))
    return wyj(PY.rys(ob.astype('float32').copy(), t, .8), i)


start('93-zlota-godzina', klatka, SEK, 6.4, tlo_, 'droga-zlote-swiatlo')
