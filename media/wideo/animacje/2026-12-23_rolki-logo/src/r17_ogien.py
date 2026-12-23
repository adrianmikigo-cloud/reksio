"""17 Ogień: iskra zapala papier, płomień wypala go od środka i odsłania logo."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
pap = tlo('tlo_papier-pomiety_9x16.jpg')
beton = tlo('tlo_beton-ciemny_9x16.jpg') * winieta(.75) * .55
CIEN = rozmyj(kr[..., 0], 16)[..., None]
kr1 = kr[..., 0]

# mapa czasu spalania: odległość od iskry, poszarpana szumem, ogień chętniej idzie w górę
d = np.hypot((xx - 540) * 1.12, np.where(yy < 900, (yy - 900) * .74, (yy - 900) * .98))
n1, n2, n3 = szum(3, W, H, 420, 5), szum(4, W, H, 120, 5), szum(5, W, H, 26, 3)
T = .55 + 2.75 * (np.maximum(d + 460 * (n1 - .5) + 150 * (n2 - .5) + 26 * (n3 - .5), 0) / 860) ** .72
T = np.where(d < 60, np.minimum(T, .55 + d / 120), T).astype('float32')
T = cv2.GaussianBlur(T, (0, 0), 1.2)
gy, gx = np.gradient(cv2.GaussianBlur(T, (0, 0), 6))
PRED = 1 / np.clip(np.hypot(gx, gy), 1e-4, None)   # px na sekundę
PRED = np.clip(PRED, 120, 900)
PL = [np.pad(szum(20 + j, 1100, 1400, s, 5), ((0, H), (0, W)), mode='wrap') for j, s in enumerate((230, 110))]
FAL = szum(31, W, H, 34, 3)

r = np.random.default_rng(12)
ys, xs = np.nonzero((T < 4.4) & (r.random(T.shape) < .0009))
nr = len(xs)
IS = np.c_[xs, ys, r.normal(0, 90, nr), -r.gamma(3, 95, nr), T[ys, xs] + r.uniform(0, .25, nr), r.uniform(.6, 2.2, nr), r.gamma(2, .22, nr) + .15].astype('float64')
m2 = 90                                             # iskry unoszące się już po spaleniu papieru
IS2 = np.c_[r.uniform(0, W, m2), r.uniform(1000, 2000, m2), r.normal(0, 50, m2), -r.gamma(4, 70, m2), r.uniform(2.6, 7.2, m2), r.uniform(1.4, 3.2, m2), r.gamma(2, .2, m2) + .12]
IS = np.r_[IS, IS2]
# płatki popiołu
PO = [(r.uniform(0, W), r.uniform(200, 1700), r.normal(0, 40), r.uniform(-260, -60), r.uniform(1.0, 5.5), r.uniform(3, 9), r.uniform(0, 6.28), r.normal(0, 3)) for _ in range(90)]


def klatka(t, i):
    w = t - T                                       # wiek spalenia: <0 papier jeszcze jest
    px = w * PRED                                   # ta sama wartość w pikselach od czoła
    # papier: brązowieje i ciemnieje przed czołem
    br = prog(-150, -12, px)[..., None]
    P = pap * (.62 + .1 * math.sin(.9 * t)) * (1 - br * np.array([.62, .80, .92], 'float32'))
    cz = prog(-30, 2, px + 14 * (FAL - .5))[..., None]
    P = P * (1 - .97 * cz)
    og = np.exp(-(np.maximum(T - t, 0) * PRED / 240) ** 1) * (T > t)
    P = P + pap * (og * .85 * (1 - np.exp(-t * 3)))[..., None] * np.array([1., .46, .12], 'float32') * (1 - cz)
    # pod spodem: beton i logo oświetlone ogniem
    zar = np.exp(-((px + 3) / 7) ** 2) * (.55 + .9 * FAL)
    zr = float(np.clip((zar > .3).mean() * 40, 0, 1))
    sw = rozmyj((zar * 9).astype('float32'), 110)[..., None]
    pal = 1 - float(prog(3.7, 5.2, t))
    bl = .72 + .28 * PL[0][int(120 * t), 300]
    osw = 1 - .50 * pal
    D = beton * (.75 + .25 * float(prog(3, 5, t))) * (1 - .8 * CIEN) + beton * sw * np.array([5., 1.9, .5], 'float32') * bl
    D = D * (1 - kr) + kol * (osw + np.clip(sw * np.array([1.1, .55, .25], 'float32'), 0, .5) * bl * pal)
    dz = prog(-1.5, 1.5, px)[..., None]
    kraw = rozmyj((px < 0).astype('float32'), 10)[..., None]
    ob = P * (1 - dz) + D * dz * (1 - .55 * kraw)
    # żarząca się krawędź
    ob += (zar * 2.6)[..., None] * np.array([1.9, .55, .08], 'float32')
    ob += (np.exp(-((px + 1) / 2.6) ** 2) * 1.9)[..., None] * np.array([2., 1.15, .4], 'float32')
    # drobny żar dopalający się w zwęglonym pasie
    ob += (prog(.72, .95, FAL) * np.exp(-((px + 14) / 13) ** 2) * 2)[..., None] * np.array([1.5, .3, .03], 'float32')
    # płomienie: czoło ognia ciągnięte w górę przez szum
    f1 = PL[0][int(620 * t) % 1400:, 60:][:H, :W]
    f2 = PL[1][int(980 * t) % 1400:, 210:][:H, :W]
    zr_ = cv2.resize(np.exp(-((px + 6) / 22) ** 2).astype('float32'), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    slup = np.zeros_like(zr_)
    for j, wys in enumerate((0, 7, 15, 25, 37, 51)):
        slup = np.maximum(slup, np.roll(zr_, -wys, 0) * (1 - j * .155) * (1 if wys == 0 else 1))
    slup = cv2.resize(cv2.GaussianBlur(slup, (0, 0), 3.2), (W, H), interpolation=cv2.INTER_LINEAR)
    fl = np.clip(slup * 1.75 - .30 - 1.15 * (1 - (.6 * f1 + .4 * f2)) + .28, 0, 1)
    fl = fl * float(prog(.45, .9, t))
    prz = 1 - .55 * kr1 * dz[..., 0]                # płomień nie zasłania odsłoniętego znaku
    fl = fl * prz
    ob = ob * (1 - .5 * np.clip(fl * 1.4, 0, 1))[..., None] + np.dstack([3.4 * fl ** 1.1, 1.55 * fl ** 1.9, .5 * fl ** 3.6])
    # popiół
    war = np.zeros((H, W), 'uint8')
    for a, b, vx, vy, t0, g, f, om in PO:
        q = t - t0
        if 0 < q < 3:
            X, Y = a + vx * q + 24 * math.sin(2 * q + f), b + vy * q
            e = f + om * q
            cv2.ellipse(war, (int(X * 16), int(Y * 16)), (int(g * 16), int(g * 16 * abs(math.cos(2 * e)) * .6 + 12)), math.degrees(e), 0, 360, int(200 * min(q * 4, 1) * min(1, 3 - q)), -1, cv2.LINE_AA, 4)
    wa = (war.astype('float32') / 255)[..., None] * (1 - .8 * kr)
    ob = ob * (1 - wa) + wa * .03
    if t < .75:                                     # iskra przed zapłonem
        q = t / .55
        e = min(q * 6, 1) * (1 - float(prog(.55, .75, t)))
        X, Y = 540 + 330 * (1 - min(q, 1)) ** 1.5, 900 - 640 * (1 - min(q, 1)) ** 1.2
        g = np.hypot(xx - X, yy - Y)
        ob += (e * (3.2 * np.exp(-(g / 9) ** 2) + .55 * np.exp(-g / 60)))[..., None] * np.array([1.5, .75, .25], 'float32')
    b = np.zeros((H, W, 3), 'float32')
    iskry(b, IS, t, -60., .9, .035, 1.1)
    ob += (b + rozmyj(b, 6) * 3) * (1 - .6 * kr * dz)
    ob += .10 * rozmyj(np.clip(ob - .8, 0, 5), 12) + .16 * rozmyj(np.clip(ob - .8, 0, 5), 46)
    drg = 3.0 * pal
    ob = kamera(ob, 1.06 - .035 * min(t / SEK, 1), drg * math.sin(3.1 * t), drg * math.cos(2.3 * t))
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('17-ogien', klatka, SEK, 6.8)
