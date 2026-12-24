"""96 Kompas: rzędy kłód na leśnej drodze jak mapa. Po kadrze obraca się róża wiatrów i igła,
igła zatrzymuje się na północy, a w środku pojawia się logo firmy.
Zdjęcie: ../zdjecia/tory.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
P = plakat('tory')
P = np.clip(P, 0, 1) ** 1.06 * np.array([.98, 1.00, 1.02], 'float32')
P = P + .07 * cv2.GaussianBlur(P, (0, 0), 40)
P = P * np.array([.80, .90, .96], 'float32')

CX, CY = 540., 960.
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')
RAD = np.hypot(XX - CX, YY - CY)
TH = np.arctan2(YY - CY, XX - CX)


def pierscien(R, n, dl, gr):
    """Cienki okrąg i n kresek do środka."""
    linia = np.exp(-((RAD - R) / gr) ** 2)
    s = np.cos(n * TH)
    kres = np.clip((s - .99995) / .00005, 0, 1) * np.clip((R - RAD) / dl, 0, 1) * ((RAD < R) & (RAD > R - dl))
    return np.clip(linia + kres, 0, 1)


ROZA = (pierscien(428, 72, 24, 2.0) * 1.00 + pierscien(372, 24, 13, 1.8) * .62
        + pierscien(292, 12, 34, 1.8) * .80)
ROZA = cv2.GaussianBlur(ROZA.astype('float32'), (0, 0), .6)
# igła kompasu: wąski romb w pionie
IG = np.zeros((H, W), 'float32')
cv2.fillPoly(IG, [np.array([[540, 960 - 330], [560, 960], [540, 960 + 40], [520, 960]], 'int32')], 1.0)
IGT = np.zeros((H, W), 'float32')                                   # zielony koniec igły
cv2.fillPoly(IGT, [np.array([[540, 960 - 330], [560, 960 - 40], [540, 960 - 20], [520, 960 - 40]], 'int32')], 1.0)
IG = cv2.GaussianBlur(IG, (0, 0), 1.0)
IGT = cv2.GaussianBlur(IGT, (0, 0), 1.0)
IGO = np.clip(cv2.dilate(IG, np.ones((15, 15))) - IG, 0, 1)        # ciemna obwódka igły
IGO = cv2.GaussianBlur(IGO, (0, 0), 2.5)
# litery kierunków
LIT = {}
for z, (dx, dy) in (('N', (0, -1)), ('O', (1, 0)), ('S', (0, 1)), ('W', (-1, 0))):
    LIT[z] = (wstaw(litery(z, 46, 0)[..., None].repeat(3, 2)[..., 0], CX + dx * 466, CY + dy * 466, (1, 1, 1)), dx, dy)

L = Logo(700, 540, 960)
CIEN = podklad(L, .40, 70)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 46)
WIN = winietaf(.44)
PY = Pyl(60, 96, (1., .96, .84), .05, 8, -4)


def kat_igly(t):
    """Igła: obrót, potem trzy drgnięcia i zatrzymanie na północy."""
    a = -150 + 150 * plynnie(t, .2, 3.2)
    a += 26 * math.exp(-((t - 3.55) / .30) ** 2) * math.sin((t - 3.55) * 26)
    a += 12 * math.exp(-((t - 4.15) / .22) ** 2) * math.sin((t - 4.15) * 30)
    return a


def obrot(m, kat):
    return cv2.warpAffine(m, cv2.getRotationMatrix2D((CX, CY), kat, 1.), (W, H), flags=cv2.INTER_LINEAR)


def widok(t, i, znak=True, przes=0.):
    z = 1.14 + .05 * plynnie(t, 0., SEK)
    obr = -2.6 + 5.0 * plynnie(t, 0., SEK)
    ob = ruch(P, z, -24 + 40 * przes, 10, 540, 960, obr)
    # róża i igła
    r_ = plynnie(t, .7, 2.0)
    ob = ob + (ROZA * (.52 + .10 * math.sin(t * 1.6)))[..., None] * r_ * np.array([.86, .99, 1., ], 'float32')
    kat = kat_igly(t) * plynnie(t, .3, 1.0)
    ig = obrot(IG, kat)
    gt = obrot(IGT, kat)
    io = obrot(IGO, kat)
    ob = ob * (1 - .55 * io[..., None])
    ob = ob * (1 - .88 * ig[..., None]) + ig[..., None] * 1.0
    ob = ob * (1 - gt[..., None]) + gt[..., None] * np.array([.35, .72, .10], 'float32')
    # obrys światła obiegający różę
    q = (t * .55) % 1.
    sweep = np.exp(-(((TH - (q * math.tau - math.pi)) + math.pi) % math.tau - math.pi) ** 2 / .10)
    ob = ob + (sweep * np.exp(-((RAD - 430) / 60) ** 2))[..., None] * .16 * np.array([.55, .95, .25], 'float32')
    for z_, (m, dx, dy) in LIT.items():
        ob = ob + m[..., :3] * .85 * plynnie(t, 1.2, 2.4)
    if znak:
        w = wych(t, 4.0, 5.3)
        if w > .002:
            ob = ob * (1 - CIEN * min(w, 1) * .9)
            ob = ob + GLOW[..., None] * (.22 * min(w, 1)) * np.array([.90, 1., .70], 'float32')
            ob = naloz(ob, C, min(w, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(PY.rys(widok(t, i).astype('float32'), t, .5), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 10 * math.sin(t * .5)).astype('float32'), i)


start('96-kompas', klatka, SEK, 6.0, tlo_, 'klody-kompas')
