"""95 Reflektor nocny: harwester Volvo w lesie po zmroku. Włącza się światło robocze,
snop oświetla maszynę, w pyle i mgle; światło przechodzi po logo i zostawia je zapalone.
Zdjęcie: ../zdjecia/volvo.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('volvo')
# noc: mocne przyciemnienie i zimny odcień, światło robocze doda ciepła
NOC = np.clip(P, 0, 1) ** 1.75 * np.array([.085, .115, .225], 'float32') + np.array([.004, .006, .013], 'float32')
LIT = np.clip(P, 0, 1) ** 1.12 * np.array([1.14, 1.00, .80], 'float32')

YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')
LX, LY = 470., 690.                                   # lampa na maszynie
A0 = math.radians(58)


def lampa(t, moc=1.):
    """Snop światła z lampy: stożek w prawo i w dół, z rozproszeniem i spadkiem z odległością."""
    dx, dy = XX - LX, YY - LY
    d = np.hypot(dx, dy) + 1.
    ang = np.arctan2(dy, dx)
    szer = .16 + .52 * np.clip(d / 1500, 0, 1)
    stożek = np.exp(-((ang - A0) / szer) ** 2)
    spad = 1. / (1. + d / 700.)
    return moc * stożek * spad


SM = cv2.GaussianBlur(np.random.default_rng(95).normal(0, 1, (H // 4, W // 4)).astype('float32'), (0, 0), 3)
SM = cv2.resize(SM, (W, H)) * 1.2 + 1.
PY = Pyl(90, 96, (1., .90, .66), .10, 12, -6)

L = Logo(800, 540, 900)
CIEN = podklad(L, .40, 78)
C = L.cz('wszystko')
AL = C[..., 3]
GLOW = cv2.GaussianBlur(AL, (0, 0), 44)
WIN = winietaf(.66)


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.12 + .05 * u, 16 - 34 * u, -46 - 12 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(LIT, z, dx + przes, dy, 540, 960)
    obn = ruch(NOC, z, dx + przes, dy, 540, 960)
    # włączenie światła 1,55 s: jedno miękkie wejście, bez migania
    sw = plynnie(t, .85, 1.28)
    drg = .93 + .07 * math.sin(t * 21.) * math.sin(t * 7.3)          # lekkie drżenie lampy
    m = lampa(t, sw * drg)
    m = m * SM
    m = np.clip(m * 2.6, 0, 1)
    ob = obn * (1 - m[..., None]) + ob * m[..., None]
    ob = ob + (m ** 2)[..., None] * np.array([.24, .19, .10], 'float32')      # mgiełka w snopie
    # plama światła na ziemi pod maszyną
    pl = np.exp(-(((XX - 640) / 300) ** 2 + ((YY - 1560) / 120) ** 2)) * sw
    ob = ob + pl[..., None] * .16 * np.array([.85, .78, .58], 'float32')
    if znak:
        q = wych(t, 2.9, 3.8)
        if q > .002:
            sweep = 120 + 1400 * plynnie(t, 3.5, 4.7)                    # światło przechodzi po logo
            k = np.clip((sweep - XX) / 130, 0, 1)
            k = k * k * (3 - 2 * k)
            ost = np.exp(-((XX - sweep) / 90) ** 2)
            ob = ob * (1 - CIEN * min(q, 1))
            ob = ob + GLOW[..., None] * (.14 * min(q, 1) * k[..., None]) * np.array([1., .92, .72], 'float32')
            ob = ob + (k * np.exp(-((XX - sweep) / 34) ** 2) * cv2.dilate(AL, np.ones((31, 31))))[..., None] * .16 * np.array([1., .95, .82], 'float32')
            q4 = C * np.array([1., .98, .92, 1.], 'float32') * k[..., None]
            ob = naloz(ob, q4, min(q, 1.03))
    return ob * WIN


def klatka(t, i):
    ob = widok(t, i).astype('float32')
    ob = PY.rys(ob, t, .9)
    return wyj(ob, i)


def tlo_(t, i):
    ob = widok(t, i, False, 12 * math.sin(t * .45)).astype('float32')
    return wyj(PY.rys(ob, t, .7), i)


start('95-reflektor-nocny', klatka, SEK, 6.0, tlo_, 'las-nocne-swiatlo')
