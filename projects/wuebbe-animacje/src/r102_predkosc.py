"""102 Prędkość: harwester przy drodze w ruchu. Kamera prowadzi za maszyną, obraz ucieka w smugi,
w końcu ruch się uspokaja i w kadrze staje logo firmy.
Zdjęcie: ../zdjecia/lot.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 8.5
P = plakat('lot')
P = np.clip(P, 0, 1) ** 1.04 * np.array([1.02, 1.00, .98], 'float32') + .012

L = Logo(790, 540, 880)
CIEN = podklad(L, .48, 78)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 42)
WIN = winietaf(.48)
YY = np.mgrid[0:H, 0:W][0].astype('float32')

r = np.random.default_rng(102)
n = 90
# smugi pędu: jasne kreski w dwóch planach
SM = r.uniform(0, H, n)
SMR = r.uniform(40, 320, n)
SMV = r.uniform(1800, 5200, n)
SMJ = r.uniform(.10, .34, n)
SMY = r.uniform(0, H, n)
SMSZ = r.uniform(1, 3, n)


def smugi(ob, t, moc):
    if moc <= .01:
        return ob
    m = np.zeros((H, W), 'float32')
    for i in range(n):
        x = (SMR[i] - SMV[i] * t) % (W + 700) - 350
        y = SMY[i] + 6 * math.sin(t * 2.1 + i)
        cv2.line(m, (int(x), int(y)), (int(x + SMJ[i] * SMV[i] * .12), int(y)), 1., int(SMSZ[i]), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.4)
    return ob + m[..., None] * moc * np.array([.90, .95, 1., ], 'float32') * .55


def kam(t):
    u = plynnie(t, 0., SEK)
    dx = 150 * (1 - plynnie(t, 0., 3.0)) - 40 * u
    return 1.26 - .05 * u, dx, -30 - 12 * u


def rozm(ob, px):
    """Poziome rozmycie ruchu: krótki box w osi X."""
    l = int(max(1, px))
    if l <= 2:
        return ob
    k = np.ones((1, l), 'float32') / l
    return cv2.filter2D(ob, -1, k, borderType=cv2.BORDER_REFLECT)


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960)
    # największy pęd na początku, potem uspokojenie
    ped = (1 - plynnie(t, .2, 4.4)) ** 1.4
    ob = rozm(ob.astype('float32'), 2 + 17 * ped)
    ob = smugi(ob, t, ped * .9)
    # rozjaśnienie nieba w ruchu i lekkie przyciemnienie dołu
    ob = ob * (1 - .10 * ped * (1 - np.exp(-((YY - 1500) / 700) ** 2))[..., None])
    if znak:
        w = wych(t, 3.9, 5.2, 2.1)
        if w > .002:
            ob = ob * (1 - CIEN * min(w, 1) * .9)
            ob = ob + GLOW[..., None] * (.24 * min(w, 1)) * np.array([.92, .96, 1., ], 'float32')
            # smugi za znakiem: trzy ślady w prawo, gasnące
            for k, a in ((1, .22), (2, .12)):
                M = np.float32([[1, 0, -46 * k * (1 - min(w, 1))], [0, 1, 0]])
                q = cv2.warpAffine(C, M, (W, H), flags=cv2.INTER_LINEAR)
                ob = naloz(ob, q, min(w, 1.02) * a)
            ob = naloz(ob, C, min(w, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i).astype('float32'), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 14 * math.sin(t * .5)).astype('float32'), i)


start('102-predkosc', klatka, SEK, 5.0, tlo_, 'harwester-ped')
