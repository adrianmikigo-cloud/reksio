"""105 Malowanie światłem: po zmierzchu lampka kreśli w powietrzu spiralę wokół maszyny,
ślad zostaje w kadrze jak przy długim czasie naświetlania, a na końcu światło układa logo.
Zdjęcie: ../zdjecia/tory.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.5
P = plakat('tory')
P = np.clip(P, 0, 1) ** 1.55 * np.array([.34, .40, .58], 'float32') * .72 + np.array([.003, .005, .009], 'float32')
P = P + cv2.GaussianBlur(P, (0, 0), 50) * .12

L = Logo(760, 540, 900)
CIEN = podklad(L, .44, 76)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.58)
PY = Pyl(80, 105, (1., .93, .78), .06, 10, -5)

# ścieżka światła: okrąg wokół maszyny, potem spirala do środka logo
NC = 1500
s = np.linspace(0, 1, NC)
kat = s * math.tau * 2.15 - 0.6
prom = 430 - 330 * np.clip((s - .55) / .45, 0, 1) ** 1.6
SX = 540 + prom * np.cos(kat)
SY = 880 + prom * .62 * np.sin(kat) - 90 * s
KOL = np.where((s * 7 % 1) < .32, 1, 0)[:, None] * np.array([.30, .90, .12], 'float32') \
    + np.where((s * 7 % 1) < .32, 0, 1)[:, None] * np.array([1., .88, .62], 'float32')


def slad(ob, p, moc=1.):
    """Rysuje część ścieżki do postępu p; starsze odcinki blakną, głowa świeci najmocniej."""
    i1 = int(p * (NC - 1))
    if i1 < 2:
        return ob
    for i in range(1, i1 + 1):
        a = max(.55, 1 - (p - i / NC) * .9) * moc
        kol = KOL[i] * min(a, 1.) * .95
        cv2.line(ob, (int(SX[i - 1]), int(SY[i - 1])), (int(SX[i]), int(SY[i])), tuple(float(k) for k in kol), 3, cv2.LINE_AA)
    return ob


def glow_head(ob, p, moc=1.):
    i = int(p * (NC - 1))
    if i < 1 or i >= NC:
        return ob
    x, y = SX[i], SY[i]
    r = 26.
    x0, x1 = max(0, int(x - r * 3)), min(W, int(x + r * 3))
    y0, y1 = max(0, int(y - r * 3)), min(H, int(y + r * 3))
    if x1 <= x0 or y1 <= y0:
        return ob
    yy, xx = np.mgrid[y0:y1, x0:x1].astype('float32')
    d2 = (xx - x) ** 2 + (yy - y) ** 2
    jadro = np.exp(-d2 / (2 * 6.5 ** 2)) * 2.2
    pos = np.exp(-d2 / (2 * 34 ** 2)) * .55
    ob[y0:y1, x0:x1] += ((jadro + pos) * moc)[..., None] * KOL[i] * 1.1
    return ob


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .05 * u, -14 + 28 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960).astype('float32')
    p = plynnie(t, .8, 6.4)
    sp = np.zeros_like(ob)
    sp = slad(sp, p, .95)
    ob = ob + sp + cv2.GaussianBlur(sp, (0, 0), 7) * .85
    ob = glow_head(ob, p, 1.0 if t < 6.6 else max(0., 1 - (t - 6.6) * 1.6))
    if znak:
        q = wych(t, 6.2, 7.4)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.22 * min(q, 1)) * np.array([.94, 1., .76], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(PY.rys(widok(t, i), t, .7), i)


def tlo_(t, i):
    return wyj(PY.rys(widok(t, i, False, 12 * math.sin(t * .45)), t, .6), i)


start('105-malowanie-swiatlem', klatka, SEK, 5.6, tlo_, 'klody-malowanie')
