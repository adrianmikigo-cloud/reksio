"""91 Słoje: przekrój pnia zaczyna się obracać pierścień po pierścieniu, a ze słojów układa się zdjęcie, potem następne.
Zdjęcia: sennebogen i zniwa (../zdjecia, strona firmy). Przekrój pnia jest narysowany programowo."""
from foto import *

SEK = 8.5
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
KA = [plakat('sennebogen', lambda a: kolorki(a, 1.10, 1.02, .015, .80)), plakat('zniwa', lambda a: kolorki(a, 1.2, 1.08, .0, .86))]
KA[1] *= (.34 + .66 * prog(420, 1180, np.arange(KA[1].shape[0], dtype='float32') - ZAP))[:, None, None].astype('float32')   # niebo ciemniejsze pod logo
L = Logo(800, 540, 500)
Z = Znak(L, .5, 95)
WIN = winietaf(.36)
CX, CY = 540, 960
r = np.random.default_rng(91)
# odległość od rdzenia z naturalnym zafalowaniem słojów
dx, dy = xx - CX, yy - CY
R0, TH = np.hypot(dx, dy), np.arctan2(dy, dx)
fal = sum(a * np.sin(k * TH + f) for a, k, f in ((.040, 2, .6), (.026, 3, 2.1), (.015, 5, 4.), (.008, 9, 1.2)))
D = R0 * (1 + fal * np.clip(R0 / 300, 0, 1)) + (szum(7, W, H, 300, 3)[:H, :W] - .5) * 26
GR = np.array([0, 78, 150, 236, 318, 416, 500, 604, 700, 812, 930, 1300], 'float32')
NR = len(GR) - 1
IX = np.clip(np.digitize(D, GR) - 1, 0, NR - 1).astype('int32')
KR = np.full((H, W), 1e3, 'float32')                 # odległość od granicy pierścienia
for g in GR[1:-1]:
    KR = np.minimum(KR, np.abs(D - g))

# drewno: jasne i ciemne przyrosty, pęknięcia promieniste, ciemniejszy brzeg
f1 = D / 9.5 + 3.0 * (szum(8, W, H, 160, 3)[:H, :W] - .5)
pas = .5 + .5 * np.sin(f1 * 2 * math.pi * .5 + .8 * np.sin(f1 * .37))
pas = cv2.GaussianBlur(pas ** 1.7, (0, 0), 1.2)
wlok = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('float32'), (0, 0), 1.1)
wlok /= wlok.std()
prom = cv2.GaussianBlur(r.normal(0, 1, (720, 1)).astype('float32'), (0, 0), 1.0)[:, 0]
pr_ = np.interp((TH + math.pi) / (2 * math.pi) * 719, np.arange(720), prom / prom.std())
J, C_ = lin(np.array([222, 178, 116], 'float32') / 255), lin(np.array([134, 84, 42], 'float32') / 255)
WOOD = J * (1 - .78 * pas[..., None]) + C_ * .78 * pas[..., None]
WOOD *= (1 + .07 * wlok + .06 * pr_)[..., None] * (1.05 - .40 * np.clip(D / 1100, 0, 1) - .3 * np.exp(-(D / 34) ** 2))[..., None]
sz = np.zeros((H, W), 'float32')
for a, l, s_ in ((.7, 520, 5), (2.5, 360, 4), (-1.9, 640, 6), (-.5, 280, 3.5)):
    d_ = np.abs(np.sin(TH - a - .05 * np.sin(R0 / 70))) * R0
    sz = np.maximum(sz, np.clip(1 - d_ / (s_ * np.clip(1 - R0 / l, 0, 1) + .01), 0, 1) * (np.cos(TH - a) > 0) * (R0 < l) * (R0 > 14))
WOOD = (WOOD * (1 - .88 * sz[..., None])).clip(0, 1).astype('float32')

KIER = np.array([1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1], 'float32')
KA0 = KIER * np.array([210, 150, 120, 165, 100, 135, 95, 120, 80, 105, 70], 'float32')
SM = cv2.GaussianBlur(np.stack([D], -1).astype('float32'), (0, 0), .01)


def katy(t):
    """Obrót każdego pierścienia i postęp zmian: drewno -> zdjęcie 1 -> zdjęcie 2."""
    j = np.arange(NR)
    a, p1, p2 = np.zeros(NR), np.zeros(NR), np.zeros(NR)
    for k in j:
        z = .05 * k
        u = plynnie(t, .15 + z, 1.75 + z)
        a[k] = KA0[k] * (u if u < .5 else u - 1)      # rozpędza się jako drewno, dojeżdża jako zdjęcie
        p1[k] = plynnie(t, .75 + z, 1.15 + z)
        z2 = .055 * (NR - 1 - k)
        v = plynnie(t, 2.65 + z2, 4.5 + z2)
        a[k] += -KA0[k] * .52 * (v if v < .5 else v - 1)
        p2[k] = plynnie(t, 3.35 + z2, 3.85 + z2)
    return a.astype('float32'), p1.astype('float32'), p2.astype('float32')


def obrot(a_, mx, my, zap):
    return cv2.remap(a_, mx + zap, my + zap, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def klatka(t, i):
    a, p1, p2 = katy(t)
    ruszaja = np.abs(a).max() > .01
    zo = 1.05 + .010 * t
    if ruszaja:
        A = np.radians(a)[IX]
        c, s = np.cos(A) / zo, np.sin(A) / zo
        mx, my = CX + dx * c + dy * s, CY - dx * s + dy * c
    else:
        mx, my = CX + dx / zo, CY + dy / zo
    P1, P2 = p1[IX][..., None], p2[IX][..., None]
    ob = 0
    if p1.min() < 1:
        c, s = (mx - CX) * zo + CX, (my - CY) * zo + CY
        ob = ob + obrot(WOOD, c, s, 0) * (1 - P1)
    if p1.max() > 0 and p2.min() < 1:
        ob = ob + obrot(KA[0], mx, my, ZAP) * P1 * (1 - P2)
    if p2.max() > 0:
        ob = ob + obrot(KA[1], mx, my, ZAP) * P2
    # szczeliny między pierścieniami: cień i jasna krawędź, tylko w ruchu
    g = np.clip(np.abs(a) / 6, 0, 1)
    G = np.maximum(g[IX], np.maximum(g[np.clip(IX - 1, 0, NR - 1)], g[np.clip(IX + 1, 0, NR - 1)]))
    ob = ob * (1 - .62 * G * np.exp(-KR / 7))[..., None]
    ob = ob + (G * np.clip(2.2 - KR, 0, 1) * .55)[..., None] * np.array([.95, .80, .52], 'float32')
    ob = Z.rys(ob, t, 4.75)
    return wyj(PY.rys((ob * WIN).astype('float32'), t, plynnie(t, 4, 6)), i)


PY = Pyl(80, 91, (1., .95, .75), .08, 16, -8)


def tlo_(t, i):
    ob = ruch(KA[1], 1.07 + .012 * math.sin(t * 1.0472), 24 * math.sin(t * 1.0472), 0)
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


start('91-sloje', klatka, SEK, 7.4, tlo_, 'zniwa-chmury')
