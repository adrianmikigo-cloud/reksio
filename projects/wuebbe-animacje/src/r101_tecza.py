"""101 Tęcza: pole po deszczu, niskie słońce. W mokrym powietrzu rozjaśnia się tęcza,
krople na obiektywie parują, a na końcu w kadrze staje logo firmy.
Zdjęcie: ../zdjecia/pole.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('pole')
P = np.clip(P, 0, 1) ** .98 * np.array([1.02, 1.00, .99], 'float32') + .010
P = P + cv2.GaussianBlur(P, (0, 0), 50) * .10
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')

# tęcza: łuk o środku pod kadrem, kolory po promieniu
RCX, RCY, RR, SZ = 470., 2180., 1330., 78.
D = np.hypot(XX - RCX, YY - RCY)
U = (D - RR) / SZ
K = np.clip((U + 1) / 2, 0, 1)
STOPS = np.array([[1., .28, .34], [1., .64, .24], [1., .93, .40], [.40, .92, .38],
                  [.30, .70, 1.00], [.40, .40, .96], [.74, .40, .92]], 'float32')
SPEK = np.stack([np.interp(K, np.linspace(0, 1, 7), STOPS[:, c]) for c in range(3)], -1).astype('float32')
LB = np.exp(-((U / .58) ** 8)) * np.clip(1 - np.abs(U) * 1.05, 0, 1)
LB = (LB * (.55 + .45 * np.clip((YY - 200) / 900, 0, 1))).astype('float32')
# mokre powietrze: mgła i drobne ziarno
MIG = cv2.GaussianBlur(np.random.default_rng(101).normal(0, 1, (H // 6, W // 6)).astype('float32'), (0, 0), 6)
MIG = cv2.resize(MIG, (W, H)) * .5 + .72
r = np.random.default_rng(1011)
n = 34
KD = np.c_[r.uniform(0, W, n), r.uniform(0, H, n), r.uniform(5, 15, n), r.uniform(.35, .9, n)]

L = Logo(790, 540, 900)
CIEN = podklad(L, .44, 76)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 40)
WIN = winietaf(.46)


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .05 * u, -16 + 32 * u, 8 - 18 * u


def krople(ob, t):
    """Krople na obiektywie: na początku wyraźne, z czasem parują."""
    ile = 1 - plynnie(t, 1.0, 6.0)
    if ile <= .01:
        return ob
    m = np.zeros((H, W), 'float32')
    sr = np.zeros((H, W), 'float32')
    for x, y, rad, a in KD:
        cv2.circle(m, (int(x), int(y)), int(rad), a, 2)
        cv2.circle(sr, (int(x), int(y - rad * .25)), int(rad * .55), a * .7, -1)
    m = cv2.GaussianBlur(m, (0, 0), 1.6) * ile
    sr = cv2.GaussianBlur(sr, (0, 0), 3.0) * ile
    ob = ob + m[..., None] * np.array([.85, .90, 1., ], 'float32') * .30
    ob = ob * (1 - sr[..., None] * .12)
    return ob


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960)
    # mokre powietrze: mgła znika, tęcza wchodzi od 1,4 s
    mg = (1 - plynnie(t, 1.2, 5.0)) * np.exp(-((YY - 1250) / 820) ** 2)
    ob = ob * (1 - .20 * mg[..., None]) + (mg * .16)[..., None] * np.array([.80, .86, .96], 'float32')
    q = plynnie(t, 1.4, 4.6) * (.86 + .14 * np.sin(t * .9))
    if q > .002:
        ob = ob + (LB * q * MIG)[..., None] * SPEK * 1.15
        ob = ob + (np.exp(-((U / .30) ** 2)) * q * LB)[..., None] * .18 * np.array([.92, .96, 1., ], 'float32')
    ob = krople(ob.astype('float32'), t)
    if znak:
        w = wych(t, 4.6, 5.9)
        if w > .002:
            ob = ob * (1 - CIEN * min(w, 1) * .9)
            ob = ob + GLOW[..., None] * (.26 * min(w, 1)) * np.array([.90, .96, 1., ], 'float32')
            ob = naloz(ob, C, min(w, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i).astype('float32'), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 14 * math.sin(t * .45)).astype('float32'), i)


start('101-tecza', klatka, SEK, 6.0, tlo_, 'pole-tecza')
