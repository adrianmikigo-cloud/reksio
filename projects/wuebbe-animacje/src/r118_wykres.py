"""118 Wykres: las czytany jak wykres słupkowy — z kolumn światła układają się litery WÜBBE.
Zdjęcie: ../zdjecia/lot.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 14.5
T0 = 11.9
P = plakat('lot')
P = np.clip(P, 0, 1) ** 1.16 * np.array([1.00, 1.02, 1.00], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .08

L = Logo(800, 540, 500)
Z = Znak(L, .50, 78)
WIN = winietaf(.50)

MK = litery('WÜBBE', 300, odstep=10)
SX = 880. / MK.shape[1]                       # skala liter do kadru
BAS = 1560.                                   # podstawa słupków
KOL = np.array([.42, .78, .10], 'float32')
KOL2 = np.array([.78, .96, .52], 'float32')
KROK = 13


def kolumny():
    """Dla każdej kolumny liter: pionowe odcinki (początek, koniec) w pikselach kadru."""
    kol = []
    for x in range(0, MK.shape[1], 6):
        c = MK[:, x] > .5
        if not c.any():
            continue
        d = np.diff(c.astype('int8'))
        st_ = list(np.nonzero(d == 1)[0] + 1)
        en_ = list(np.nonzero(d == -1)[0] + 1)
        if c[0]:
            st_ = [0] + st_
        if c[-1]:
            en_ = en_ + [len(c)]
        tops = [(BAS - (MK.shape[0] - a) * SX, BAS - (MK.shape[0] - b) * SX) for a, b in zip(st_, en_)]
        kol.append((540 + (x - MK.shape[1] / 2) * SX, tops))
    return kol


KOL_ = kolumny()
r = np.random.default_rng(118)
JIT = r.uniform(0, .5, len(KOL_))


def slupki(ob, t):
    p = plynnie(t, 1.2, 9.4)
    if p <= .002:
        return ob
    for i, (x, tops) in enumerate(KOL_):
        u = np.clip((p - JIT[i] * .35) / .62, 0, 1)
        if u <= .002:
            continue
        e = u ** 1.25
        for (y0, y1) in tops:
            y0n = BAS - (BAS - y0) * e
            y1n = BAS - (BAS - y1) * e
            if y1n - y0n < 1:
                continue
            x0 = int(x)
            cv2.line(ob, (x0, int(y1n)), (x0, int(y0n)), tuple(float(v) for v in KOL * .5), KROK, cv2.LINE_AA)
            cv2.line(ob, (x0, int(y1n)), (x0, int(y0n)), tuple(float(v) for v in KOL), KROK - 4, cv2.LINE_AA)
            cv2.line(ob, (x0, int(y0n)), (x0, int(y0n) + 22), tuple(float(v) for v in KOL2), KROK - 4, cv2.LINE_AA)
    cv2.line(ob, (60, int(BAS)), (W - 60, int(BAS)), (0.55, 0.60, 0.5), 3, cv2.LINE_AA)
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.05 + .05 * u, -8 + 16 * u, 4 - 8 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 980).astype('float32')
    if znak:
        ob = slupki(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('118-wykres', klatka, SEK, SEK - .5, tlo_, 'las-wykres')
