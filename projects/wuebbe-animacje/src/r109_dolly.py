"""109 Dolly zoom: środek kadru trzyma skalę, a brzegi uciekają — efekt „vertigo”,
znany z filmów. Na końcu ruch zatrzymuje się i w kadrze staje logo.
Zdjęcie: ../zdjecia/naczepa.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('rebak')
P = np.clip(P, 0, 1) ** 1.16 * np.array([1.02, .97, .96], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 900)
CIEN = podklad(L, .70, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.50)

H2, W2 = H // 2, W // 2
YY, XX = np.mgrid[0:H, 0:W]
YY = YY.astype('float32')
XX = XX.astype('float32')
RAD = np.sqrt(((XX - .5 * W) / (0.5 * W * 1.05)) ** 2 + ((YY - .46 * H) / (0.5 * H * .92)) ** 2)
# maska: środek nietknięty, brzegi rozciągane
MASK = np.clip((RAD - .34) / .46, 0, 1)
MASK = MASK * MASK * (3 - 2 * MASK)
MASK = cv2.GaussianBlur(MASK, (0, 0), 26)[..., None]


def zoom(ob, s):
    m = np.float32([[s, 0, (1 - s) * W2 + 0], [0, s, (1 - s) * (H * .46)]])
    return cv2.warpAffine(ob, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def kam(t):
    # lekki najazd całości + dolly: brzegi rozjeżdżają się do 1,26
    u = plynnie(t, 0., 6.6)
    s = 1.0 + .24 * u * u
    return s


def widok(t, i, znak=True, przes=0.):
    base = ruch(P, 1.05, -18 + 30 * plynnie(t, 0., SEK), 4, 540, 1000)
    ob = base.astype('float32')
    s = kam(t)
    roz = zoom(ob, s)
    ob = ob * (1 - MASK) + roz * MASK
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


start('109-dolly-zoom', klatka, SEK, 6.2, tlo_, 'rebak-dolly')
