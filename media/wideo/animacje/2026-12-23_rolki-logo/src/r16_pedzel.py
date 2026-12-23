"""16 Pędzel: szerokie pociągnięcia czarnej farby na białej ścianie, a na nich logo malowane kolejnymi ruchami."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
sciana = tlo('tlo_tynk-jasny_9x16.jpg')
sciana = sciana * .80
fakt = rozmyj(sciana.mean(-1), 1.2) - rozmyj(sciana.mean(-1), 14)       # nierówności tynku
fakt = np.clip(fakt / (3 * fakt.std()), -1, 1)
r = np.random.default_rng(16)


def pociagniecie(P0, P1, szer, t0, t1, z, luk=0., suche=.55, wach=26):
    """Jeden ruch szerokiego pędzla: krycie 0..1, czas dojścia włosia, grubość farby."""
    P0, P1 = np.array(P0, 'float32'), np.array(P1, 'float32')
    L = float(np.hypot(*(P1 - P0)))
    e = (P1 - P0) / L
    dx, dy = xx - P0[0], yy - P0[1]
    u = dx * e[0] + dy * e[1]
    v = -dx * e[1] + dy * e[0] - luk * 4 * (u / L) * (1 - u / L)
    rr = np.random.default_rng(z)
    # włosie: smugi wzdłuż ruchu; każdy włosek ma własną ilość farby
    wl = np.pad(rr.random((512, 6), dtype='float32'), ((0, 0), (0, 0)))
    wl = cv2.resize(wl, (1800, 512 * 3), interpolation=cv2.INTER_CUBIC)
    wl2 = cv2.resize(rr.random((150, 12), dtype='float32'), (1800, 512 * 3), interpolation=cv2.INTER_CUBIC)
    B = .55 * wl + .45 * wl2
    sm = cv2.remap(B, (u + 200).astype('float32'), ((v / szer + .5) * 1100 + 200).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    pr = cv2.remap(cv2.GaussianBlur(B, (0, 0), 6), np.full_like(u, 40.), ((v / szer + .5) * 1100 + 200).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    b = np.abs(v) / (szer / 2)                                          # 1 = krawędź pędzla
    f = u / L
    far = 1.25 - suche * np.clip(f, 0, 1.2) ** 1.6 - .9 * prog(.80, 1.02, b + .10 * (pr - .5))
    kr = prog(-.02, .10, far - sm * .95 + .16 * fakt)
    kr = kr * prog(-wach * 1.2 * (.3 + pr), 6 - wach * .4 * pr, u) * (1 - prog(L - 130 * pr - 10, L + 60 - 190 * pr, u))
    kr = kr * (b < 1.10)
    T = t0 + (t1 - t0) * (1 - (1 - np.clip(f + .05 * (pr - .5), 0, 1.15) / 1.15) ** .75) * 1.0
    return kr.astype('float32'), T.astype('float32'), sm.astype('float32')


# ---- czarne tło z pięciu ruchów, na przemian z lewej i z prawej
CZ = np.zeros((H, W), 'float32')
TC = np.full((H, W), 99., 'float32')
GR = np.zeros((H, W), 'float32')
RUCHY = [((-60, 470), (1010, 430), 250, .12, .52, 24), ((1130, 660), (60, 640), 270, .50, .90, -20), ((-70, 860), (1040, 850), 280, .86, 1.26, 18), ((1140, 1060), (40, 1085), 270, 1.22, 1.62, -16), ((-50, 1262), (960, 1280), 215, 1.56, 1.96, 20)]
for j, (a, b, sz, t0, t1, lu) in enumerate(RUCHY):
    q, T, s = pociagniecie(a, b, sz, t0, t1, 160 + j, lu, .50 if j < 4 else .72)
    TC = np.where(q > .04, np.where(CZ > .5, np.minimum(TC, T), T), TC)
    CZ = np.maximum(CZ, q)
    GR = np.where(q > .3, s, GR)
# rozpryski i kropki
KROP = []
for (a, b, sz, t0, t1, lu) in RUCHY:
    for _ in range(26):
        kx = b[0] + np.sign(b[0] - a[0]) * r.gamma(1.4, 45) - np.sign(b[0] - a[0]) * 90
        KROP.append((kx, b[1] + r.normal(0, sz * .42), r.gamma(1.3, 3.1) + 1, t1 + r.uniform(-.05, .05), 0))
for _ in range(34):
    KROP.append((r.uniform(60, 1020), r.choice([r.uniform(250, 350), r.uniform(1380, 1560)]), r.gamma(1.2, 2.6) + 1, r.uniform(.4, 1.9), 0))
for _ in range(46):                                                     # czerwone krople z malowania ringu i napisu
    KROP.append((r.uniform(90, 990), r.normal(1030, 190), r.gamma(1.2, 2.4) + .8, r.uniform(2.5, 3.9), 1))
#            zacieki: x, y początku, długość, start, czerwony
ZAC = [(212, 1330, 190, 2.0, 0), (468, 1372, 120, 2.15, 0), (741, 1365, 240, 1.95, 0), (858, 1350, 90, 2.3, 0), (188, 1096, 150, 3.7, 1), (874, 1092, 96, 3.8, 1)]

# ---- logo: maski części i ruchy pędzla, które je odkrywają
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
lit = M['reksio']
ram = np.clip(M['obwodka'] - M['tarcza'], 0, 1) * (1 - lit)
Yf = lambda v: y + v * k
_wolne = rozmyj(np.maximum.reduce([M['fight-team'], M['tarcza'], M['reksio']]), 12)      # czerwone krople omijają pięści i podpis
KROP = [q for q in KROP if not q[4] or _wolne[int(np.clip(q[1], 0, H - 1)), int(np.clip(q[0], 0, W - 1))] < .02]
Xf = lambda v: x + v * k


def odslon(ruchy, z):
    Q, T = np.zeros((H, W), 'float32'), np.full((H, W), 99., 'float32')
    S = np.zeros((H, W), 'float32')
    for j, (a, b, sz, t0, t1) in enumerate(ruchy):
        q, tt, s = pociagniecie(a, b, sz, t0, t1, z + j, 0, .10)
        q = np.maximum(q, (np.abs((yy - (a[1] + b[1]) / 2)) < sz * .52) * .0)
        T = np.minimum(T, np.where(q > .02, tt, 99))
        S = np.where(q > .3, s, S)
        Q = np.maximum(Q, q)
    return T, S


xL, xP, yG, yD = Xf(190), Xf(990), Yf(60), Yf(880)
WAR = [  # maska, kolor, ruchy
    (ram, (.93, .92, .90), [((540, yG - 40), (Xf(250), yD), 420, 2.05, 2.75), ((540, yG - 40), (Xf(930), yD), 420, 2.30, 3.00)]),
    (M['ring'] * (1 - M['obwodka']), (.70, .021, .021), [((xL - 60, Yf(400)), (xP + 90, Yf(380)), 330, 2.75, 3.20)]),
    (lit, (.72, .022, .022), [((xL - 60, Yf(675)), (xP + 90, Yf(675)), 300, 3.10, 3.62)]),
    (M['piesci-biale'] * (1 - lit), (.93, .92, .90), [((xL + 60, Yf(300)), (xP - 60, Yf(330)), 380, 3.50, 3.90)]),
    (M['piesci-czerwone'] * (1 - lit), (.70, .021, .021), [((xP - 60, Yf(400)), (xL + 60, Yf(420)), 420, 3.72, 4.12)]),
    (M['fight-team'], (.93, .92, .90), [((xL, Yf(930)), (xP + 60, Yf(930)), 190, 4.00, 4.42)]),
]
W2 = []
for j, (m, c, ru) in enumerate(WAR):
    T, S = odslon(ru, 300 + 10 * j)
    konc = max(q[4] for q in ru)
    T = np.where(m > 0, np.minimum(T, konc + .15 + .25 * S), T)          # nic nie zostaje niedomalowane
    # farba lekko podsycha na krawędziach i nie kryje każdej dziurki tynku
    kryc = m * (1 - .16 * prog(.62, 1.0, S)) * (1 - .30 * prog(.55, 1., -fakt))
    W2.append((kryc, np.array(c, 'float32'), T, S, np.clip(odl(m), 0, 12) / 12))
relief = np.dstack(np.gradient(rozmyj(GR, 1.0)))[..., ::-1]
HAL = rozmyj(CZ, 18)


def klatka(t, i):
    def jest(T):
        return prog(0, .05, t - T)
    a = CZ * jest(TC)
    mokro = np.exp(-np.maximum(t - TC, 0) / 1.5)                        # świeża farba błyszczy i matowieje
    ob = sciana.copy()
    bl = np.clip(relief[..., 0] * 9 - relief[..., 1] * 13 + .30 * fakt, 0, 2)
    far = np.array([.0085, .0085, .010], 'float32') + (.020 * (GR - .3) * (GR > 0))[..., None] + (bl * (.018 + .16 * mokro))[..., None]
    war = np.zeros((H, W), 'uint8')
    warc = np.zeros((H, W), 'uint8')
    for (cx, cy, R, t0, cz) in KROP:
        q = t - t0
        if q > 0:
            s = min(q / .06, 1)
            cv2.ellipse(warc if cz else war, (int(cx * 16), int(cy * 16)), (int(R * s * 16), int(R * s * (1 + .15 * math.sin(cx)) * 16)), cx, 0, 360, 255, -1, cv2.LINE_AA, 4)
    for (cx, cy, dl, t0, cz) in ZAC:
        q = t - t0
        if q > 0:
            d = dl * (1 - math.exp(-q / 1.3))
            n = warc if cz else war
            cv2.line(n, (int(cx * 16), int((cy - (16 if cz else 60)) * 16)), (int(cx * 16), int((cy + d) * 16)), 255, 7 if cz else 9, cv2.LINE_AA, 4)
            cv2.circle(n, (int(cx * 16), int((cy + d) * 16)), int((6.5 if cz else 8) * 16), 255, -1, cv2.LINE_AA, 4)
    kc = np.maximum(a, war.astype('float32') / 255)[..., None]
    ob = ob * (1 - .10 * (HAL * jest(TC))[..., None]) * (1 - kc) + np.maximum(far, .004) * kc
    wc = (warc.astype('float32') / 255)[..., None]
    zs = np.array([.60, .018, .018], 'float32')
    ob = ob * (1 - wc) + zs * wc
    for m, c, T, S, gr in W2:
        j = (m * jest(T))[..., None]
        if j.max() <= 0:
            continue
        mk = np.exp(-np.maximum(t - T, 0) / 1.1)
        kol = c * (.86 + .22 * S + .06 * fakt)[..., None] + (np.clip(.9 * bl, 0, 1) * .10 * mk + (1 - gr) * .06 * mk)[..., None]
        ob = ob * (1 - j) + kol * j
    # światło z okna przesuwa się po ścianie
    sw = .93 + .16 * np.exp(-(((xx - 260 - 90 * t) * .8 + (yy - 500) * .5) / 520) ** 2)
    ob = ob * sw[..., None] * WIN
    wst = 0.
    for (_, _, _, t0, t1, _) in RUCHY:
        q = t - t1
        if q > 0:
            wst += 5 * math.exp(-q / .07) * math.sin(70 * q)
    ob = kamera(ob, 1.10 - .055 * wyjscie(t, 0, 5.0) - .02 * t / SEK, wst, 0)
    return ton(ob, 1.35, i)


WIN = winieta(.35)

if __name__ == '__main__':
    film('16-pedzel', klatka, SEK, 6.4)
