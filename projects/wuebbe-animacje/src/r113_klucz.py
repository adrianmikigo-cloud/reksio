"""113 Klucz: klucz nasadowy z logo odkręca śrubę na maszynie; śruba odlatuje,
a w otworze odsłania się nocna praca. Na końcu w kadrze staje logo.
Zdjęcia: ../zdjecia/sennebogen.jpg i ../zdjecia/noc.jpg (strona firmy, powiększone 4x)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 14.0
T0 = 11.4
P = plakat('sennebogen')
P = np.clip(P, 0, 1) ** 1.02 * np.array([1.02, 1.00, .97], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10
N = plakat('noc')
N = np.clip(N, 0, 1) ** .96 * np.array([1.10, 1.03, .92], 'float32')

L = Logo(800, 540, 500)
Z = Znak(L, .50, 78)
WIN = winietaf(.48)
KR = Logo(1300, W / 2, H / 2).cz('wszystko')

NX, NY = 690., 1010.
MET = np.array([.155, .165, .185], 'float32')
MET2 = np.array([.045, .048, .055], 'float32')
YY, XX = np.mgrid[0:H, 0:W].astype('float32')


def heks(cx, cy, r, kat):
    return np.array([[int(cx + r * math.cos(math.radians(kat + 60 * k))),
                      int(cy + r * math.sin(math.radians(kat + 60 * k)))] for k in range(6)], 'int32')


def nakretka(ob, t):
    """Śruba: widać ją dopiero, gdy wykręcona wylatuje z gniazda w kamerę."""
    lot = plynnie(t, 8.7, 9.9)
    if lot <= .002:
        return ob
    kat = -1500 * lot * lot
    sk = 1. + 1.05 * lot * lot
    cx = NX + 230 * lot ** 1.4
    cy = NY + 700 * lot ** 1.7
    r = 96 * sk
    m = np.zeros((H, W), 'float32')
    cv2.fillPoly(m, [heks(cx, cy, r, kat)], 1., cv2.LINE_AA)
    al = np.clip(m, 0, 1)[..., None] * (1 - .85 * plynnie(t, 9.3, 9.95))
    sw = np.clip(1 - (YY - (cy - r)) / (2.4 * r), 0, 1)[..., None]
    ob = ob * (1 - al) + MET * (.55 + 1.5 * sw) * al
    cv2.polylines(ob, [heks(cx, cy, r, kat)], True, tuple(float(x) for x in MET * 2.6), max(2, int(5 * sk * .6)), cv2.LINE_AA)
    if lot > .30:                                   # rozmycie ruchu przy wylocie
        v = (lot - .30) / .70
        ob = ob * (1 - v * .5) + cv2.GaussianBlur(ob, (0, 0), 16 * v) * v * .5
    return ob


def klucz(ob, t):
    """Klucz nasadowy: ciemna nasadka z gniazdem i rączka; obraca śrubę trzy razy."""
    if t > 9.4:
        return ob
    wej = plynnie(t, 0., 1.8)
    wyj = 1 - plynnie(t, 8.6, 9.4)
    if wej <= .01:
        return ob
    u = plynnie(t, .8, 8.7)
    kat = -u * 3 * 120.
    cx, cy = NX, NY
    dx, dy = (1 - wej) * 660, (1 - wej) * 320 + (1 - wyj) * 900
    m = np.zeros((H, W), 'float32')
    r = 118.
    cv2.circle(m, (int(cx + dx), int(cy + dy)), int(r), 1., -1, cv2.LINE_AA)
    for k in range(12):
        a = math.radians(kat + 30 * k)
        cv2.circle(m, (int(cx + dx + (r + 6) * math.cos(a)), int(cy + dy + (r + 6) * math.sin(a))), 21, 1., -1, cv2.LINE_AA)
    a = math.radians(kat + 22.)
    cv2.line(m, (int(cx + dx + r * math.cos(a)), int(cy + dy + r * math.sin(a))),
             (int(cx + dx + 1600 * math.cos(a)), int(cy + dy + 1600 * math.sin(a))), 1., 74, cv2.LINE_AA)
    al = np.clip(m, 0, 1)[..., None] * .97
    sw = np.clip(1 - (YY - (cy + dy - 220)) / 760., 0, 1)[..., None]
    ob = ob * (1 - al) + MET * (.70 + 1.9 * sw) * al
    # krawędź nasadki: jasny pierścień
    cv2.circle(ob, (int(cx + dx), int(cy + dy)), int(r), tuple(float(x) for x in MET * 3.2), 5, cv2.LINE_AA)
    # gniazdo: ciemny sześciokąt w środku, w nim śruba
    gn = heks(cx + dx, cy + dy, r * .62, kat + 15)
    cv2.fillPoly(ob, [gn], (0.012, 0.013, 0.015), cv2.LINE_AA)
    cv2.polylines(ob, [gn], True, tuple(float(x) for x in MET * 1.8), 3, cv2.LINE_AA)
    return ob


def dziura(ob, t):
    """W miejscu śruby otwiera się okrągły otwór na nocny kadr, z metalową krawędzią."""
    p = plynnie(t, 8.9, 10.8)
    if p <= .002:
        return ob
    r = 300 * p + 2400 * max(0., p - .55) ** 2.2
    d = np.hypot(XX - NX, YY - NY)
    a = np.clip((r - d) / 3., 0, 1)[..., None]
    ob = ob * (1 - a) + ruch(N, 1.03, 0, 0, NX, NY) * a
    cien = np.clip((d - r + 34) / 34., 0, 1) ** 2
    ob = ob * (1 - (1 - cien)[..., None] * a * .45)                  # wewnętrzny cień
    kr = .5 * np.clip((700 - r) / 260., 0, 1)
    ob = ob - (np.exp(-((d - r) / 9.) ** 2) * .45 * kr)[..., None]   # ciemna krawędź
    ob = ob + (np.exp(-((d - r - 4) / 2.2) ** 2) * .40 * kr)[..., None] * np.array([.72, .78, .86], 'float32')
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.03 + .06 * u, -16 + 32 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 980).astype('float32')
    if znak:
        ob = dziura(ob, t)
        ob = klucz(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('113-klucz', klatka, SEK, SEK - .5, tlo_, 'sennebogen-klucz')
