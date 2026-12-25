"""112 Szkic: kadr zaczyna się jako rysunek ołówkiem, potem „zamalowuje się” zdjęciem
od lewej do prawej; na koniec w kadrze staje logo.
Zdjęcie: ../zdjecia/crambo.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('crambo')
P = np.clip(P, 0, 1) ** 1.04 * np.array([1.03, 1.00, .97], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

# rysunek: kreska ołówka z gradientu (Sobel) + delikatne cieniowanie tonalne
G = cv2.cvtColor(np.clip(P, 0, 1).astype('float32'), cv2.COLOR_RGB2GRAY)
GX = cv2.Sobel(G, cv2.CV_32F, 1, 0, ksize=3)
GY = cv2.Sobel(G, cv2.CV_32F, 0, 1, ksize=3)
MAG = np.sqrt(GX * GX + GY * GY)
MAG = MAG / (np.percentile(MAG, 99.2) + 1e-6)
KR = np.clip(MAG * 1.45, 0, 1) ** .82
KR = cv2.GaussianBlur(KR, (0, 0), .9)
CIEN_T = np.clip((1 - G) ** 1.5, 0, 1)                  # lekkie cienie pod maszyną
PAP = np.array([.97, .96, .91], 'float32')
GR = np.array([.16, .16, .18], 'float32')
SZK = PAP[None, None, :] * (1 - KR[..., None] * .90) + GR[None, None, :] * (KR[..., None] * .90)
SZK = SZK * (1 - CIEN_T[..., None] * .28)

L = Logo(790, 540, 900)
CIEN = podklad(L, .54, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.50)
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.02 + .06 * u, -14 + 30 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960).astype('float32')
    sz = ruch(SZK, z, dx + przes, dy, 540, 960).astype('float32')
    # zamalowanie: pionowa granica przesuwa się w prawo, brzeg lekko postrzępiony
    xg = 2260 - 2700 * plynnie(t, .5, 5.6)
    pos = (XX - xg) / 190.
    pos = pos + .06 * np.sin(YY[:, :1] / 70.)    # lekko falująca krawędź
    k = np.clip(pos, 0, 1)
    k = k * k * (3 - 2 * k)
    ob = sz * (1 - k[..., None]) + ob * k[..., None]
    if znak:
        q = wych(t, 5.4, 6.6)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(q, 1)) * np.array([1., .94, .74], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('112-szkic', klatka, SEK, 6.0, tlo_, 'crambo-szkic')
