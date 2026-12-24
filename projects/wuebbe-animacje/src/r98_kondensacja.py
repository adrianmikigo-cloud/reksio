"""98 Kondensacja: widok z kabiny na las. Szyba zaparowana, krople spływają,
ręka przeciera okrąg — w czystym miejscu pojawia się logo firmy.
Zdjęcie: ../zdjecia/lot.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('lot')
P = np.clip(P, 0, 1) ** 1.04 * np.array([1.04, 1.00, .94], 'float32')
# słońce w kadrze: rozbłysk i mgiełka
YYp, XXp = np.mgrid[0:P.shape[0], 0:P.shape[1]]
XXp = XXp.astype('float32')
YYp = YYp.astype('float32')
SL = np.exp(-(((XXp - 980) ** 2 + (YYp - 700) ** 2) / (2 * 300 ** 2)))
P = P + SL[..., None] * .34 * np.array([1., .88, .62], 'float32')
P = P + cv2.GaussianBlur(P, (0, 0), 60) * .16

YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')

# zaparowana szyba: rozmyta, mleczna mgła
MG = cv2.GaussianBlur(P, (0, 0), 26)
MG = MG * .82 + np.array([.30, .31, .32], 'float32') * .34
MG = MG + .10 * np.array([1., .97, .90], 'float32')
# krople na szybie
r = np.random.default_rng(98)
n = 150
KD = np.c_[r.uniform(0, W, n), r.uniform(0, H, n), r.uniform(4, 12, n), r.uniform(0, 6.28, n)]
MASK = np.zeros((H, W), 'float32')          # obwódki kropli
SRD = np.zeros((H, W), 'float32')           # ich środki
for x, y, rad, _ in KD:
    cv2.circle(MASK, (int(x), int(y)), int(rad), 1., 2)
    cv2.circle(SRD, (int(x), int(y)), int(rad * .7), 1., -1)
MASK = cv2.GaussianBlur(MASK, (0, 0), 1.5)
SRD = cv2.GaussianBlur(SRD, (0, 0), 2.5)
KRO = cv2.GaussianBlur(MASK, (0, 0), 5)
# strużki: kilka pionowych smug wody
ST = np.zeros((H, W), 'float32')
for x0 in r.uniform(0, W, 14):
    szer = r.uniform(4, 16)
    cv2.rectangle(ST, (int(x0), int(r.uniform(0, H * .6))), (int(x0 + szer), int(H)), 1, -1)
ST = cv2.GaussianBlur(ST, (0, 0), 7) * .55

L = Logo(780, 540, 900)
CIEN = podklad(L, .42, 74)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.42)
YYb, XXb = np.mgrid[0:H, 0:W]
BACK = np.clip(1 - .34 * np.exp(-(((XXb - 540) / 500) ** 2 + ((YYb - 900) / 310) ** 2)), 0, 1)[..., None].astype('float32')


def czysto(t, przes=0.):
    """Koło przetarcia: rośnie od środka, brzeg nierówny, do końca prawie cały kadr."""
    u = plynnie(t, 1.3, 6.6)
    rad = 120 + 1250 * u
    kat = np.arctan2(YY - 940, XX - (540 + przes))
    szum_ = 1 + .13 * np.sin(kat * 4.3 + 1.2) + .07 * np.sin(kat * 9.1 - 2.0)
    d = np.hypot(XX - (540 + przes), YY - 940)
    k = np.clip((rad * szum_ - d) / 90, 0, 1)
    return k * k * (3 - 2 * k)


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.44 - .03 * u, -18 + 36 * u, 6 - 16 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960)
    mg = ruch(MG, z, dx + przes, dy, 540, 960)
    k = czysto(t, przes)
    ob = mg * (1 - k[..., None]) + ob * k[..., None]
    # krople: jaśniejszy obwód i ciemniejszy środek, mocniej widoczne na zaparowanej części
    q_ = .55 + .45 * (1 - k)
    ob = ob + (MASK * .26 * q_)[..., None] * np.array([.98, .99, 1., ], 'float32')
    ob = ob * (1 - (SRD * .13 * q_)[..., None])
    ob = ob * (1 - .14 * (ST * (1 - k * .8))[..., None])
    if znak:
        q = wych(t, 4.2, 5.6)
        if q > .002:
            ob = ob * (1 - (1 - BACK) * min(q, 1))
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.28 * min(q, 1)) * np.array([1., .92, .68], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i).astype('float32'), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 14 * math.sin(t * .45)).astype('float32'), i)


start('98-kondensacja', klatka, SEK, 6.4, tlo_, 'las-zaparowana-szyba')
