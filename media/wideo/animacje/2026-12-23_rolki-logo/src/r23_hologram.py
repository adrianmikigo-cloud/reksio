"""23 Hologram: projektor skanuje od dołu, logo pojawia się w powietrzu, obraca się i staje przodem."""
from silnik import *

SEK = 7.5
k, x, y = polozenie(.80, 800)
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)
M = maski(k, x, y)
sala = tlo('tlo_projektor_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
PX, PY = 540., 1372.                               # środek projektora w kadrze
PIER = np.clip(sala[..., 0] - 1.6 * sala[..., 2] - .03, 0, 1) * (yy > 1300) * (yy < 1500)
r = np.random.default_rng(23)

# ---- warstwy hologramu: światło krawędzi, światło wypełnienia
BIE, CZE = np.array([.86, .95, 1.0], 'float32'), np.array([1.0, .045, .05], 'float32')


def kraw(m, s=2.2):
    d = odl(m)
    return np.exp(-(d / s) ** 2).astype('float32')


cz = np.maximum(M['ring'] * (1 - M['obwodka']), M['reksio'])
KR_B = np.maximum(np.maximum(kraw(M['rama']), kraw(M['fight-team'], 1.8)), M['piesci-biale'] * (1 - M['reksio']) * .9) * (1 - .9 * M['reksio'])
KR_C = np.maximum(kraw(cz), M['piesci-czerwone'] * (1 - M['reksio']) * .9)
WY_B, WY_C = np.maximum(M['rama'], M['fight-team']), cz
SRO = (M['tarcza'] * (1 - M['reksio'])).astype('float32')
OBRAZ = np.dstack([KR_B, KR_C, WY_B * .9, WY_C * .9]).astype('float32')
P2 = 150
OBRAZ = np.pad(OBRAZ, ((0, 0), (P2, P2), (0, 0)))
DYM = [np.pad(szum(50 + j, 1200, 2100, s, 4), ((0, H), (0, W)), mode='wrap') for j, s in enumerate((330, 200))]
SKAN = (.80 + .20 * np.sin(yy * math.pi / 2.5)).astype('float32')
LIN = [(.42, 2.05, 1290, 330)]                     # przejazd skanera: od, do, y dolne, y górne
#          obrót wokół osi pionowej


def kat(t):
    a = (1 - wyjscie(t, 1.75, 4.05)) * -2 * math.pi
    return a + .13 * math.sin(1.25 * (t - 4.0)) * float(prog(3.8, 5, t))


def warstwa(f, z):
    """Obraz obrócony o kąt f, przesunięty w głąb o z (px), z perspektywą."""
    D = 2300.
    c, s = math.cos(f), math.sin(f)
    U = np.arange(W, dtype='float32') - 540
    # odwrotność: ekran X -> współrzędna na płaszczyźnie logo
    mian = D * c - U * s
    u = (U * (D - z * c) - D * z * s) / np.where(np.abs(mian) < 1e-3, 1e-3, mian)
    q = (D - z * c + u * s) / D                    # powiększenie odwrotne w pionie
    return u, q


def holo(t):
    f = kat(t)
    gl = 11
    odch = np.zeros((H, W, 3), 'float32')
    zs = np.linspace(-26, 26, gl) if abs(math.sin(f)) > .02 else np.linspace(-26, 26, 5)
    for z in zs:
        u, q = warstwa(f, z)
        mx = np.broadcast_to(u + 540 + P2, (H, W)).astype('float32')
        my = (800 + (yy - 800) * q[None, :]).astype('float32')
        w = cv2.remap(OBRAZ, mx, my, cv2.INTER_LINEAR)
        przod = abs(z) > 25
        e = 1.0 if przod else .16
        gest = 1 / max(abs(math.cos(f)), .30) ** .5
        odch += (w[..., 0:1] * BIE + w[..., 1:2] * CZE) * e * .55 * gest
        if z == zs[-1 if math.cos(f) > 0 else 0]:
            odch += (w[..., 2:3] * BIE * .62 + w[..., 3:4] * CZE * .95) * WYP(t)
    return odch


def WYP(t):
    return .10 + .90 * float(prog(2.1, 3.9, t))


def pokoj(t, moc):
    """Sala, pierścień projektora, stożek światła i unosząca się mgła."""
    ob = sala * (.75 + .25 * moc)
    ob += (PIER * 2.6 * moc)[..., None] * np.array([1., .16, .12], 'float32')
    h_ = np.clip((PY - yy) / 1300, 0, 1)
    sz = 235 + 420 * h_
    kr_ = np.exp(-np.abs((xx - PX) / sz) ** 6)
    d = DYM[0][int(40 * t):, int(200 + 60 * t):][:H, :W] * DYM[1][int(1500 - 90 * t):, int(500 - 30 * t):][:H, :W] * 2
    st = kr_ * (1 - h_) ** 2.8 * (yy < PY + 6) * prog(PY + 8, PY - 60, yy)
    prom = .75 + .25 * np.sin((xx - PX) / sz * 26 + 1.1 * t) * np.sin((xx - PX) / sz * 11 - .7 * t)
    ob += (st * moc * (.055 + .30 * d) * prom)[..., None] * np.array([1., .20, .17], 'float32')
    return ob


ISK = np.c_[r.uniform(-1, 1, 260), r.uniform(0, 1, 260), r.uniform(.10, .30, 260), r.gamma(2, .5, 260) + .7, r.uniform(0, 6.28, 260)]


def drobiny(ob, t, moc):
    b = np.zeros((H, W, 3), 'float32')
    q = (ISK[:, 1] + ISK[:, 2] * t) % 1
    X = PX + ISK[:, 0] * (215 + 330 * q) + 8 * np.sin(2 * t + ISK[:, 4])
    Y = PY - 10 - q * 1050
    m = np.sin(math.pi * np.clip(q * 1.05, 0, 1)) * (.18 + .10 * np.sin(5 * t + ISK[:, 4])) * moc
    punkty(b, X, Y, m[:, None] * np.array([1., .40, .34]), ISK[:, 3])
    return ob + b


def klatka(t, i):
    moc = .15 + .85 * float(prog(.05, .42, t)) + .35 * gasnie(t, .38, .25, .06)
    ob = drobiny(pokoj(t, moc), t, moc)
    L = holo(t)
    # skaner rysuje od dołu do góry
    t0, t1, ya, yb = LIN[0]
    q = (t - t0) / (t1 - t0)
    ysk = ya + (yb - ya) * min(max(q, 0), 1) ** .9
    if q < 1.1:
        jest = prog(ysk - 5, ysk + 5, yy)
        czolo = np.exp(-np.clip(yy - ysk, 0, 999) / 70) * (yy > ysk)
        L = L * (jest * (.8 + 1.6 * czolo))[..., None]
    # zakłócenia: kilka poziomych pasków przesuwa się w bok, bez migania całego obrazu
    for a, b, si in ((2.02, 2.16, 34), (3.10, 3.20, 22), (4.02, 4.18, 40), (5.9, 5.98, 14)):
        if a <= t < b:
            g = np.random.default_rng(int(t * 15) * 7 + 3)
            for _ in range(5):
                y0 = int(g.integers(380, 1180))
                hh = int(g.integers(10, 60))
                L[y0:y0 + hh] = np.roll(L[y0:y0 + hh], int(g.normal(0, si)), 1)
    fal = .93 + .07 * np.sin(yy / 90 - 5 * t)
    pas = np.exp(-(((yy - (1500 - (t * 420) % 1700)) / 60) ** 2)) * .35
    # rozszczepienie barw
    dc = 2 + int(5 * gasnie(t, 4.02, .12, .03))
    L[..., 0] = np.roll(L[..., 0], -dc, 1)
    L[..., 2] = np.roll(L[..., 2], dc, 1)
    os_ = .90 + .22 * math.exp(-max(t - 4.05, 0) / .35) * (t > 4.05)
    L = L * (SKAN * fal * (1 + pas) * os_)[..., None]
    # tarcza lekko przyciemnia tło, dzięki temu znak jest czytelny
    f = kat(t)
    if t > 3.2:
        ob = ob * (1 - .55 * (SRO * float(prog(3.2, 4.1, t)))[..., None])
    ob = ob + L + rozmyj(L, 7) * .30 + rozmyj(L, 34) * .22 + rozmyj(L, 110) * .22
    # odbicie w błyszczącej podłodze i poświata na podstawie
    dol = np.zeros_like(L)
    p0 = 1440
    od2 = cv2.resize(L[330:1300][::-1], (W, 700), interpolation=cv2.INTER_AREA)
    n = H - p0
    dol[p0:] = od2[:n]
    ob += rozmyj(dol, 40) * (.13 * prog(p0 - 5, p0 + 120, yy))[..., None]
    ob += (np.exp(-(((xx - PX) / 330) ** 2 + ((yy - PY) / 70) ** 2)))[..., None] * L.mean((0, 1)) * 1.4
    if 0 < q < 1.02:                               # linia skanera
        g = np.exp(-((yy - ysk) / 2.6) ** 2) + .25 * np.exp(-((yy - ysk) / 16) ** 2)
        ob += (g * np.exp(-((xx - PX) / 420) ** 4) * .9)[..., None] * np.array([1., .55, .5], 'float32')
        # promienie z projektora do linii
        w = np.clip((yy - ysk) / (PY - ysk + 1e-3), 0, 1)
        st = np.exp(-np.abs((xx - PX) / (60 + 400 * (1 - w))) ** 8) * (yy > ysk) * (yy < PY)
        ob += (st * .035 * (1 - .4 * w))[..., None] * np.array([1., .25, .2], 'float32')
    ob += .08 * rozmyj(np.clip(ob - .8, 0, 4), 12)
    ob = kamera(ob, 1.0 + .03 * float(prog(0, 7.5, t)), 0, 0, 0, 540, 900)
    return ton(ob, 1.35, i)


def samo(t, i):
    return ton(drobiny(pokoj(t, .9 + .1 * math.sin(1.05 * t)), t, 1.), 1.35, i)


if __name__ == '__main__':
    start('23-hologram', klatka, SEK, 6.7, samo, 'projektor')
