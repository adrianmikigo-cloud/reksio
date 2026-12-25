"""111 Anamorficzny błysk: kadr filmowy — pasy, chłodne cienie, ciepłe światła
i poziome niebieskie smugi światła, jak z obiektywu anamorficznego.
Zdjęcie: ../zdjecia/ciezarowka.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('ciezarowka')
P = np.clip(P, 0, 1)
# grade: cienie w chłodny błękit, światła w ciepły bursztyn
jas = np.clip(P.max(2, keepdims=True) ** 1.4, 0, 1)
P = P * (.86 + .30 * jas) + (1 - jas) * np.array([.04, .10, .18], 'float32') * .9
P = P * np.array([1.10, 1.00, .90], 'float32')
P = np.clip(P, 0, 1) ** 1.04

L = Logo(800, 610, 880)
CIEN = podklad(L, .58, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.50)

BAR = 132                                                  # pasy 2,39:1
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')

# źródła smug: jasne punkty w kadrze (refleksy na karoserii)
r = np.random.default_rng(111)
SM = [(320, 470, .9), (980, 520, .75), (700, 640, .5)]


def smugi(ob, t, moc):
    if moc <= .02:
        return ob
    m = np.zeros((H, W), 'float32')
    for x, y, a in SM:
        dl = 1050 + 300 * math.sin(t * .9 + x)
        cv2.line(m, (int(x - dl), int(y)), (int(x + dl), int(y)), a, 9, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 11)
    m2 = cv2.GaussianBlur(m, (0, 0), 46)
    return ob + ((m * 1.5 + m2 * 1.0) * moc)[..., None] * np.array([.34, .62, 1., ], 'float32')


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.03 + .05 * u, -14 + 28 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 980).astype('float32')
    ob = smugi(ob, t, .55 + .45 * plynnie(t, .4, 3.2))
    if znak:
        q = wych(t, 5.0, 6.2)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(q, 1)) * np.array([.86, .95, 1., ], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    ob = ob * WIN
    # delikatny „scrim” u dołu, żeby logo miało równe tło na burcie
    sc = np.clip((YY - 900) / 620., 0, 1)[..., None] ** 1.3 * .34
    ob = ob * (1 - sc)
    ob[:BAR] = ob[:BAR] * .05
    ob[H - BAR:] = ob[H - BAR:] * .05
    return ob


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('111-anamorficzny', klatka, SEK, 6.0, tlo_, 'ciezarowka-anamorficzny')
