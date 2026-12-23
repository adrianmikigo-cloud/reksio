"""22 Galaktyka: spirala z siedemdziesięciu tysięcy gwiazd rozwija się i układa w logo."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
M = maski(k, x, y)
mgl = tlo('tlo_mglawica_9x16.jpg')
GW = np.clip(mgl - .42, 0, 1)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(22)
N = 70000
nb = int(N * .46)
CEL = np.r_[punkty_w(M['BIA'], nb, r, 4), punkty_w(M['CZE'], N - nb, r, 6)]

# spirala: dwa ramiona, jądro i halo
rad = np.where(r.random(N) < .22, np.abs(r.normal(0, 70, N)), 60 + 640 * r.beta(1.25, 2.1, N))
ram = r.integers(0, 2, N) * math.pi + np.where(r.random(N) < .2, math.pi / 2, 0)
FI = ram + 2.35 * np.log(rad / 50 + 1) + r.normal(0, .26 + 14 / (rad + 30), N)
GZ = r.normal(0, 1, N) * (10 + 34 * np.exp(-rad / 110))
# najbliższe sensowne pary: gwiazdy z danego kąta lecą do tej samej strony logo
kc = np.arctan2(CEL[:, 1] - 850, CEL[:, 0] - 540)
o1 = np.argsort(np.arctan2(np.sin(FI + 1.2), np.cos(FI + 1.2)))
o2 = np.argsort(kc + r.normal(0, .35, N))
C2 = np.empty_like(CEL)
bia = np.zeros(N, bool)
C2[o1] = CEL[o2]
bia[o1] = o2 < nb
JAS = r.gamma(1.6, .30, N) + .10
FAZ, TEM = r.uniform(0, 6.28, N), r.uniform(2, 7, N)
cie = np.exp(-rad / 150)[:, None]
KG = cie * np.array([1., .84, .62]) + (1 - cie) * np.where((r.random(N) < .55)[:, None], np.array([1., .22, .20]), np.array([.72, .82, 1.]))
KL = np.where(bia[:, None], np.array([1., .95, .92]), np.array([1., .07, .06]))
OP = r.uniform(0, .5, N) + .35 * np.clip(rad / 600, 0, 1)
NACH, PRZ = 1.12, -.42                             # pochylenie i obrót dysku


def galaktyka(t):
    w = 2.1 / (1 + rad / 190) + .16                # środek kręci się szybciej
    f = FI + w * t * .85
    X, Y, Z = rad * np.cos(f), rad * np.sin(f), GZ
    c, s = math.cos(NACH + .10 * t), math.sin(NACH + .10 * t)
    Y, Z = Y * c - Z * s, Y * s + Z * c
    c, s = math.cos(PRZ), math.sin(PRZ)
    X, Y = X * c - Y * s, X * s + Y * c
    q = 1500 / (1500 - Z) * (1.02 + .06 * t)
    return 540 + X * q, 850 + Y * q


GL = np.c_[r.uniform(-1, 1, 900) * 900, r.uniform(-1, 1, 900) * 1500, r.uniform(0, 1, 900), r.gamma(1.5, .5, 900)]


def przestrzen(t, moc=1.):
    """Mgławica w dwóch warstwach i lot przez gwiazdy."""
    a = kamera(mgl, 1.04 + .012 * t, 0, 0, .25 * t, 540, 960) * (.62 * moc)
    a = a + kamera(GW, 1.02 + .030 * t, 0, 0, .4 * t, 540, 960) * .5
    b = np.zeros((H, W, 3), 'float32')
    z = 1 - (GL[:, 2] + .055 * t) % 1
    s = .30 / (z + .05)
    X, Y = 540 + GL[:, 0] * s, 900 + GL[:, 1] * s
    j = np.clip((1 - z) * 1.25, 0, 1) * np.clip(z * 12, 0, 1) * GL[:, 3] * .55
    punkty(b, X, Y, j[:, None] * np.array([.92, .94, 1.]), .8 + 1.1 * (1 - z) ** 2)
    return a + b


KOM = [(.55, 980, 180, -900, 330), (4.9, 120, 260, 1050, 260)]


def klatka(t, i):
    u = np.clip((t - 1.45 - OP) / 1.35, 0, 1)
    u = u * u * u * (u * (6 * u - 15) + 10)
    X, Y = galaktyka(min(t, 1.9) + .35 * max(t - 1.9, 0))
    # lecą po łuku, jak wciągane przez grawitację
    dx, dy = C2[:, 0] - X, C2[:, 1] - Y
    luk = np.sin(math.pi * u) * .26
    PX, PY = X + dx * u - dy * luk, Y + dy * u + dx * luk
    dr = np.exp(-np.clip(t - 3.2, 0, 9) / .5) * (u > .99)
    PX = PX + np.sin(TEM * t + FAZ) * .8 * dr
    m = JAS * (.8 + .35 * np.sin(TEM * t + FAZ))
    pel = float(prog(2.95, 3.75, t))
    roz = float(prog(0, .5, t + .25))
    C = (KG * (1 - u[:, None]) * 1.05 + KL * u[:, None] * .55) * (m * (1 - .82 * pel) * roz)[:, None]
    b = np.zeros((H, W, 3), 'float32')
    pyl_gw(b, PX, PY, C)
    ob = przestrzen(t, 1 - .35 * float(prog(1.5, 3.2, t)))
    ob = ob * (1 - .55 * CIEN * float(prog(2.2, 3.4, t)))
    if pel > 0:
        ob = ob * (1 - kr * pel) + kol * pel * (1 + .55 * math.exp(-max(t - 3.6, 0) / .5) * pel)
    ob = ob + b * .95 + rozmyj(b, 2.2) * 1.1 + rozmyj(b, 13) * 1.0 + rozmyj(b, 60) * 1.1
    # jądro galaktyki, potem rozbłysk w chwili domknięcia
    jd = (1 - float(prog(1.5, 2.6, t))) * roz
    d = np.hypot(xx - 540, (yy - 850) * 1.5)
    ob += ((np.exp(-(d / 60) ** 2) * .55 + np.exp(-d / 130) * .22) * jd)[..., None] * np.array([1., .80, .58], 'float32')
    a = t - 3.15
    if a > -.3:
        e = gasnie(t, 2.95, .55, .35)
        ob += (np.exp(-(np.hypot(xx - 540, yy - 800) / 620) ** 2) * .055 * e)[..., None] * np.array([1., .42, .36], 'float32')
    for t0, kx, ky, vx, vy in KOM:                 # spadająca gwiazda
        q = t - t0
        if 0 < q < .8:
            n = 60
            s = np.arange(n) / n
            Xk, Yk = kx + vx * (q - .16 * s), ky + vy * (q - .16 * s)
            bb = np.zeros((H, W, 3), 'float32')
            punkty(bb, Xk, Yk, ((1 - s) ** 2 * .5 * math.sin(math.pi * q / .8))[:, None] * np.array([1., .95, .9]), 2.4 - 1.6 * s)
            ob += bb * (1 - .9 * kr * pel)
    # iskry na krawędziach gotowego znaku
    if pel > .3:
        g = ISK
        m = np.clip(np.sin(1.6 * t + g[:, 2]), 0, 1) ** 14 * pel
        bb = np.zeros((H, W, 3), 'float32')
        for s in range(-9, 10):
            w = (1 - abs(s) / 10) ** 2
            for qx, qy in ((s * 2.2, 0), (0, s * 2.2)):
                pyl_gw(bb, g[:, 0] + qx, g[:, 1] + qy, (m * w * 1.6)[:, None] * np.ones(3))
        ob += rozmyj(bb, 1.1) * 1.6
    ob += .08 * rozmyj(np.clip(ob - .8, 0, 4), 12) + .08 * rozmyj(np.clip(ob - .7, 0, 4), 44)
    ob = kamera(ob, 1.0 + .035 * float(prog(3, 7.5, t)))
    return ton(ob, 1.35, i)


CIEN = rozmyj(kr[..., 0], 70)[..., None]
_g = punkty_w(np.clip(M['rama'] + M['fight-team'] + M['reksio'], 0, 1), 46, r, 1.5, 9)
ISK = np.c_[_g, r.uniform(0, 6.28, 46)]


def samo(t, i):
    return ton(przestrzen(t, 1.35), 1.35, i)


if __name__ == '__main__':
    start('22-galaktyka', klatka, SEK, 6.8, samo, 'mglawica')
