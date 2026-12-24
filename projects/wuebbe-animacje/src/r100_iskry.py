"""100 Iskry: naczepa z żurawiem po zmroku. Spod haka lecą iskry, oświetlają plandekę
i asfalt, a w tym świetle staje logo firmy.
Zdjęcie: ../zdjecia/truk.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('plac')
P = np.clip(P, 0, 1) ** 1.10 * np.array([1.04, .98, .92], 'float32') * .74 + .004
WIN = winietaf(.60)
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')
ZZ = np.exp(-(((XX - 560) ** 2 + (YY - 1340) ** 2) / (2 * 170 ** 2)))          # łuna od pracy

L = Logo(790, 540, 790)
CIEN = podklad(L, .42, 76)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)

r = np.random.default_rng(100)
n = 760
t0 = np.sort(r.uniform(.2, 8.4, n))
PARR = np.c_[560 + r.normal(0, 20, n), 1340 + r.normal(0, 12, n),
             r.normal(0, 420, n), -r.uniform(140, 720, n),
             t0, r.uniform(.65, 1.35, n), r.uniform(1.5, 3.4, n)]
PY = Pyl(60, 100, (1., .9, .72), .05, 8, -4)


def iskry_l(buf, t, moc=1.):
    """Iskry jako ciągłe smugi: pozycja z oporem i grawitacją, odcinek od poprzedniej klatki."""
    for x0, y0, vx, vy, t0, zyc, roz in PARR:
        a = t - t0
        if a <= .02 or a >= zyc:
            continue

        def poz(age):
            q = (1 - math.exp(-2.6 * age)) / 2.6
            return x0 + vx * q, y0 + vy * q + .5 * 2100. * age * age
        xa, ya = poz(a)
        xb, yb = poz(max(a - .045, 0))
        u = (1 - a / zyc) ** 1.1 * moc
        kol = (1.0 * u, .52 * u, .13 * u)
        if -40 < xa < W + 40 and -40 < ya < H + 40:
            p1 = (int(round(xb)), int(round(yb)))
            p2 = (int(round(xa)), int(round(ya)))
            cv2.line(buf, p1, p2, (kol[0] * .34, kol[1] * .30, kol[2] * .26), int(roz) + 1, cv2.LINE_AA)
            cv2.line(buf, p1, p2, kol, max(1, int(roz * .55)), cv2.LINE_AA)


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .06 * u, -20 + 40 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960)
    isk = .55 + .25 * math.sin(t * 13.1) + .20 * math.sin(t * 7.7 + 1.3)
    ob = ob + (ZZ * isk)[..., None] * .30 * np.array([1., .70, .34], 'float32')
    if znak:
        q = wych(t, 4.3, 5.7)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.30 * min(q, 1)) * np.array([1., .86, .56], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    ob = widok(t, i).astype('float32').copy()
    sp = np.zeros_like(ob)
    iskry_l(sp, t, 1.15)
    ob = ob + sp + cv2.GaussianBlur(sp, (0, 0), 9) * 1.5
    ob = PY.rys(ob, t, .8)
    return wyj(np.clip(ob, 0, 6), i)


def tlo_(t, i):
    ob = widok(t, i, False, 14 * math.sin(t * .5)).astype('float32').copy()
    sp = np.zeros_like(ob)
    iskry_l(sp, t, .95)
    ob = ob + sp + cv2.GaussianBlur(sp, (0, 0), 9) * 1.5
    return wyj(np.clip(ob, 0, 6), i)


start('100-iskry', klatka, SEK, 6.2, tlo_, 'plac-iskry')
