"""104 Ostrość: gałęzie na pierwszym planie są rozmyte, ostrość przeskakuje na maszynę.
Po chwili ostry zostaje cały kadr, a w środku staje logo.
Zdjęcie: ../zdjecia/galezie.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('galezie')
P = np.clip(P, 0, 1) ** 1.02 * np.array([1.02, 1.00, .97], 'float32')
P = P + cv2.GaussianBlur(P, (0, 0), 40) * .10

L = Logo(780, 540, 1010)
CIEN = podklad(L, .52, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.50)
PY = Pyl(90, 104, (1., .92, .74), .09, 12, -6)

# rozmycia przygotowane raz: trzy poziomy, mieszane w czasie
BL = [cv2.GaussianBlur(P, (0, 0), s) for s in (14., 7., 2.6)]
YY, XX = np.mgrid[0:H, 0:W]
# bokeh w tle: jasne krążki, widoczne tylko przy dużym rozmyciu
r = np.random.default_rng(104)
n = 26
BK = np.c_[r.uniform(0, W, n), r.uniform(0, H * .75, n), r.uniform(14, 46, n), r.uniform(.05, .16, n)]


def bokeh(ob, t, moc):
    if moc <= .02:
        return ob
    m = np.zeros((H, W), 'float32')
    for x, y, rad, a in BK:
        cy = (y + 6 * t) % (H * .9)
        cv2.circle(m, (int(x), int(cy)), int(rad), a, -1)
    m = cv2.GaussianBlur(m, (0, 0), 6)
    return ob + (m * moc)[..., None] * np.array([1., .96, .84], 'float32')


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.01 + .06 * u, 20 - 44 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    # ostrość: 0 = bardzo rozmyte, 1 = ostre; przeskok w 2,2–4,2 s
    o = plynnie(t, 2.2, 4.3)
    if o < .5:
        q = o / .5
        ob = ruch(BL[0], z, dx + przes, dy, 540, 960) * (1 - q) + ruch(BL[1], z, dx + przes, dy, 540, 960) * q
    else:
        q = (o - .5) / .5
        ob = ruch(BL[1], z, dx + przes, dy, 540, 960) * (1 - q) + ruch(BL[2], z, dx + przes, dy, 540, 960) * q
    ob = bokeh(ob, t, (1 - o) * 1.1)
    ob = ob.astype('float32')
    if znak:
        w = wych(t, 4.6, 5.9)
        if w > .002:
            ob = ob * (1 - CIEN * min(w, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(w, 1)) * np.array([1., .94, .74], 'float32')
            ob = naloz(ob, C, min(w, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(PY.rys(widok(t, i), t, .8), i)


def tlo_(t, i):
    return wyj(PY.rys(widok(t, i, False, 14 * math.sin(t * .45)), t, .6), i)


start('104-ostrosc', klatka, SEK, 6.2, tlo_, 'galezie-ostrosc')
