"""97 Głębia: forwarder z ładunkiem gałęzi pod światło. Tło i maszyna to dwie warstwy,
kamera je rozjeżdża, a logo siada między nimi — ramię maszyny przechodzi przed znakiem.
Zdjęcie: ../zdjecia/galezie.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
SC = Scena('galezie', 2.68, 430, 425, 540, 1250, 26, 40, 150, 620, lat=True, roz=7,
           ton_=lambda a: kolorki(a, 1.14, 1.0, -.03))
_bg, _masz = SC.b, SC.f
SC.f = None

L = Logo(770, 540, 1020)
CIEN = podklad(L, .54, 80)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 44)
WIN = winietaf(.50)
YYb, XXb = np.mgrid[0:H, 0:W]
BACK = np.clip(1 - .34 * np.exp(-(((XXb - 540) / 480) ** 2 + ((YYb - 1010) / 300) ** 2)), 0, 1)[..., None].astype('float32')
PY = Pyl(120, 97, (1., .90, .68), .12, 16, -8)
r = np.random.default_rng(97)
# liście i igliwie w pierwszym planie: duże, rozmyte, płyną wolniej niż kamera
n = 26
LF = np.c_[r.uniform(0, W, n), r.uniform(0, H, n), r.uniform(16, 62, n), r.uniform(4, 14, n), r.uniform(-18, 18, n)]


def liscie(ob, t, z):
    m = np.zeros((H, W), 'float32')
    for x, y, rad, v, vx in LF:
        cy = (y + v * t * (2.4 + z)) % (H + 200) - 100
        cx = (x + vx * t) % (W + 200) - 100
        cv2.ellipse(m, (int(cx), int(cy)), (int(rad), int(rad * .55)), (vx * 3 + t * 12) % 180, 0, 360, .55, -1)
    m = cv2.GaussianBlur(m, (0, 0), 9)
    return ob * (1 - .30 * m[..., None]) + (m * .30)[..., None] * np.array([.20, .17, .10], 'float32')


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.00 + .06 * u, 26 - 62 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    dx += przes
    par = .12 + .05 * math.sin(t * .8)
    bg = _bg.rys(SC.sk * z, SC.X + dx, SC.Y + dy, SC.sx, SC.sy, w=W, h=H, odbij=True)[..., :3]
    # światło: niskie słońce z prawej, mgiełka w koronach
    YY = np.mgrid[0:H, 0:W][0].astype('float32')
    XX = np.mgrid[0:H, 0:W][1].astype('float32')
    glow = np.exp(-(((XX - 1080) ** 2) / (2 * 620 ** 2) + ((YY - 300) ** 2) / (2 * 500 ** 2)))
    bg = bg + (.13 * glow)[..., None] * np.array([1., .86, .60], 'float32')
    bg = bg * np.array([.94, .98, 1.02], 'float32')
    bg = np.clip(bg, 0, 1) ** 1.12 * (1 - .26 * (1 - np.exp(-((YY - 200) / 700) ** 2))[..., None])
    if _masz is not None:                                   # maszyna bliżej kamery — przesuwa się mocniej
        w = _masz.rys(SC.sk * z * (1 + par), SC.X + dx * (1 + par * 4), SC.Y + dy * (1 + par * 2), SC.sx, SC.sy, w=W, h=H)
        c = cv2.GaussianBlur(w[..., 3], (0, 0), 4)
        bg = naloz(bg * (1 - .26 * c[..., None]), w)
    if znak:
        q = wych(t, 3.0, 4.6)
        if q > .002:
            bg = bg * (1 - (1 - BACK) * min(q, 1))
            bg = bg * (1 - CIEN * min(q, 1) * .9)
            bg = bg + GLOW[..., None] * (.26 * min(q, 1)) * np.array([1., .88, .60], 'float32')
            bg = naloz(bg, C, min(q, 1.04))
    bg = liscie(bg, t, z)
    return bg * WIN


def klatka(t, i):
    return wyj(PY.rys(widok(t, i).astype('float32'), t, .9), i)


def tlo_(t, i):
    return wyj(PY.rys(widok(t, i, False, 18 * math.sin(t * .5)).astype('float32'), t, .7), i)


start('97-glebia', klatka, SEK, 6.2, tlo_, 'galezie-glebia')
