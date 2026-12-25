"""106 Cień chmury: po polu przechodzi cień chmury, słońce oświetla raz jedną, raz drugą
stronę kadru; w końcu światło zatrzymuje się na maszynie i na logo.
Zdjęcie: ../zdjecia/pole.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('pole')
P = np.clip(P, 0, 1) ** .98 * np.array([1.08, 1.01, .92], 'float32')
SUN = np.clip(P, 0, 1) ** 1.04 * np.array([1.22, 1.04, .84], 'float32') + .02    # w słońcu
CZU = np.clip(P, 0, 1) ** 1.30 * np.array([.42, .52, .70], 'float32') + .006      # w cieniu

HH, WW = P.shape[:2]
r = np.random.default_rng(106)
CH = cv2.GaussianBlur(r.normal(0, 1, (HH // 10, WW // 10)).astype('float32'), (0, 0), 7)
CH = cv2.resize(CH, (WW, HH))
CH = CH / (np.abs(CH).max() + 1e-6)

L = Logo(780, 540, 930)
CIEN = podklad(L, .50, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.46)


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .06 * u, -16 + 32 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    # granica cienia: miękka, przesuwa się po skosie; pod koniec zatrzymuje się za maszyną
    poz = plynnie(t, .4, 7.4)
    xs = 1600 - 3200 * poz
    YY = np.mgrid[0:HH, 0:WW][0].astype('float32')
    XX = np.mgrid[0:HH, 0:WW][1].astype('float32')
    d = (XX + YY * .38 - xs) / 780 + CH * .35
    cien = np.exp(-(d ** 2))                      # szeroki pas cienia chmury
    cien = np.clip(cien * 1.25, 0, 1)
    pl = SUN * (1 - cien[..., None]) + CZU * cien[..., None]
    # jasna krawędź chmury: słońce tuż za cieniem
    pl = pl + (np.exp(-((d - .72) / .10) ** 2) * .22)[..., None] * np.array([1., .88, .62], 'float32')
    ob = ruch(pl, z, dx + przes, dy, 540, 960).astype('float32')
    if znak:
        q = wych(t, 5.0, 6.3)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(q, 1)) * np.array([1., .94, .74], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 14 * math.sin(t * .45)), i)


start('106-cien-chmury', klatka, SEK, 6.0, tlo_, 'pole-cien-chmury')
