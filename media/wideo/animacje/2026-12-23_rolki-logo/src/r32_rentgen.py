"""32 Rentgen: skaner odsłania kości skrzyżowanych pięści, kadr odjeżdża i pięści trafiają dokładnie w tarczę logo."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(32)
XR = tlo('tlo_rentgen_9x16.jpg')
XR = np.clip(XR - .004, 0, None)
NIE = np.array([.62, .84, 1.0], 'float32')                                       # barwa kliszy
SZ = szum(9, W, H, 420, 4)
ZIA = cv2.GaussianBlur(r.normal(0, 1, (H + 80, W + 80)).astype('float32'), (0, 0), 1.1) * 2.2
KLI = (np.array([.0035, .0085, .0165], 'float32') * (1.25 - .85 * prog(.1, 1.2, np.hypot((xx - 540) / 780, (yy - 820) / 1200)))[..., None] * (.8 + .4 * SZ)[..., None])


def cien(m, sr=7., rdz=.30):
    """Prześwietlenie bryły z grubą skorupą: brzeg jaśniejszy, środek półprzezroczysty."""
    d = np.clip(odl(m), 0, None)
    return cv2.GaussianBlur(np.clip(m, 0, 1), (0, 0), .7) * (rdz + (1 - rdz) * np.exp(-d / sr) + .12 * np.exp(-((d - sr * 1.6) / 2.2) ** 2))


reks = np.clip(M['reksio'], 0, 1)
RAMA, FT = cien(M['rama'], 6, .42), cien(M['fight-team'], 5, .50)
PB, PC = np.clip(M['piesci-biale'] * (1 - reks), 0, 1), np.clip(M['piesci-czerwone'] * (1 - reks), 0, 1)
RI, RE = cien(M['ring'] * (1 - M['obwodka']), 6, .26), cien(M['reksio'], 8, .30)
TAR = np.clip(M['tarcza'] * (1 - reks), 0, 1)
TARM = cv2.GaussianBlur(TAR, (0, 0), 6) * TAR
BIA, CZE = np.clip(M['BIA'], 0, 1), np.clip(M['CZE'], 0, 1)
GWI = np.zeros((H, W), 'float32')                                                # nity w ramie tarczy, widoczne tylko na prześwietleniu
sr = cv2.GaussianBlur(np.clip(M['obwodka'], 0, 1), (0, 0), 1)
gx_, gy_ = obrys(cv2.erode((M['obwodka'] > .5).astype('uint8'), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))).astype('float32'), 74)
for a, b in zip(gx_, gy_):
    if reks[int(b), int(a)] < .5:
        cv2.circle(GWI, (int(a * 8), int(b * 8)), 5 * 8, 1., -1, cv2.LINE_AA, 3)
GWI = cv2.GaussianBlur(GWI, (0, 0), .8)
SRO = (533., 1122.)                                                              # skrzyżowanie rąk na obrazie
CEL = (545., 778.)                                                               # i w logo


def kosci(t, s, cx, cy, zanik, sp=1.):
    """Prześwietlenie rąk w skali s, ze skrzyżowaniem w punkcie cx, cy."""
    Mx = np.float32([[s, 0, cx - s * SRO[0]], [0, s * sp, cy - s * sp * SRO[1]]])
    a = XR if zanik <= 0 else XR * (1 - zanik * prog(1150, 1560, yy))[..., None]
    if s < .7:
        a = cv2.GaussianBlur(a, (0, 0), .42 / s)
    return cv2.warpAffine(a, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def listwa(yl, moc):
    """Świecąca listwa skanera i poświata wokół niej."""
    d = yy - yl
    a = np.exp(-(d / 2.4) ** 2) * 2.6 + np.exp(-np.abs(d) / 26) * .30 + np.exp(-np.abs(d) / 150) * .10
    return (a * moc * (.75 + .25 * np.exp(-((xx - 540) / 480) ** 2)))[..., None] * np.array([.55, .86, 1.], 'float32')


def podzialka(t):
    """Delikatna podziałka kliszy przy lewej krawędzi."""
    b = np.zeros((H, W), 'float32')
    for n in range(0, 97):
        yp = n * 20
        dl = 34 if n % 10 == 0 else 22 if n % 5 == 0 else 12
        b[yp:yp + 2, 26:26 + dl] = 1
    return b


POD = podzialka(0)[..., None] * np.array([.10, .16, .20], 'float32')


def koniec(ob, i, swiat=1.):
    oy, ox = (i * 29) % 80, (i * 53) % 80
    zi = ZIA[oy:oy + H, ox:ox + W]
    l = ob.mean(-1)
    ob = ob * (1 + zi * .055)[..., None] + (np.clip(zi, 0, None) * .0016)[..., None] * NIE + np.sqrt(np.clip(l, 0, 1))[..., None] * 0
    return ob * swiat


def klatka(t, i):
    u = float(prog(2.15, 3.45, t))
    s = 1.04 + .05 * min(t, 2.4) / 2.4
    s = s * (.40 / s) ** u
    cx, cy = SRO[0] + (CEL[0] - SRO[0]) * u, 1094 + (CEL[1] - 1094) * u
    ko = kosci(t, s, cx, cy, float(prog(2.0, 2.4, t)), 1 - .32 * u)
    y1 = -120 + (H + 260) * wyjscie(t, -.25, 1.95) if t < 2.2 else 9e9             # pierwszy skan w dół
    wid = prog(-6, 6, y1 - yy)
    swi = np.exp(-np.clip(y1 - yy, 0, None) / 260) * (t < 2.2)
    puls = 1 + .55 * gasnie(t, 2.02, .22, .05)
    ob = KLI + ko * (wid * (1.05 + 1.3 * swi) * puls)[..., None]
    ob = ob + ko * ((1 - wid) * .035)[..., None]                                   # przed skanem tylko ledwie widoczny zarys
    y2 = 1300 - 1080 * float(prog(3.35, 4.75, t))                                  # drugi skan w górę
    w2 = prog(-6, 6, yy - y2) * (t > 3.3)
    s2 = np.exp(-np.clip(yy - y2, 0, None) / 190) * (1 - float(prog(4.7, 5.3, t)))
    if t > 3.3:
        dz = 1 - w2 * M['ALL'] * (1 - TAR)
        ob = ob * dz[..., None]
        # w tarczy zostają kości, a na nich kreska z logo
        wn = TARM * w2
        got = float(prog(4.7, 5.5, t))
        ob = ob * (1 - (np.clip(M['obwodka'], 0, 1) * w2)[..., None]) + (KLI * 1.7 + ko * (1.15 - 1.10 * got)) * wn[..., None]
        me = RAMA * .80 + FT * .85 + GWI * RAMA * 1.0 + RI * .55 + RE * .62
        me = me * (1 - got) + 0
        q = float(prog(5.05, 6.05, t))
        fr = 60 + 1000 * q                                                          # kolor wpływa od lewej
        kol = prog(26, -26, xx - fr - 24 * np.sin(yy / 38 + 3 * t)) * (t > 5.0)
        cz_x = (RI + RE + PC * .8) * w2
        ob += (me * w2 * (1 + 1.1 * s2))[..., None] * NIE
        ob += (PB * w2 * (.95 + .9 * s2) + PC * w2 * .55 * (1 - kol))[..., None] * NIE
        ob += ((RAMA * .95 + FT * 1.0 + .35 * BIA) * w2 * got)[..., None] * np.array([.93, .97, 1.], 'float32')
        ob += ((RI * .55 + RE * .62) * w2 * got * (1 - kol))[..., None] * NIE
        cc = CZE * w2 * kol
        ob = ob * (1 - .9 * cc)[..., None] + (cc * (.52 + .55 * np.maximum(RI, RE)))[..., None] * np.array([1., .030, .035], 'float32')
        cz = np.exp(-((xx - fr) / 22) ** 2) * CZE * w2 * (5.0 < t < 6.1)
        ob += cz[..., None] * np.array([1.6, .5, .45], 'float32')
        if y2 > 230:
            ob += listwa(y2, 1 - float(prog(4.6, 4.76, t)))
    if t < 2.2 and y1 < H + 60:
        ob += listwa(y1, 1.)
    ob += rozmyj(ob, 11) * .16 + rozmyj(ob, 60) * .10
    ob += POD * (.6 + .4 * float(prog(.2, 1, t)))
    zo = 1 + .030 * float(prog(4.6, 7.5, t))
    return ton(koniec(kamera(ob, zo), i), 1.35, i)


def samo(t, i):
    """Pętla: listwa jeździ w dół i w górę po prześwietleniu."""
    t = t % 6
    yl = H / 2 - (H / 2 + 90) * math.cos(2 * math.pi * t / 6)
    d = np.abs(yy - yl)
    ko = kosci(t, 1.05, SRO[0], 1086, 0)
    ob = KLI + ko * (.55 + .95 * np.exp(-d / 210))[..., None] + listwa(yl, .8) + POD
    ob += rozmyj(ob, 11) * .16 + rozmyj(ob, 60) * .10
    return ton(koniec(ob, i % 180), 1.35, i)


if __name__ == '__main__':
    start('32-rentgen', klatka, SEK, 7.1, samo, 'rentgen')
