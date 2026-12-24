"""62 Tusz: czerwień i czerń rozlewają się w wodzie, wirują, a potem same układają się w logo.

Farba rusza z gotowego logo i rozchodzi się w polu wirów, a film puszcza ten ruch od końca. Pięć warstw na różnej głębokości.
"""
from silnik import *

SEK = 8.0
KROKI, WAR = 130, 5
k, x, y = polozenie(.82, 860)
M = maski(k, x, y)
zew = odl(M['obwodka'])
kontur = np.clip(3.2 - np.abs(zew - 1.2), 0, 1)
TUSZ = np.dstack([M['CZE'], np.maximum.reduce([M['CZA'], M['fight-team'], kontur * (1 - M['reksio'])])]).astype('float32')
POZ = [TUSZ] + [np.dstack([rozmyj(TUSZ[..., c], s) for c in (0, 1)]) for s in (1.6, 4, 9)]
WODA = np.array([1.62, 1.72, 1.78], 'float32')


def swiatlo(c):
    return -np.log(1 - .97 * np.float32(c) ** 2.2) / 1.35


SR = -np.log(swiatlo([.86, .16, .17]) / WODA).astype('float32')
SK = -np.log(swiatlo([.085, .085, .10]) / WODA).astype('float32')
MAPY = [mapy_ruchu(KROKI, 62 + i, 10.5, .0034, ((330, .62), (150, .8), (64, .62))) for i in range(WAR)]
KAU = [szum(700 + i, 1500, 2500, 210, 3) for i in range(2)]
g = np.clip(1.12 - .42 * np.hypot((np.mgrid[0:H, 0:W][1].astype('float32') - 430) / 1100, (np.mgrid[0:H, 0:W][0].astype('float32') - 500) / 1500) ** 1.5, .3, 2).astype('float32')
WIN = winieta(.28) * g[..., None]


def tlo_wody(t):
    a = plyn(KAU[0], 40 + t * 26, 30 + t * 14) + plyn(KAU[1], 300 - t * 22, 80 + t * 19)
    a = np.exp(-((a - 1.0) / .085) ** 2)                      # jasne żyłki światła jak na dnie basenu
    return WODA * WIN * (1 + .075 * cv2.GaussianBlur(a, (0, 0), 3)[..., None])


def farba(tex, n, waga=(.30, .24, .18, .15, .13)):
    d = np.zeros((H, W, 2), 'float32')
    u = min(n / KROKI, 1) * (len(tex) - 1.001)
    a = int(u)
    q = tex[a] * (1 - u + a) + tex[a + 1] * (u - a) if len(tex) > 1 else tex[0]
    for i in range(WAR):
        mx, my = mapa_w(MAPY[i], n)
        d += cv2.remap(q, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * waga[i]
    return d


def klatka(t, i):
    s = min(t / 4.9, 1)
    n = (KROKI - 1) * (1 - s) ** 1.9
    d = farba(POZ, n)
    d *= 1 + .5 * n / KROKI
    a = tlo_wody(t) * np.exp(-(d[..., :1] * SR + d[..., 1:] * SK))
    b = float(prog(5.0, 5.7, t) * (1 - prog(5.7, 6.9, t)))    # delikatny przebłysk po złożeniu
    if b > 0:
        pas = np.exp(-(((np.mgrid[0:H, 0:W][1] + np.mgrid[0:H, 0:W][0] * .35) - 200 - 1500 * (t - 5.0) / 1.9) / 130) ** 2).astype('float32')
        a = a * (1 + .30 * b * pas[..., None])
    a = kamera(a, 1.10 - .10 * float(prog(0, 5.2, t)) + .012 * max(t - 5.2, 0) / 2.8)
    return ton(a, 1.35, i, .7)


# samo tło: tusz krąży przy brzegach, środek zostaje jasny
_y, _x = np.mgrid[0:H, 0:W].astype('float32')
_br = prog(.62, 1.05, np.hypot((_x - W / 2) / (W * .62), (_y - 900) / (H * .52)))
PLAMY = [np.dstack([prog(.50, .60, szum(720 + c, W, H, 430, 3)) * _br for c in (0, 1)]).astype('float32')]
PLAMY[0][..., 0] *= 1 - PLAMY[0][..., 1]


def samo(t, i):
    d = farba(PLAMY, 60 + t * 8.5)
    return ton(tlo_wody(t) * np.exp(-(d[..., :1] * SR + d[..., 1:] * SK) * 1.1), 1.35, i, .7)


start('62-tusz', klatka, SEK, 7.4, samo, 'tusz')
