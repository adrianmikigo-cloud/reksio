"""28 Flaga: czarna flaga z logo wjeżdża na maszt o zachodzie słońca i łopocze na wietrze."""
from silnik import *

SEK = 7.5
niebo = tlo('tlo_niebo-wieczor_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(28)

# ---- materiał: czarna tkanina z logo, trochę większa od znaku
FW, FH = 1010, 900                                 # flaga na ekranie, gdy wisi spokojnie
SS = 1.6
TW, TH = int(FW * SS), int(FH * SS)
kF = .72 * SS
kol, kr = logo('reksio_logo_primary_ciemne-tlo', kF, TW / 2 + 14 * SS - 590 * kF, TH / 2 - 545 * kF, 1, TW, TH)
v_, u_ = np.mgrid[0:TH, 0:TW].astype('float32')
splot = (.5 + .5 * np.sin(u_ * 2.1)) * (.5 + .5 * np.sin(v_ * 2.1 + np.floor(u_ / 3) * 1.5))
MAT = np.array([.013, .012, .014], 'float32') * np.ones((TH, TW, 1), 'float32')
MAT = MAT * (1 - kr) + kol * kr
MAT *= (.88 + .24 * splot)[..., None]
szew = np.minimum(np.minimum(u_, TW - 1 - u_), np.minimum(v_, TH - 1 - v_))
MAT *= (1 - .35 * (np.abs(szew - 17 * SS) < 1.6) * (np.sin((u_ + v_) * .55) > -.2))[..., None]
MAT = np.where((u_ < 30 * SS)[..., None], np.array([.62, .60, .56], 'float32') * (.9 + .2 * splot)[..., None], MAT)     # jasna taśma przy maszcie
for a in (34, TH / SS - 34):                      # oczka
    d = np.hypot(u_ - 15 * SS, v_ - a * SS)
    MAT = np.where((d < 11 * SS)[..., None], np.where((d < 6 * SS)[..., None], .01, .45), MAT)
MAT = MAT.astype('float32')
MAT = np.pad(MAT, ((2, 2), (2, 2), (0, 0)), mode='edge')

MX, YT = 46., 372.                                 # maszt i położenie górnej krawędzi flagi
S = 4
gy, gx = np.mgrid[0:H // S, 0:W // S].astype('float32') * S
FALE = [(2.15, 7.4, .9, 0., 1.), (3.7, 10.6, -1.7, 1.9, .42), (6.3, 15.2, 2.6, 4.2, .17), (1.1, 4.3, 2.2, 2.4, .55)]   # liczba fal, prędkość, skos, faza, siła


def fala(u, v, t, wi):
    """Wychylenie materiału i jego pochodne po u i v."""
    z = zu = zv = 0.
    a = wi * np.clip(u, 0, 1.2) ** .85
    au = wi * .85 * np.clip(u, .02, 1.2) ** -.15
    for n, om, sk, f, s in FALE:
        q = 2 * math.pi * n * u * .72 - om * t + sk * v * 1.6 + f
        z = z + s * a * np.sin(q)
        zu = zu + s * (au * np.sin(q) + a * 2 * math.pi * n * .72 * np.cos(q))
        zv = zv + s * a * sk * 1.6 * np.cos(q)
    return z, zu, zv


def flaga(t, yt, wi):
    """Mapy materiału na ekranie + światło. Odwrotne odwzorowanie liczone iteracyjnie w 1/4 skali."""
    u = (gx - MX) / FW
    v = (gy - yt) / FH
    for _ in range(14):
        z, zu, zv = fala(u, v, t, wi)
        per = 1 + .15 * z
        uu = (gx - MX) / FW * (1 + .055 * wi) - .055 * z * np.clip(u, 0, 1)
        vv = (gy - yt - 14) / FH - .060 * z * (.4 + u) - .046 * u ** 2 * (1.25 - wi * .55) - .018 * np.sin(3.1 * t - 3 * u)
        vv = (vv - .5) / (per * .5 + .5) + .5
        u, v = .45 * u + .55 * uu, .45 * v + .55 * vv
    z, zu, zv = fala(u, v, t, wi)
    return u, v, z, zu * .150, zv * .150


def powieksz(a):
    return cv2.resize(a.astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)


CH = [np.pad(szum(60 + j, 1080, 1920, s, 4), ((0, H), (0, W)), mode='wrap') for j, s in enumerate((420, 200))]
TRA = [(float(a), 1790 + r.uniform(-14, 40), r.uniform(20, 74), r.normal(0, 9), r.uniform(0, 6.28)) for a in np.linspace(-10, W + 10, 420)]
PTA = [(r.uniform(0, 1), r.uniform(560, 1080), r.uniform(.5, 1.1), r.uniform(0, 6.28), r.uniform(7, 10)) for _ in range(9)]
PYL = np.c_[r.uniform(-60, W + 60, 150), r.uniform(700, H, 150), r.uniform(90, 260, 150), r.normal(-12, 16, 150), r.gamma(2, .6, 150) + .8, r.uniform(0, 6.28, 150)]
KOMP = (yy < 1727).astype('float32')


def plener(t):
    """Niebo z powoli płynącymi chmurami, promienie, trawa na wietrze, ptaki w oddali."""
    dx = 9 * np.sin(.52 * t + yy / 260) * (1 - prog(1300, 1700, yy)) + 10 * t * (1 - prog(900, 1500, yy))
    ob = cv2.remap(niebo, (xx * .965 + 6 + dx * .55).astype('float32'), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    c = CH[0][int(400 - 0 * t):, int(900 - 55 * t):][:H, :W]
    ob = ob * (.80 + .42 * c)[..., None]
    sl = np.exp(-(((xx - 545) / 420) ** 2 + ((yy - 1725) / 260) ** 2))
    ob += (sl * (.16 + .03 * math.sin(1.05 * t)))[..., None] * np.array([1.5, .52, .10], 'float32') * KOMP[..., None]
    war = np.zeros((H, W), 'uint8')
    for f0, y0, s, f, om in PTA:
        X = ((f0 + .024 * t * s) % 1) * (W + 200) - 100
        Y = y0 + 22 * math.sin(.7 * t + f)
        m = math.sin(om * t + f)
        d = 11 * s
        p = np.array([[X - d, Y - d * .55 * m], [X - d * .4, Y - d * .30 * m - 1.5], [X, Y], [X + d * .4, Y - d * .30 * m - 1.5], [X + d, Y - d * .55 * m]])
        cv2.polylines(war, [np.round(p * 16).astype('int32')], False, 210, 2 if s > .8 else 1, cv2.LINE_AA, 4)
    ob = ob * (1 - war.astype('float32')[..., None] / 255)
    tr = np.zeros((H, W), 'uint8')
    for a, b, h_, k_, f in TRA:
        w = 11 + 9 * math.sin(2.1 * t - a / 130 + f * .3) + 3 * math.sin(6 * t + f)
        p = np.array([[a, H + 10], [a + k_ * .4 + w * .35, b - h_ * .2 + 40], [a + k_ + w * 1.5, b - h_]])
        cv2.polylines(tr, [np.round(p * 16).astype('int32')], False, 255, 3, cv2.LINE_AA, 4)
    g = (tr.astype('float32') / 255)[..., None]
    ob = ob * (1 - g) + g * np.array([.010, .006, .005], 'float32')
    b = np.zeros((H, W, 3), 'float32')
    X = (PYL[:, 0] + PYL[:, 2] * t) % (W + 120) - 60
    Y = PYL[:, 1] + PYL[:, 3] * t + 12 * np.sin(1.4 * t + PYL[:, 5])
    punkty(b, X, Y, (.11 + .09 * np.sin(2 * t + PYL[:, 5]))[:, None] * np.array([1., .50, .20]), PYL[:, 4])
    return ob + b


def maszt(ob, t, yg):
    """Maszt z kulą, linka i lekki połysk zachodu."""
    s = (xx - (MX - 13)) / 11
    m = np.clip(1.05 - np.abs(s), 0, .10) / .10 * (yy > yg)
    c = np.sqrt(np.clip(1 - s ** 2, 0, 1))
    kl = np.array([.10, .10, .115], 'float32') * (.35 + .8 * c)[..., None] + (np.exp(-((s - .5) / .22) ** 2) * prog(500, 1700, yy) * .55)[..., None] * np.array([1., .42, .14], 'float32') + (np.exp(-((s + .35) / .2) ** 2) * .16)[..., None] * np.array([.7, .85, 1.], 'float32')
    ob = ob * (1 - m[..., None]) + kl * m[..., None]
    d = np.hypot(xx - (MX - 13), yy - yg) / 21
    k_ = np.clip((1 - d) * 21, 0, 1)
    n = np.sqrt(np.clip(1 - d ** 2, 0, 1))
    kl = np.array([.55, .30, .10], 'float32') * (.18 + .5 * n)[..., None] + (np.exp(-(((xx - MX + 20) / 6) ** 2 + ((yy - yg + 8) / 5) ** 2)) * .9)[..., None]
    return ob * (1 - k_[..., None]) + kl * k_[..., None]


def klatka(t, i):
    ob = plener(t)
    q = wyjscie(t, -.75, 1.75)
    yt = YT + 1330 * (1 - q) + 10 * math.sin(9 * t) * math.exp(-max(t - 1.7, 0) / .25) * (t > 1.6)
    wi = 1.18 - .30 * float(prog(1.2, 3.4, t)) + .10 * math.sin(1.3 * t)
    ob = maszt(ob, t, 232)
    u, v, z, zu, zv = flaga(t, yt, wi)
    U, V, ZU, ZV, Z = (powieksz(a) for a in (u, v, zu, zv, z))
    m = np.clip(U * FW + .5, 0, 1) * np.clip((1 - U) * FW + .5, 0, 1) * np.clip(V * FH + .5, 0, 1) * np.clip((1 - V) * FH + .5, 0, 1)
    mat = cv2.remap(MAT, U * TW + 2, V * TH + 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # normalna i dwa światła: chłodne niebo z góry od przodu, ciepły zachód z dołu
    n = 1 / np.sqrt(1 + ZU ** 2 + ZV ** 2)
    nx, ny = -ZU * n, -ZV * n
    prz = np.clip(.62 * n - .58 * nx - .35 * ny, 0, 1.4)
    cie = np.clip(.10 * n + .75 * nx + .55 * ny, 0, 1) ** 1.3
    s1 = np.array([.95, 1.0, 1.10], 'float32') * (np.clip(1.75 * prz - .36, .05, 1.05))[..., None]
    s2 = np.array([1.25, .55, .20], 'float32') * (cie * 1.1)[..., None]
    fl = mat * (s1 + s2)
    pol = np.clip(prz - .62, 0, 1) ** 2 * .10     # satynowy połysk na grzbietach fałd
    fl += pol[..., None] * np.array([.75, .85, 1.], 'float32') + (cie ** 2 * .10)[..., None] * np.array([1., .36, .10], 'float32')
    fl += (prog(.6, 1.2, V) * .022)[..., None] * np.array([1., .40, .12], 'float32')
    fl *= (1 - .30 * np.exp(-np.clip(U, 0, 1) * 26))[..., None]
    ob = ob * (1 - m[..., None]) + fl * m[..., None]
    # linka trzymająca flagę
    lina = np.exp(-((xx - (MX + 4 + 1.5 * np.sin(yy / 90 + 4 * t))) / 1.3) ** 2) * (yy > 250) * (yy < 1880) * (1 - m)
    ob = ob * (1 - .7 * lina[..., None]) + (lina * .10)[..., None]
    # rozbłysk słońca przy horyzoncie
    e = .80 + .20 * math.sin(1.7 * t)
    ob += (np.exp(-(np.hypot(xx - 545, (yy - 1724) * 1.4) / 95)) * .55 * e * (.30 + .70 * KOMP))[..., None] * np.array([1.5, .62, .16], 'float32')
    ob += (np.exp(-np.abs(yy - 1724) / 4.) * np.exp(-((xx - 545) / 330) ** 2) * .20 * e)[..., None] * np.array([1.5, .55, .15], 'float32')
    ob += .07 * rozmyj(np.clip(ob - .7, 0, 4), 22)
    ob = kamera(ob, 1.0 + .035 * float(prog(1.5, 7.5, t)), 0, 0, 0, 480, 900)
    return ton(ob, 1.35, i)


def samo(t, i):
    ob = plener(t)
    e = .80 + .20 * math.sin(2.1 * t)
    ob += (np.exp(-(np.hypot(xx - 545, (yy - 1724) * 1.4) / 95)) * .55 * e * (.30 + .70 * KOMP))[..., None] * np.array([1.5, .62, .16], 'float32')
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    start('28-flaga', klatka, SEK, 5.0, samo, 'niebo-wieczor')
