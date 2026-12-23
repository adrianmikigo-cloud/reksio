"""04 Burza: pioruny na chwilę pokazują zarys, trzeci uderza w tarczę i zapala kolory."""
from silnik import *

SEK = 6.5
k, x, y = polozenie()
niebo = tlo('tlo_burza_9x16.jpg')
ZIEMIA = 1655
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
gora = 1 - prog(ZIEMIA - 60, ZIEMIA, yy)
WYS = np.clip((ZIEMIA - 60 - yy) / 1500, 0, 1)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
caly = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)[1][..., 0]     # bez drobnej faktury, żeby rant był gładki
dz = odl(caly)
RANT = np.exp(-(dz / 3.2) ** 2)
AURA = rozmyj((caly > .5).astype('float32'), 26) * (1 - caly)


def piorun(ziarno, p, q, rozrzut=.20, galezie=9):
    """Łamana z podziału odcinka na pół + odgałęzienia. Zwraca rdzeń i poświaty."""
    r = np.random.default_rng(ziarno)

    def lam(a, b, s, poz):
        P = [np.array(a, float), np.array(b, float)]
        for _ in range(poz):
            N_ = [P[0]]
            for u, v in zip(P, P[1:]):
                d = v - u
                n = np.array([-d[1], d[0]])
                N_ += [(u + v) / 2 + n * r.normal(0, s) + d * r.uniform(-.08, .08), v]
            P = N_
        return np.array(P)

    im = np.zeros((H, W), 'float32')
    gl = lam(p, q, rozrzut, 8)

    def rys(P, g, moc):
        t = np.zeros((H, W), 'uint8')
        cv2.polylines(t, [np.round(P * 16).astype('int32')], False, 255, g, cv2.LINE_AA, 4)
        np.maximum(im, t.astype('float32') / 255 * moc, out=im)

    rys(gl, 5, 1.)
    dl = np.hypot(*(np.array(q) - p))
    for _ in range(galezie):
        i = r.integers(20, len(gl) - 40)
        kier = gl[min(i + 24, len(gl) - 1)] - gl[i]
        a = math.atan2(kier[1], kier[0]) + r.choice([-1, 1]) * r.uniform(.35, .95)
        L = dl * r.uniform(.10, .34)
        b = lam(gl[i], gl[i] + L * np.array([math.cos(a), math.sin(a)]), rozrzut * 1.1, 6)
        rys(b, 2, .55)
        if r.random() < .6:
            j = r.integers(10, len(b) - 12)
            a2 = a + r.choice([-1, 1]) * r.uniform(.4, .9)
            rys(lam(b[j], b[j] + L * .45 * np.array([math.cos(a2), math.sin(a2)]), rozrzut, 5), 1, .4)
    return im, rozmyj(im, 7) * 2.2 + rozmyj(im, 28) * 3.4, rozmyj(im, 120) * 9 + .03


# (sekunda, siła, czy przed logo, piorun)
B = [(.18, 1.0, piorun(5, (150, -20), (60, 1650))), (1.45, .95, piorun(16, (985, -20), (930, 1650))),
     (2.75, 1.7, piorun(23, (640, -20), (540, y + 44 * k), .15, 12)), (4.75, .45, piorun(31, (1010, -20), (880, 1500), .2, 6))]
FAKT = np.clip(niebo.mean(-1) / (rozmyj(niebo.mean(-1), 60) + 1e-3), .4, 2.2)
BL = np.array([.70, .80, 1.], 'float32')

# deszcz: kafelkowane smugi w dwóch warstwach
def deszcz(ziarno, ile, dl, gr):
    r = np.random.default_rng(ziarno)
    t = np.zeros((H, W), 'uint8')
    for _ in range(ile):
        a, b, l, j = r.uniform(0, W), r.uniform(0, H), dl * r.uniform(.6, 1.3), int(r.uniform(60, 255))
        for ox in (0, -W):
            for oy in (0, -H):
                cv2.line(t, (int((a + ox) * 8), int((b + oy) * 8)), (int((a + ox - .10 * l) * 8), int((b + oy + l) * 8)), j, gr, cv2.LINE_AA, 3)
    return t.astype('float32') / 255


D1, D2 = deszcz(1, 700, 46, 1), deszcz(2, 150, 110, 1)
D2 = cv2.GaussianBlur(D2, (0, 0), .8)
# wyładowania pełzające po rancie tarczy
luk = szum(9, W, H, 60, 3)
T0 = 2.75


def klatka(t, i):
    dx = 20 * (t - 3) * WYS
    ob = cv2.remap(niebo, xx - dx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = cv2.remap(FAKT, xx - dx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    pel = 1 + .12 * math.sin(.8 * t)
    L = np.zeros((H, W), 'float32')
    sw = 0.
    pior = np.zeros((H, W), 'float32')
    for t0, si, (rdz, gl, szer) in B:
        e = gasnie(t, t0, .13) + .45 * gasnie(t, t0 + .24, .22, .06)      # błysk i jedno słabsze powtórzenie
        if e < .004:
            continue
        e *= si
        L += e * szer * (.35 + .9 * f)
        kreska = gasnie(t, t0, .10) + .35 * gasnie(t, t0 + .24, .10, .05)
        pior += si * kreska * (5. * rdz + gl)
        sw += e
    ob = ob * (.62 * pel) + (L * (.16 + .84 * gora))[..., None] * BL * (.30 + ob * 9)
    ob += pior[..., None] * BL
    # logo: najpierw ciemny kształt, który łapie błyski, po uderzeniu pełne kolory
    v = float(prog(T0, T0 + .10, t))
    zar = gasnie(t, T0, .38)
    bl = min(sw, 1.6)
    jas = (.003 + .05 * bl) * (1 - v) + v
    zn = kol * jas * (1 + 1.8 * zar) + kr * zar * np.array([.045, .055, .085], 'float32')
    rant = RANT * (.028 + 1.25 * bl) * (1 - v) + RANT * v * (2.6 * gasnie(t, T0, .55))
    ob = ob * (1 - kr) * 1. + zn + rant[..., None] * BL
    if v > 0:
        a = np.abs(plyn(luk, 90 * math.sin(7 * t), 260 * t) - .5)
        il = np.exp(-(a / .020) ** 2) * np.exp(-(dz / 15) ** 2) * (2.4 * gasnie(t, T0, .75) + .5 * gasnie(t, 4.75, .5))
        ob += (il + .35 * rozmyj(il, 8) * 3)[..., None] * BL
        ob += (AURA * (.9 * gasnie(t, T0, .6) + .10 + .03 * math.sin(3 * t)))[..., None] * np.array([.55, .66, 1.], 'float32')
    d = plyn(D1, 0 + 130 * t, -1500 * t) * .10 + plyn(D2, 300 * t, -2900 * t) * .16
    ob += (d * (.32 + 1.6 * min(sw, 1.3)))[..., None] * BL * (1 - .55 * kr * v)
    wst = 13 * gasnie(t, T0, .16)
    ob = kamera(ob, 1.02 + .03 * t / SEK + .018 * gasnie(t, T0, .3), wst * math.sin(71 * t), wst * math.cos(57 * t))
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('04-burza', klatka, SEK, 6.2)
