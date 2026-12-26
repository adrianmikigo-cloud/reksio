"""122 Sito: zrębki z rębaka lecą na sito, przelatują przez nie i układają się w logo.
Zdjęcie: ../zdjecia/crambo.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 14.0
T0 = 11.4
P = plakat('crambo')
P = np.clip(P, 0, 1) ** 1.06 * np.array([1.02, 1.00, .97], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(820, 540, 500)
Z = Znak(L, .52, 78)
WIN = winietaf(.50)
C = L.cz('wszystko')

r = np.random.default_rng(122)
ys, xs = np.nonzero(C[..., 3] > .5)
# środek logo (tarcza z drzewem) zostaje czysty — zrębki tworzą zębatkę i napisy
ok = np.hypot(xs - 540., ys - 500.) > 152.
ys, xs = ys[ok], xs[ok]
N = 5200
w = r.choice(len(ys), N, replace=False)
TX = xs[w].astype('float64') + r.uniform(-.5, .5, N)
TY = ys[w].astype('float64') + r.uniform(-.5, .5, N)
ZIEL = C[ys[w], xs[w], 1] / np.maximum(C[ys[w], xs[w], 3], .1)
KOL = np.where((ZIEL > .5)[:, None], np.array([[.22, .50, .07]], 'float64'), np.array([[.42, .28, .13]], 'float64'))
SX0 = r.uniform(180, 760, N)
SY0 = r.uniform(760, 1080, N)
T0S = r.uniform(1.2, 5.4, N)
DL = r.uniform(1.4, 2.6, N)
RAD = r.uniform(3.0, 6.4, N)


def sito(ob, t):
    """Sito w pierwszym planie: perspektywiczna kratka, drga w rytm maszyny."""
    p = plynnie(t, .6, 2.6) * (1 - .55 * plynnie(t, 9.6, 11.4))
    if p <= .002:
        return ob
    drg = 3.0 * math.sin(t * 26.) * (1 - plynnie(t, 9.0, 10.6))
    kol = (0.16, 0.10, 0.05)
    y0, y1 = 1120., 1900.
    W0, W1 = 780., 1300.
    for k in range(9):
        u = k / 8.
        y = y0 + (y1 - y0) * u
        w = W0 + (W1 - W0) * u
        cv2.line(ob, (int(540 - w / 2 + drg * u), int(y)), (int(540 + w / 2 + drg * u), int(y)), kol, 5, cv2.LINE_AA)
    for k in range(-5, 6):
        u = k / 5.
        cv2.line(ob, (int(540 + u * W0 / 2), int(y0)), (int(540 + u * W1 / 2 + drg), int(y1)), kol, 4, cv2.LINE_AA)
    return ob


def zrebki(ob, t):
    """Zrębki: lecą z rębaka, potem zlatują się w punkty logo."""
    lec = np.clip((t - T0S) / DL, 0, 1)
    if t < T0S.min():
        return ob
    e = lec ** 1.5
    x = SX0 * (1 - e) + TX * e + 26 * np.sin(t * 3 + SX0) * (1 - e)
    y = SY0 * (1 - e) + TY * e + 40 * np.sin(t * 2.2 + SY0 * .01) * (1 - e)
    a = np.clip(lec * 3, 0, 1) * (.35 + .65 * lec)
    # zrębki jako ciemne sylwetki na jasnym niebie (backlight)
    m = np.zeros((H, W, 3), 'float32')
    punkty(m, x, y, (a[:, None] * KOL * 2.6).astype('float64'), RAD)
    mm = np.clip(m.max(2), 0, 1)
    ob = ob * (1 - mm[..., None] * .78)
    # refleks na krawędzi wióra
    m2 = np.zeros((H, W, 3), 'float32')
    punkty(m2, x - RAD * .55, y - RAD * .55, (a[:, None] * np.array([[.9, .8, .6]], 'float64')).astype('float64'), RAD * .30)
    ob = ob + np.clip(m2, 0, 1) * .35
    # pył nad sitem
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.03 + .06 * u, -14 + 28 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 980).astype('float32')
    if znak:
        ob = zrebki(ob, t)
        ob = sito(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('122-sito', klatka, SEK, SEK - .5, tlo_, 'crambo-sito')
