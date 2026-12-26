"""121 Gwiazdy: nocny plac, gwiazdy kreślą łuki wokół bieguna, potem zwijają się w zębatkę,
a od dołu wchodzi pierwsze światło dnia.
Zdjęcie: ../zdjecia/plac.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 15.0
T0 = 12.6
P = plakat('plac')
P = np.clip(P, 0, 1) ** 1.44 * np.array([.70, .82, 1.06], 'float32') + np.array([.004, .006, .010], 'float32')
P = P + cv2.GaussianBlur(P, (0, 0), 50) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .55, 80)
WIN = winietaf(.55)
POLE = (352., 520.)
r = np.random.default_rng(121)
N = 150
RA = r.uniform(150, 940, N)
A0 = r.uniform(0, math.tau, N)
JAS = r.uniform(.10, .30, N)
YY, XX = np.mgrid[0:H, 0:W].astype('float32')


def gwiazdy(ob, t):
    p = plynnie(t, .5, 7.8)
    if p <= .002:
        return ob
    zwij = plynnie(t, 8.6, 11.8)
    buf = np.zeros((H, W), 'float32')
    span = .85 * p + .12 * math.sin(t * .5)
    for i in range(N):
        rr = RA[i] * (1 - .62 * zwij)
        a = A0[i] + span * (1 + .18 * zwij)
        # łuk: krótkie odcinki, żeby łuk zwijał się razem z promieniem
        n = 10
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            r0 = rr * (1 - .12 * zwij * u0)
            r1 = rr * (1 - .12 * zwij * u1)
            b0 = a0 = -span + (2 * span) * u0
            b1 = -span + (2 * span) * u1
            x0, y0 = POLE[0] + r0 * math.cos(a0 + A0[i]), POLE[1] + r0 * math.sin(a0 + A0[i])
            x1, y1 = POLE[0] + r1 * math.cos(a0 + A0[i] + b1 * .5), POLE[1] + r1 * math.sin(a0 + A0[i] + b1 * .5)
            cv2.line(buf, (int(x0), int(y0)), (int(x1), int(y1)), JAS[i] * (1 - .5 * zwij), 2, cv2.LINE_AA)
    buf = cv2.GaussianBlur(buf, (0, 0), 1.4) * np.clip((1200 - YY) / 170., 0, 1)
    ob = ob + buf[..., None] * np.array([.86, .92, 1., ], 'float32')
    # świt wchodzi od dołu
    sw = plynnie(t, 10.6, 14.2)
    if sw > .002:
        gr = np.clip((YY - 900) / 900., 0, 1)[..., None] ** 1.5
        ob = ob + gr * sw * .055 * np.array([1., .66, .34], 'float32')
        ob = ob + (np.exp(-(((XX - 380) ** 2) / (2 * 620 ** 2) + ((YY - 1980) ** 2) / (2 * 260 ** 2))) * .16 * sw)[..., None] * np.array([1., .74, .44], 'float32')
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.02 + .05 * u, -8 + 16 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 1020).astype('float32')
    if znak:
        ob = gwiazdy(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('121-gwiazdy', klatka, SEK, SEK - .5, tlo_, 'plac-gwiazdy')
