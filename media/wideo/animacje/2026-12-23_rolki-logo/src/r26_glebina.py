"""26 Głębina: czarna toń, meduzy świecą, ławica ryb wpływa w kadr i układa się w logo."""
from silnik import *

SEK = 8.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)
M = maski(k, x, y)
woda = tlo('tlo_glebina_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(26)

# ---- ryby: każda ma swoje miejsce w logo
JAS = np.maximum(np.maximum(M['obwodka'] * (1 - M['tarcza']), M['fight-team']), M['piesci-biale']) * (1 - M['reksio'])
CZE = np.maximum(np.maximum(M['ring'] * (1 - M['obwodka']), M['reksio']), M['piesci-czerwone'] * (1 - M['reksio']))
nj, nc = int(JAS.sum() / 27), int(CZE.sum() / 25)
CELE, BAR = [], []
for m, n, b in ((JAS, nj, 0), (CZE, nc, 1)):
    ys, xs = np.nonzero(m > .6)
    g = r.permutation(len(ys))
    zaj = np.zeros((H // 4 + 1, W // 4 + 1), 'uint8')
    w = []
    for q in g:                                    # rozrzedzenie: jedna ryba na kratkę 4x4
        a, c = ys[q] // 4, xs[q] // 4
        if zaj[a, c] < 1:
            zaj[a, c] = 1
            w.append(q)
        if len(w) >= n:
            break
    CELE.append(np.c_[xs[w], ys[w]].astype(float))
    BAR.append(np.full(len(w), b))
CEL, BAR = np.concatenate(CELE), np.concatenate(BAR)
N = len(CEL)
FZ, WL, LOS = r.uniform(0, 6.28, N), r.gamma(3, .33, N) + .5, r.normal(0, 1, (N, 3))
# ławica: miejsce ryby w tunelu wokół drogi przewodnika
OPO = r.beta(1.6, 1.8, N) * 1.55
KTR, RTR = r.uniform(0, 6.28, N), np.sqrt(r.random(N))


def przewodnik(u):
    """Droga ławicy: z głębi po prawej, łuk przed kamerą, spirala wokół środka."""
    u = np.asarray(u, float)
    kx = 540 + 720 * np.cos(1.55 * u + .35) * (1 - .22 * u)
    ky = 850 + 560 * np.sin(1.18 * u - 1.55) + 60 * np.sin(3 * u)
    kz = .35 + .75 * np.exp(-((u - 1.75) / .95) ** 2)
    return kx, ky, kz


def lawica(t):
    u = t * 1.05 - OPO + .35
    kx, ky, kz = przewodnik(u)
    a = KTR + 1.9 * t + .8 * u
    pr_ = (105 + 75 * np.sin(2.2 * u + 1)) * RTR * kz * 1.7
    return np.c_[kx + pr_ * np.cos(a) * 1.25 + 9 * np.sin(5 * t + FZ), ky + pr_ * np.sin(a) * .8 + 7 * np.cos(4 * t + FZ)], kz


KOLEJ = 2.35 + .85 * (CEL[:, 1] - CEL[:, 1].min()) / np.ptp(CEL[:, 1]) + .16 * LOS[:, 2]


def ryby(t):
    A, kz = lawica(t)
    q = np.clip((t - KOLEJ) / 1.35, 0, 1)
    s = q * q * q * (q * (6 * q - 15) + 10)
    luk = np.sin(math.pi * s)[:, None] * np.c_[-(CEL[:, 1] - 850), CEL[:, 0] - 540] * .55
    zyje = 2.0 * np.c_[np.sin(1.7 * t + FZ), np.cos(1.4 * t + 2 * FZ)]
    B = CEL + zyje
    return A * (1 - s[:, None]) + B * s[:, None] + luk, kz * (1 - s) + .62 * s, s


# ---- meduzy
MED = [(190, 1430, 1.0, 0., 0), (900, 330, .72, 2.1, 1), (935, 1500, .55, 4.0, 1), (150, 300, .42, 1.2, 0)]


def meduza(ob, mx, my, s, t, f, czer):
    c = np.array([1.0, .10, .13] if czer else [.55, .80, 1.0], 'float32')
    p = .5 + .5 * math.sin(2.2 * t + f)            # skurcz dzwonu
    Rx, Ry = 92 * s * (1.05 - .16 * p), 70 * s * (.92 + .18 * p)
    P = int(330 * s) + 20
    X0, Y0 = int(mx) - P, int(my) - int(140 * s) - 10
    X1, Y1 = X0 + 2 * P, int(my) + int(420 * s)
    a0, b0, a1, b1 = max(X0, 0), max(Y0, 0), min(X1, W), min(Y1, H)
    if a1 - a0 < 4 or b1 - b0 < 4:
        return
    Y, X = np.mgrid[b0:b1, a0:a1].astype('float32')
    u, v = (X - mx) / Rx, (Y - my) / Ry
    d = np.sqrt(u ** 2 + v ** 2)
    kop = (v < .12 + .07 * np.cos(9 * u + f)) * np.clip((1 - d) * Rx / 2, 0, 1)
    ob_ = kop * (.10 + .55 * np.clip(d, 0, 1) ** 6 + .16 * np.exp(-((v + .1) / .16) ** 2) + .10 * np.abs(np.sin(u * 8)) ** 6 * (d < .9))
    ob_ += .30 * np.exp(-(((u) / .45) ** 2 + ((v + .30) / .30) ** 2)) * kop
    L = np.zeros(X.shape, 'uint8')
    for j in range(9):                             # czułki
        w = (j - 4) / 4
        q = np.linspace(0, 1, 26)
        dl = (230 + 70 * math.sin(j * 2.1)) * s
        px = mx + w * Rx * .82 * (1 - .22 * q) + 16 * s * np.sin(5 * q - 2.6 * t + j * .7 + f) * q ** .7
        py = my + .06 * Ry + dl * q
        pk = np.round(np.c_[px - a0, py - b0] * 16).astype('int32')
        for h_ in range(25):
            cv2.line(L, tuple(int(z) for z in pk[h_]), tuple(int(z) for z in pk[h_ + 1]), int(150 * (1 - q[h_]) + 12), 2 if s > .6 else 1, cv2.LINE_AA, 4)
    ob_ += L.astype('float32') / 255 * .42
    gl = np.clip(1 - np.hypot((X - mx) / (300 * s), np.where(Y < my, (Y - my) / (145 * s), (Y - my) / (330 * s))), 0, 1) ** 2.6 * (.034 if czer else .06)
    ob[b0:b1, a0:a1] += (rozmyj(ob_, .9 / max(s, .4)) * (.75 + .25 * p) + gl)[..., None] * c * .85


PLA = np.c_[r.uniform(-40, W + 40, 420), r.uniform(-40, H + 40, 420), r.normal(0, 9, 420), r.uniform(-26, -5, 420), r.gamma(2, .5, 420) + .7, r.uniform(0, 6.28, 420)]
KA = [np.pad(szum(80 + j, 900, 700, s, 2), ((0, H), (0, W)), mode='wrap') for j, s in enumerate((120, 95))]
PRO = np.exp(-(((xx - 540) / (240 + .30 * yy)) ** 2)) * (1 - prog(150, 1350, yy))


def ton_wody(t):
    ka = np.abs(np.sin((xx - 540) / (34 + .055 * yy) + 1.2 * np.sin(.5 * t))) * .5 + .5 * np.abs(np.sin((xx - 540) / (61 + .09 * yy) - .35 * t))
    ob = woda * 1.05
    ob += (PRO * ka ** 3 * .11)[..., None] * np.array([.42, .80, 1.0], 'float32')
    b = np.zeros((H, W, 3), 'float32')
    X = (PLA[:, 0] + PLA[:, 2] * t + 14 * np.sin(.6 * t + PLA[:, 5])) % (W + 80) - 40
    Y = (PLA[:, 1] + PLA[:, 3] * t) % (H + 80) - 40
    punkty(b, X, Y, (.05 + .05 * np.sin(1.4 * t + PLA[:, 5]))[:, None] * np.array([.6, .85, 1.]), PLA[:, 4])
    return ob + b


BJ, CC = np.array([.80, .95, 1.0]), np.array([1.0, .035, .035])
KOLR = np.where(BAR[:, None] == 0, BJ, CC)


def klatka(t, i):
    ob = ton_wody(t)
    for mx, my, s, f, c in MED:
        meduza(ob, mx + 26 * math.sin(.5 * t + f), my - 16 * t + 60 + 14 * math.sin(2.2 * t + f - 1.2), s, t, f, c)
    P, z, s = ryby(t)
    P0, _, _ = ryby(t - 1 / 30)
    v = P - P0
    sp = np.hypot(v[:, 0], v[:, 1]) + 1e-6
    # kierunek ryby: w ruchu zgodnie z prędkością, w logo wszystkie płyną w tę samą stronę
    ka = np.arctan2(v[:, 1], v[:, 0])
    w = prog(.4, 1.6, sp)
    kie = np.c_[np.cos(ka) * w + .95 * (1 - w), np.sin(ka) * w - .18 * np.sin(1.1 * t + CEL[:, 0] / 90) * (1 - w)]
    kie /= np.hypot(kie[:, 0], kie[:, 1])[:, None] + 1e-6
    kul = np.sin(11 * t * (1 + .15 * LOS[:, 0]) + FZ) * .30
    n = np.c_[-kie[:, 1], kie[:, 0]]
    dl = (4.0 + 3.2 * WL * .6) * (z / .62) ** 1.1
    bl = .62 + .38 * np.sin(3.3 * t + FZ * 2 + P[:, 0] / 70)   # łuska łapie światło
    jas = (.44 + .40 * bl) * np.clip(.35 + z, 0, 1.25) * prog(.05, .5, t)
    LJ = np.zeros((H, W, 3), 'uint8')
    pocz, sr, kon = P + kie * dl[:, None], P, P - kie * dl[:, None] + n * (kul * dl)[:, None]
    c8 = np.clip(KOLR * (jas * 200)[:, None], 0, 255)
    gr = np.clip(np.round(z * 3.0 * (.75 + .3 * WL)), 1, 6).astype(int)
    for a, b, c, cc, g in zip(np.round(pocz * 16).astype(int).tolist(), np.round(sr * 16).astype(int).tolist(), np.round(kon * 16).astype(int).tolist(), c8.tolist(), gr.tolist()):
        cv2.line(LJ, a, b, cc, g, cv2.LINE_AA, 4)
        cv2.line(LJ, b, c, [v * .8 for v in cc], max(1, g - 1), cv2.LINE_AA, 4)
    L = LJ.astype('float32') / 200
    L = L ** 1.15
    # na koniec z ryb zapala się wyraźny znak
    e = float(prog(4.35, 5.5, t))
    ob = ob * (1 - .50 * e * M['tarcza'])[..., None]
    pul = .88 + .12 * math.sin(2.0 * (t - 5.4))
    ZN = (JAS[..., None] * BJ * .80 + CZE[..., None] * np.array([.92, .035, .04])).astype('float32')
    fala = np.exp(-((yy - (430 + 1000 * (t - 4.35) / 1.15)) / 120) ** 2) * (t < 6)
    odk = prog(430 + 1000 * (t - 4.35) / 1.15 + 60, 430 + 1000 * (t - 4.35) / 1.15 - 60, yy) if t > 4.2 else 0.
    if t > 4.2:
        ob = ob + ZN * ((.72 + 1.0 * fala) * odk * pul)[..., None]
        L = L * (1 - .45 * odk)[..., None]
        ob += rozmyj(ZN * np.asarray(odk)[..., None], 30) * .30 * pul
    ob = ob + L + rozmyj(L, 5) * .28 + rozmyj(L, 26) * .30
    fl = szum_fala(t)
    ob = cv2.remap(ob, xx + fl[0], yy + fl[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ob = kamera(ob, 1.05 + .035 * math.sin(.4 * t), 7 * math.sin(.5 * t), 6 * math.cos(.43 * t))
    return ton(ob, 1.35, i)


def szum_fala(t):
    a = 1.5 * np.sin(yy / 63 + 1.9 * t) + .8 * np.sin(yy / 27 - 2.6 * t)
    b = 1.2 * np.sin(xx / 71 + 1.6 * t)
    return a.astype('float32'), b.astype('float32')


def samo(t, i):
    ob = ton_wody(t)
    for mx, my, s, f, c in [(270, 900, 1.25, 0., 0), (800, 560, .95, 2.1, 1), (880, 1420, .6, 4.0, 1), (170, 330, .5, 1.2, 0)]:
        meduza(ob, mx + 30 * math.sin(.5 * t + f), my - 14 * t + 60 + 18 * math.sin(2.2 * t + f - 1.2), s, t, f, c)
    fl = szum_fala(t)
    ob = cv2.remap(ob, xx + fl[0], yy + fl[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return ton(kamera(ob, 1.04), 1.35, i)


if __name__ == '__main__':
    print(N, 'ryb')
    start('26-glebina', klatka, SEK, 6.6, samo, 'glebina')
