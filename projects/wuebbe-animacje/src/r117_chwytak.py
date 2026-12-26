"""117 Chwytak: chwytak harwestera podnosi kłodę i obraca ją czółem do obiektywu;
na przełomie, w słojach, widać logo.
Zdjęcie: ../zdjecia/volvo.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 14.0
T0 = 11.4
P = plakat('volvo')
P = np.clip(P, 0, 1) ** 1.06 * np.array([1.02, 1.00, .96], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .50, 78)
WIN = winietaf(.48)
KR = Logo(1200, W / 2, H / 2).cz('wszystko')
KORA = np.array([.055, .032, .018], 'float32')
DREW = np.array([.34, .24, .13], 'float32')
DREW2 = np.array([.50, .38, .22], 'float32')

CX, CY = 540., 900.                    # środek czoła kłody
YY, XX = np.mgrid[0:H, 0:W].astype('float32')


def kolo(cx, cy, r, kat):
    return np.array([[int(cx + r * math.cos(math.radians(kat + 60 * k))),
                      int(cy + r * math.sin(math.radians(kat + 60 * k)))] for k in range(6)], 'int32')


def kloda(ob, t):
    """Kłoda w chwycie: odcinek walca, który obraca się czółem do kamery."""
    podn = plynnie(t, 3.2, 7.0)                 # podnoszenie
    obrot = plynnie(t, 6.6, 10.6)               # obrót czółem do obiektywu
    if t < 1.2:
        return ob
    r = 58 + 152 * obrot                        # promień czoła rośnie w miarę obrotu
    ang = math.radians(38 + 52 * obrot)         # kierunek osi kłody na ekranie
    dl = 1500 * (1 - .84 * obrot)
    cy = CY + 240 * (1 - podn)
    cx = CX + 40 * (1 - obrot)
    eg = np.array([[cx + r * math.cos(a), cy + r * math.sin(a)] for a in np.linspace(0, math.tau, 40)])
    body = np.array([eg[0], eg[10], eg[10] + np.array([dl * math.cos(ang), dl * math.sin(ang)]),
                     eg[0] + np.array([dl * math.cos(ang), dl * math.sin(ang)])], 'int32')
    m = np.zeros((H, W), 'float32')
    cv2.fillPoly(m, [body.astype('int32')], 1., cv2.LINE_AA)
    al = np.clip(m, 0, 1)[..., None]
    # kora na boku: ciemna, z jaśniejszym górnym brzegiem
    # cieniowanie walca: jasny środek, ciemne boki (odległość od osi kłody)
    dp = np.abs(-(XX - cx) * math.sin(ang) + (YY - cy) * math.cos(ang))
    wal = np.clip(1 - (dp / max(r, 1)) ** 2, 0, 1)[..., None]
    sloje = (.93 + .05 * np.sin(dp * .55 + t * .4) + .025 * np.sin(dp * 1.9 - t * .7)).astype('float32')[..., None]
    ob = ob * (1 - al) + (KORA * (.30 + 3.4 * wal ** 1.4) * sloje) * al
    me = np.zeros((H, W), 'float32')
    cv2.fillPoly(me, [eg.astype('int32')], 1., cv2.LINE_AA)
    ae = np.clip(me, 0, 1)[..., None]
    d = np.hypot(XX - cx, YY - cy)
    # czoło: ciepłe drewno z promienistym cieniem ku brzegowi
    fr = np.clip(1 - .58 * (d / max(r, 1)) ** 1.7, .30, 1)[..., None]
    czo = np.array([.56, .41, .24], 'float32')[None, None, :] * fr * (.78 + .34 * wal)
    ob = ob * (1 - ae) + czo * ae
    # kora na obwodzie czoła
    mm = np.zeros((H, W), 'float32')
    cv2.circle(mm, (int(cx), int(cy)), int(r), 1., -1, cv2.LINE_AA)
    cv2.circle(mm, (int(cx), int(cy)), int(r * .90), 0., -1, cv2.LINE_AA)
    ak = np.clip(mm, 0, 1)[..., None] * ae
    ob = ob * (1 - ak) + (KORA * 2.2 + np.array([.03, .02, .01], 'float32')) * ak
    # słoje
    for k in range(1, 7):
        rr = r * .90 * (k / 7.2)
        cv2.circle(ob, (int(cx), int(cy)), int(rr), tuple(float(x) for x in np.array([.30, .20, .11], 'float32')), 2, cv2.LINE_AA)
    # logo w słojach (pojawia się pod koniec obrotu)
    q = plynnie(t, 9.2, 10.9)
    if q > .002:
        sc = 2 * r * .72 / W
        M = np.float32([[sc, 0, cx - W * sc / 2], [0, sc, cy - H * sc / 2]])
        qq = cv2.warpAffine(KR, M, (W, H)) * ae * q
        ob = naloz(ob, qq, .95)
    return ob


def szczeki(ob, t):
    """Dwie szczęki chwytaka: zjeżdżają, zaciskają się na kłodzie, potem puszczają."""
    if t < .4 or t > 8.4:
        return ob
    zej = plynnie(t, .4, 2.6)
    zac = plynnie(t, 2.6, 4.0) - plynnie(t, 7.2, 8.2)
    szer = 430 - 210 * zac
    dy = (1 - zej) * -700 + 30 * zac
    m = np.zeros((H, W), 'float32')
    cy = CY + 240 * (1 - plynnie(t, 3.2, 7.0)) + dy
    for s in (-1, 1):
        x = CX + s * szer
        pts = np.array([[(x - s * 34, cy - 330), (x + s * 46, cy - 268), (x + s * 54, cy - 40),
                         (x + s * 12, cy + 96), (x - s * 44, cy + 66), (x - s * 66, cy - 260)]], 'int32')
        cv2.fillPoly(m, pts, 1., cv2.LINE_AA)
    al = np.clip(m, 0, 1)[..., None]
    sw = np.clip(1 - (YY - cy + 320) / 620., 0, 1)[..., None]
    ob = ob * (1 - al) + (np.array([.075, .080, .095], 'float32') * (.55 + 2.2 * sw)) * al
    # jasne krawędzie szczęk
    for s_ in (-1, 1):
        x = CX + s_ * szer
        cv2.line(ob, (int(x - s_ * 68), int(cy - 244)), (int(x - s_ * 26), int(cy + 84)), (0.26, 0.28, 0.32), 6, cv2.LINE_AA)
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.03 + .06 * u, -14 + 28 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 980).astype('float32')
    if znak:
        ob = kloda(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('117-chwytak', klatka, SEK, SEK - .5, tlo_, 'volvo-kloda')
