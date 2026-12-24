"""69 Drift: auto wpada w poślizg, wypala na asfalcie koło, a gdy dym opada, w środku jest namalowane logo."""
from silnik import *
from PIL import Image

SEK = 8.4
ASF = tlo('tlo_asfalt-suchy_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(69)
k, x, y = polozenie(.70, 800)
M = maski(k, x, y)
CX, CYD, RD = 540., 800., 425.                                          # środek i promień toru

# --- auto z góry
AU = np.asarray(Image.open('auto.png').convert('RGBA')).astype('float32') / 255
SA = .45
AU = cv2.resize(np.dstack([lin(AU[..., :3]) * AU[..., 3:], AU[..., 3]]), None, fx=SA, fy=SA, interpolation=cv2.INTER_AREA)
AU = cv2.copyMakeBorder(AU, 8, 8, 8, 8, cv2.BORDER_CONSTANT)
hA, wA = AU.shape[:2]
KOLA = [(-.36 * wA, .30 * hA, 1.), (.36 * wA, .30 * hA, 1.), (-.36 * wA, -.29 * hA, .5), (.36 * wA, -.29 * hA, .5)]

# --- przejazd: prosto z dołu, półtora kółka w poślizgu, zjazd i postój bokiem pod logo
T1, T2, T3 = .60, 3.95, 5.15
F0, F1 = math.radians(24), math.radians(24 - 586)
SLIZ = math.radians(40)


def kolo(t):
    u = (t - T1) / (T2 - T1)
    f = F0 + (F1 - F0) * u
    return np.array([CX + RD * math.cos(f), CYD + RD * math.sin(f)]), f - math.pi / 2


VK = RD * abs(F1 - F0) / (T2 - T1)
P0, D0 = kolo(T1)
P2, D2 = kolo(T2)
KON = np.array([560., 1545.])


def hermit(p0, v0, p1, v1, u):
    return (2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * v0 + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * v1


def auto(t):
    """Środek auta i kąt nosa (kierunek na ekranie, y w dół)."""
    if t < T1:
        d = T1
        p = hermit(np.array([900., 2420.]), np.array([20., -1900.]) * d, P0, np.array([math.cos(D0), math.sin(D0)]) * VK * d, t / d)
        return p, -math.pi / 2 + (D0 - SLIZ + math.pi / 2) * float(prog(.35, 1.0, t / d))
    if t < T2:
        p, d = kolo(t)
        return p, d - SLIZ * (1 + .10 * math.sin(t * 7))
    u = min((t - T2) / (T3 - T2), 1.)
    d = T3 - T2
    p = hermit(P2, np.array([math.cos(D2), math.sin(D2)]) * VK * d * .9, KON, np.array([330., 0]), 1 - (1 - u) ** 1.35)
    pel = round((D2 - SLIZ) / (2 * math.pi)) * 2 * math.pi              # nos kończy w prawo
    s = D2 - SLIZ * (1 + .10 * math.sin(T2 * 7))
    return p, s + (pel - s) * float(1 - (1 - u) ** 2)


def kolo_poz(p, a, q):
    c, s = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
    return p[0] + q[0] * c - q[1] * s, p[1] + q[0] * s + q[1] * c


def slizg(t):
    """Jak mocno koła ślizgają się po asfalcie."""
    return float(prog(.30, .62, t) * (1 - prog(4.75, 5.12, t)))


# --- ślady gumy
GRAN = ASF.mean(2)
GRAN = np.clip((GRAN - cv2.GaussianBlur(GRAN, (0, 0), 6)) * 9 + .5, 0, 1)
SMUGI = szum(691, W, H, 40, 3)


def slady(t, jazda=auto, moc=slizg, t0=0.):
    w = np.ones((H, W), 'float32')
    krok, odc = 1 / 60, .55
    a = t0
    while a < t:
        b = min(a + odc, t)
        im = np.zeros((H, W), 'uint8')
        ts = np.arange(a, b + 1e-6, krok)
        if len(ts) and ts[-1] < b:
            ts = np.append(ts, b)
        poz = [jazda(s) for s in ts]
        for kx, ky, m in KOLA:
            q = [kolo_poz(p, f, (kx, ky)) for p, f in poz]
            for i in range(len(q) - 1):
                g = moc(ts[i]) * m
                if g > .02:
                    A, B = [(int(v[0] * 16), int(v[1] * 16)) for v in (q[i], q[i + 1])]
                    L = np.zeros(0)
                    cv2.line(im, A, B, int(200 * g), 17, cv2.LINE_AA, 4)
        m = cv2.GaussianBlur(im, (0, 0), 1.6).astype('float32') / 255
        w *= 1 - m * (.50 + .42 * GRAN) * (.6 + .6 * SMUGI)
        a = b
    return w[..., None]


# --- dym: kłęby wylatują spod tylnych kół, rosną, skręcają do środka i rzedną
KL = []
for i in range(14):
    s = szum(700 + i, 128, 128, 44, 4)
    g = np.hypot(*(np.mgrid[0:128, 0:128] - 63.5)) / 63.5
    KL.append((np.clip(1 - g ** 1.7, 0, 1) ** 1.3 * np.clip(s * 1.9 - .35, 0, 1.4)).astype('float32'))
CO = 1 / 96                                                             # co ile sekund nowy kłąb
NQ = 2048
Q = r.random((NQ, 8))
DS = 3
TUR = szum(720, 700, 1000, 150, 4)


def dym(t, jazda=auto, moc=slizg, t0=0., okres=None, zycie=3.1):
    D = np.zeros((H // DS, W // DS), 'float32')
    i0, i1 = int(max(t0, t - zycie) / CO), int(t / CO)
    for i in range(i0, i1 + 1):
        s = i * CO
        g = moc(s)
        w = t - s
        if g < .05 or w < 0:
            continue
        q = Q[(i % int(round(okres / CO))) if okres else i % NQ]
        L = zycie * (.55 + .45 * q[0])
        if w > L:
            continue
        p, f = jazda(s)
        X, Y = kolo_poz(p, f, KOLA[i % 2])
        dx, dy = CX - X, CYD - Y
        dl = math.hypot(dx, dy) + 1
        v = (60 + 470 * q[1] ** 1.2)
        h = 1 - math.exp(-w * 1.5)
        X += (dx / dl * v + (q[2] - .5) * 190) * h / 1.5 * 1.25 + 14 * math.sin(w * 2 + q[3] * 9)
        Y += (dy / dl * v + (q[4] - .5) * 190) * h / 1.5 * 1.25 - 26 * w
        R = (26 + 190 * (1 - math.exp(-w * 1.15))) * (.75 + .5 * q[5])
        al = g * (1 - (w / L)) ** 1.25 * min(w / .05, 1) * 1.15 / (1 + w * .55)
        n = int(2 * R / DS) | 1
        K = cv2.resize(KL[int(q[6] * 14)], (n, n), interpolation=cv2.INTER_LINEAR)
        if q[7] > .5:
            K = K[:, ::-1]
        a, b = int(X / DS) - n // 2, int(Y / DS) - n // 2
        x0, y0, x1, y1 = max(a, 0), max(b, 0), min(a + n, D.shape[1]), min(b + n, D.shape[0])
        if x1 > x0 and y1 > y0:
            D[y0:y1, x0:x1] += K[y0 - b:y1 - b, x0 - a:x1 - a] * al
    return D


# --- farba na asfalcie
otok = cv2.dilate(M['ALL'], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
otok = cv2.GaussianBlur(np.maximum(otok, M['tarcza']), (0, 0), 1.2)
STARTA = np.clip(1.10 - .40 * prog(.62, .95, 1 - GRAN) - .16 * prog(.66, .80, szum(730, W, H, 90, 5)), 0, 1)
FAKT = .72 + .56 * GRAN
FA = np.zeros((H, W, 3), 'float32') + np.float32([.012, .012, .014])
FA = FA * (1 - M['BIA'][..., None]) + np.float32([.88, .87, .84]) * M['BIA'][..., None]
FA = FA * (1 - M['CZE'][..., None]) + np.float32([.80, .017, .021]) * M['CZE'][..., None]
FB = np.maximum(M['BIA'], M['CZE'])
KF = (np.maximum(otok * .90, FB) * np.where(FB > .5, STARTA, STARTA * .5 + .5))[..., None]
FA = FA * FAKT[..., None]

LX, LY = xx[1::4, 1::4], yy[1::4, 1::4]


def swiatla(p, a, moc=1.):
    """Reflektory z przodu i czerwone światła z tyłu, w ćwiartce rozdzielczości."""
    nx, ny = math.cos(a), math.sin(a)
    prz, tyl = np.zeros_like(LX), np.zeros_like(LX)
    for b in (-.34, .34):
        ox, oy = p[0] + nx * hA * .44 - ny * b * wA, p[1] + ny * hA * .44 + nx * b * wA
        dx, dy = LX - ox, LY - oy
        wzd, pop = dx * nx + dy * ny, -dx * ny + dy * nx
        prz += np.exp(-(pop / (26 + .24 * np.maximum(wzd, 0))) ** 2) * prog(-6, 60, wzd) * np.exp(-np.maximum(wzd, 0) / 420)
        ox, oy = p[0] - nx * hA * .46 - ny * b * wA, p[1] - ny * hA * .46 + nx * b * wA
        dx, dy = LX - ox, LY - oy
        wzd = -(dx * nx + dy * ny)
        tyl += np.exp(-np.hypot(dx, dy) / 95) * prog(-40, 30, wzd)
    f = lambda q: cv2.resize(q.astype('float32'), (W, H), interpolation=cv2.INTER_LINEAR)
    return f(prz)[..., None] * np.float32([1.0, .95, .84]) * moc, f(tyl)[..., None] * np.float32([1.0, .045, .035])


LAMPA = np.exp(-(((xx - 540) / 640) ** 2 + ((yy - 820) / 780) ** 2) ** 1.2)[..., None]


def scena(t, p, a, W_, D, farba, sw=1., stop=0., ruch=0.):
    prz, tyl = swiatla(p, a, sw)
    amb = np.float32([.60, .62, .70]) * (.24 + 1.0 * LAMPA) * (1 - .12 * farba)
    g = ASF * 1.05
    g = g * W_
    if farba > 0:
        g = g * (1 - KF * farba) + FA * KF * farba * 1.62
    sw_ = amb + prz * 1.9 + tyl * (1.3 + 1.6 * stop)
    b = g * sw_
    # auto z cieniem
    co, si = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
    A = np.float32([[co, -si, p[0] - co * wA / 2 + si * hA / 2], [si, co, p[1] - si * wA / 2 - co * hA / 2]])
    o = cv2.warpAffine(AU, A, (W, H), flags=cv2.INTER_LINEAR)
    ci = cv2.GaussianBlur(cv2.warpAffine(o[..., 3], np.float32([[1, 0, 10], [0, 1, 16]]), (W, H)), (0, 0), 11)[..., None]
    b = b * (1 - .80 * ci)
    kr = o[..., 3:]
    b = b * (1 - kr) + o[..., :3] * (np.float32([1.02, 1.0, 1.05]) * (.42 + .95 * LAMPA))
    # żarówki
    for zn, kol, m in ((1, (1., .95, .85), 2.6 * sw), (-1, (1., .05, .04), 1.3 + 2.0 * stop)):
        pk = np.zeros((H, W, 3), 'float32')
        q = np.array([kolo_poz(p, a, (s * .36 * wA, -zn * .435 * hA)) for s in (-1, 1)])
        punkty(pk, q[:, 0], q[:, 1], np.float32([kol] * 2) * m, np.array([9., 9.]))
        b = b + pk + rozmyj(pk, 16) * 1.6
    # dym oświetlony lampą, reflektorami i na czerwono od tyłu
    if D.max() > .003:
        gl = cv2.GaussianBlur(D, (0, 0), 2.2)
        sx, sy = cv2.Sobel(gl, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(gl, cv2.CV_32F, 0, 1) / 8
        sc = np.clip(.78 + (sx * .5 + sy * .85) * 5.0, .30, 1.35)
        f = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
        al = np.clip(1 - np.exp(-1.45 * np.maximum(f(D), 0)), 0, .985)[..., None]
        ks = f(sc)[..., None] * (np.float32([.66, .67, .72]) * (.30 + .78 * LAMPA) + prz * .75 + tyl * (1.5 + stop))
        b = b * (1 - al) + ks * al
    return b


def klatka(t, i):
    p, a = auto(t)
    stop = float(prog(4.3, 4.8, t) * (1 - .55 * prog(5.6, 6.4, t)))
    b = scena(t, p, a, slady(t), dym(t), float(prog(3.0, 3.8, t)), 1 - .5 * float(prog(5.4, 6.4, t)), stop)
    d = 5 * slizg(t) * (1 - float(prog(3.6, 4.6, t)))
    z = 1.05 - .05 * float(prog(3.4, 5.6, t))
    b = kamera(b, z, d * math.sin(t * 47), d * math.cos(t * 41), 0)
    return ton(b * winieta(.40), 1.35, i, .8)


# samo tło: auto kręci kółka bez końca (okres 3 s, więc film się zapętla)
OK_ = 3.0


def jazda_t(t):
    f = -2 * math.pi * t / OK_
    return np.array([CX + 400 * math.cos(f), 900 + 400 * math.sin(f)]), f - math.pi / 2 - SLIZ


KOLKO = None


def samo(t, i):
    global KOLKO
    if KOLKO is None:
        KOLKO = slady(5.8, jazda_t, lambda s: .9)
    p, a = jazda_t(t)
    b = scena(t, p, a, KOLKO, dym(t + 6, jazda_t, lambda s: .8, 0., OK_), 0)
    return ton(b * winieta(.40), 1.35, i, .8)


start('69-drift', klatka, SEK, 7.8, samo, 'drift')
