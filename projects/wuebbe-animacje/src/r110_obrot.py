"""110 Obrót: kamera „obchodzi” maszynę — tło przesuwa się mocniej niż ona,
po niej przechodzi pas światła, a na końcu w kadrze staje logo.
Zdjęcie: ../zdjecia/deere.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('deere')
P = np.clip(P, 0, 1) ** 1.10 * np.array([1.05, .99, .94], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 50) * .12

L = Logo(790, 540, 900)
CIEN = podklad(L, .62, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.52)

YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')


def obrot(ob, u):
    """Pseudo-3D: przesunięcie poziome zależy od wysokości (bliżej dołu = mniejszy ruch),
    plus lekka zmiana skali i pionu — kamera jakby przechodziła łukiem."""
    a = math.sin(u * math.pi * .9)
    dx = 34 * a                                     # max 34 px w bok
    wsp = (YY / H) ** 1.6                           # dół prawie stoi, góra ucieka
    mapx = (XX + dx * (1 - .82 * wsp)).astype('float32')
    mapy = (YY + 8 * a * (1 - wsp)).astype('float32')
    out = cv2.remap(ob.astype('float32'), mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    s = 1.0 + .02 * math.cos(u * math.pi * .9)
    m = np.float32([[s, 0, (1 - s) * 540], [0, s, (1 - s) * 1000]])
    return cv2.warpAffine(out, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def widok(t, i, znak=True, przes=0.):
    u = plynnie(t, 0., 6.8)
    ob = ruch(P, 1.04, -16 + 30 * u, 4, 540, 1010)
    ob = obrot(ob, u)
    # pas światła przechodzi po maszynie z lewej na prawo
    xp = -500 + 2400 * plynnie(t, .6, 6.4)
    pas = np.exp(-((XX - xp) / 430.) ** 2) * np.exp(-((YY - 1160) / 820.) ** 2)
    ob = ob + (pas * .13)[..., None] * np.array([1., .93, .78], 'float32')
    if znak:
        q = wych(t, 5.2, 6.4)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(q, 1)) * np.array([1., .94, .74], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('110-obrot', klatka, SEK, 6.0, tlo_, 'deere-obrot')
