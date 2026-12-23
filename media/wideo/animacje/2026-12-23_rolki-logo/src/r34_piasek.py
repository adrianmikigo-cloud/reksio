"""34 Piasek: wiatr zwiewa wydmę ziarnko po ziarnku i odsłania logo z kamienia i emalii."""
from silnik import *

SEK = 8.0
k, x, y = polozenie()
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(34)
PIA = tlo('tlo_piasek_9x16.jpg', W + 160, H + 40) * np.array([.70, .72, .80], 'float32')
lum = PIA.mean(-1)
FALD = np.clip((rozmyj(lum, 2.5) - rozmyj(lum, 60)) / .16, -1, 1)                 # fałdy piasku z obrazu
LX, LY = -.80, -.60                                                              # słońce z lewej u góry
OPAD = .42                                                                       # nachylenie promieni

# ---- wypukłe logo: tarcza niżej, reszta wyżej, wszystko ze ściętą krawędzią
bia, cze = np.clip(M['BIA'], 0, 1), np.clip(M['CZE'], 0, 1)
WYS = np.zeros((H, W), 'float32')
for m, h0, sk in ((M['obwodka'], 13, 1.3), (np.maximum(M['rama'], 0), 27, 2.0), (M['ring'] * (1 - M['obwodka']), 20, 1.6), (M['piesci-biale'], 20, 1.8), (M['piesci-czerwone'], 19, 1.8), (M['reksio'], 32, 2.2), (M['fight-team'], 24, 2.0)):
    WYS = np.maximum(WYS, np.clip(odl(m) * sk, 0, h0))
WYS = cv2.GaussianBlur(WYS, (0, 0), .9)
KRY = np.clip(M['ALL'], 0, 1)
SZ = szum(5, W, H, 330, 4)
SZ2 = szum(6, W, H, 60, 3)
T0 = .75 + 2.55 * np.clip((xx + .30 * (yy - 400)) / 1300, -.1, 1.25) + 1.5 * (SZ - .5) + .35 * (SZ2 - .5)
KAM = szum(8, W, H, 22, 5)                                                       # żyłki kamienia
DROB = r.random((H, W), dtype='float32')
DROB = cv2.GaussianBlur(DROB, (0, 0), .8)
DROB = (DROB - DROB.min()) / (DROB.max() - DROB.min())
SMU = [cv2.resize(szum(60 + j, 540, 1080, s, 4), (2160, 1080), interpolation=cv2.INTER_CUBIC) for j, s in ((0, 90), (1, 46))]
SMU = [np.tile(a, (2, 1)) for a in SMU]                                          # smugi kurzu rozciągnięte z wiatrem
KO_B = np.array([.80, .77, .71], 'float32')
KO_C = np.array([.62, .022, .024], 'float32')
KO_T = np.array([.012, .011, .013], 'float32')
WIN = winieta(.62)

NG = 5200
GZ = np.c_[r.uniform(-300, W + 200, NG), r.uniform(-50, H + 50, NG), r.uniform(900, 1900, NG), r.uniform(-.2, 5.4, NG), r.uniform(.35, 1.1, NG), r.uniform(0, 6.3, NG), r.gamma(2, .5, NG)]


def ziarna(t, moc):
    """Pojedyncze ziarna niesione wiatrem, każde z krótką smugą."""
    b = np.zeros((H, W, 3), 'float32')
    q = t - GZ[:, 3]
    z = (q > 0) & (q < GZ[:, 4])
    g, q = GZ[z], q[z]
    u = q / g[:, 4]
    c = (np.sin(math.pi * u) * g[:, 6] * moc)[:, None] * np.array([.95, .68, .40]) * .16
    for s in range(7):
        a = q - .0028 * s
        X = g[:, 0] + g[:, 2] * a
        Y = g[:, 1] + g[:, 2] * a * .13 + 16 * np.sin(5 * a + g[:, 5])
        pyl_gw(b, X, Y, c)
    return b


def kurz(t, moc):
    """Niskie smugi pyłu płynące po powierzchni."""
    M1 = np.array([[1, .10, -900 * t], [-.13, 1, 60 * t]], 'float32')
    a = cv2.warpAffine(SMU[0], np.float32([[1, 0, 0], [0, 1, 0]]) @ np.r_[M1, [[0, 0, 1]]].astype('float32'), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
    M2 = np.array([[1, .06, -1400 * t], [-.13, 1, 400 + 90 * t]], 'float32')
    b = cv2.warpAffine(SMU[1], M2, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
    return np.clip(prog(.46, .86, a) * (.35 + .9 * b), 0, 1) * moc


def wiatr(t):
    return .42 + .58 * math.sin(math.pi * min(1, max(0, (t + .5) / 5.6))) + .10 * math.sin(3.1 * t)


def teren(t, odkryj=True):
    """Obraz ziemi w chwili t: piasek, wystające logo, cienie."""
    dx = 26 + 6.0 * t
    MM = np.array([[1, 0, dx], [0, 1, 20]], 'float32')
    pi = cv2.warpAffine(PIA, MM, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    if not odkryj:
        return pi
    fa = cv2.warpAffine(FALD, MM, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    u = prog(0, 1.55, t - T0)
    Z = 47 * (1 - u) + 1.5 + 5.0 * fa * (1 - .55 * u) + 7 * (SZ2 - .5) * (1 - .5 * u)
    # zaspa zostaje po zawietrznej stronie krawędzi
    osl = cv2.GaussianBlur(cv2.warpAffine(WYS, np.float32([[1, 0, 9], [0, 1, 3]]), (W, H)), (0, 0), 6)
    Z = Z + .30 * osl * u * (1 - KRY)
    wid = KRY * prog(-1.2, 1.6, WYS - Z)                                              # 1 tam, gdzie wystaje logo
    hh = np.maximum(WYS, Z)
    gx = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    sw = (-(gx * LX + gy * LY) * .95 + OPAD) * nz / OPAD
    # cień rzucany: teren w stronę słońca jest wyżej niż promień
    ma = cv2.resize(hh, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    ci = np.zeros_like(ma)
    for s in range(1, 13):
        d = s * 3.0
        p = cv2.warpAffine(ma, np.float32([[1, 0, -LX * d], [0, 1, -LY * d]]), (W // 2, H // 2), borderMode=cv2.BORDER_REPLICATE)
        ci = np.maximum(ci, np.clip((p - ma - d * 2 * OPAD) / 4.0, 0, 1))
    ci = cv2.resize(cv2.GaussianBlur(ci, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_LINEAR)
    # piasek: obraz ma już własne cienie fałd, dokładamy tylko te od logo
    krok = prog(1.0, 5.0, cv2.GaussianBlur(np.abs(hh - Z) + np.abs(cv2.GaussianBlur(Z, (0, 0), 3) - Z), (0, 0), 3)) * 0 + 1
    pia = pi * (1 - .72 * ci)[..., None] * np.clip(.55 + .45 * sw * krok, .4, 1.7)[..., None]
    # kamień i emalia
    st = np.clip(sw, .10, 2.4)
    zy = (.86 + .30 * (KAM - .5))[..., None]
    pol = np.clip(-(gx * LX + gy * LY) * 1.3 + .1, 0, 1) ** 3
    mat = KO_T * (1 - bia[..., None]) * (1 - cze[..., None]) + KO_B * bia[..., None] * zy + KO_C * cze[..., None]
    lsn = math.exp(-((t - 6.05) / .55) ** 2) * 0
    kam = mat * (.24 + .76 * st)[..., None] * 1.12 + (pol * .24)[..., None] * (np.array([1, .86, .66], 'float32') * (1 - .75 * cze[..., None]))
    sm = np.exp(-(((xx * .85 + yy * .5) - 380 - 1500 * (t - 5.35)) / 90) ** 2) * (t > 5.0)
    kam = kam + (sm * (.05 + .45 * bia + .30 * cze))[..., None] * np.array([1, .82, .6], 'float32') * .7
    kam = kam * (1 - .62 * ci)[..., None]
    # ziarna, które jeszcze leżą na logo
    zost = (DROB > .52 + .46 * np.clip((t - T0 - 1.0) / 1.6, 0, 1.04)) * .85
    kam = kam * (1 - zost[..., None]) + pia * zost[..., None] * 1.1
    return pia * (1 - wid[..., None]) + kam * wid[..., None]


def klatka(t, i):
    ob = teren(t) * WIN
    w = wiatr(t)
    ku = kurz(t, .60 * w * (1 - .55 * float(prog(4.6, 6.4, t))))
    ob = ob * (1 - ku[..., None]) + np.array([.50, .30, .15], 'float32') * ku[..., None] * WIN
    # czoło wiatru: tam, gdzie właśnie schodzi piasek, kurzy się najbardziej
    cz = np.exp(-((t - T0 - .75) / .45) ** 2) * (.35 + .9 * SZ2)
    cz = rozmyj(cv2.warpAffine(cz, np.float32([[1, 0, 40], [0, 1, 6]]), (W, H)), 14) * .42
    ob = ob * (1 - cz[..., None]) + np.array([.58, .36, .18], 'float32') * cz[..., None] * WIN
    zi = ziarna(t, w * (1 - .75 * float(prog(4.6, 6.4, t))))
    ob += zi + rozmyj(zi, 5) * .25
    zo = 1.13 - .11 * wyjscie(t, 0, 5.4) + .03 * float(prog(5.4, 8, t))
    return ton(kamera(ob, zo, 3 * math.sin(1.7 * t), 2 * math.sin(2.3 * t)), 1.35, i)


def samo(t, i):
    ob = teren(t * 1.6, False) * winieta(.45)
    ku = kurz(t + 2, .55)
    ob = ob * (1 - ku[..., None]) + np.array([.50, .30, .15], 'float32') * ku[..., None]
    zi = ziarna(t % 5 + .2, .8)
    return ton(kamera(ob + zi, 1.03), 1.35, i)


if __name__ == '__main__':
    start('34-piasek', klatka, SEK, 7.0, samo, 'piasek')
