"""103 Świt: nocny plac maszynowy rozjaśnia się do dnia. Niebo blednie od dołu,
mgła schodzi z pola, maszyny wychodzą z cienia, a na końcu w kadrze staje logo.
Zdjęcie: ../zdjecia/plac.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.5
P = plakat('plac')
NOC = np.clip(P, 0, 1) ** 1.30 * np.array([1.06, .96, .84], 'float32') + .006
DZIEN = (np.clip(P, 0, 1) ** .94 * np.array([1.16, 1.03, .86], 'float32') + .014)
DZIEN = DZIEN + cv2.GaussianBlur(DZIEN, (0, 0), 40) * .09
DZIEN = np.clip(DZIEN, 0, 1) ** 1.05            # rozproszone światło dnia
HH, WW = P.shape[:2]
gp = np.linspace(0, 1, H, dtype='float32')[:, None]                 # 0 góra, 1 dół kadru

YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')

L = Logo(790, 540, 900)
CIEN = podklad(L, .46, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 44)
WIN = winietaf(.44)
PY = Pyl(110, 103, (1., .94, .78), .10, 14, -7)
r = np.random.default_rng(103)
MG = cv2.GaussianBlur(r.normal(0, 1, (H // 8, W // 8)).astype('float32'), (0, 0), 5)
MG = cv2.resize(MG, (W, H)) * .5 + .75


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .07 * u, -18 + 36 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    # świt: góra kadru rozjaśnia się pierwsza, dół dochodzi później
    u = plynnie(t, .6, 6.6)
    swiatlo = np.clip((u * 1.30 - gp * .42), 0, 1)[..., None]         # niebo jaśnieje pierwsze
    swiatlo = swiatlo * swiatlo * (3 - 2 * swiatlo)
    noc = ruch(NOC, z, dx + przes, dy, 540, 960)
    dz = ruch(DZIEN, z, dx + przes, dy, 540, 960)
    ob = noc * (1 - swiatlo) + dz * swiatlo
    # słońce wschodzi nad horyzontem i daje ciepłą łunę
    wys = 1180 - 300 * plynnie(t, 1.0, 7.0)
    sl = np.exp(-(((XX - 120) ** 2) / (2 * 380 ** 2) + ((YY - wys) ** 2) / (2 * 300 ** 2)))
    ob = ob + (sl * .38 * plynnie(t, 1.2, 7.2))[..., None] * np.array([1., .82, .54], 'float32')
    # mgła nad placem schodzi w dół i rzednie
    mg = (1 - plynnie(t, 1.4, 7.4)) * np.exp(-((YY - 1250 - 120 * math.sin(t * .4)) / 420) ** 2)
    ob = ob + (mg * MG * .20)[..., None] * np.array([.86, .90, .96], 'float32')
    if znak:
        q = wych(t, 5.2, 6.5)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.26 * min(q, 1)) * np.array([1., .92, .72], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    ob = widok(t, i).astype('float32')
    ob = PY.rys(ob, t, .8)
    return wyj(ob, i)


def tlo_(t, i):
    ob = widok(t, i, False, 14 * math.sin(t * .45)).astype('float32')
    return wyj(PY.rys(ob, t, .6), i)


start('103-swit', klatka, SEK, 6.4, tlo_, 'plac-swit')
