"""07 Uderzenie: tarcza, nazwa i podpis wbijają się w beton. Pęknięcia, gruz, pył, wstrząs kadru."""
from silnik import *

SEK = 5.5
k, x, y = polozenie()
SX, SY = 540., 850.
caly = tlo('tlo_beton-ciemny_9x16.jpg')
pek = tlo('tlo_beton-pekniety_9x16.jpg')
# środek krateru w pliku: przesuwamy go pod tarczę
pek = kamera(pek, 1.12, 0, SY - 1000, cx=540, cy=1000)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
WIN = winieta(.6)
rob = np.hypot(xx - SX, yy - SY)

# tarcza bez liter nad sobą: osobny render, żeby pod napisem nie było dziury
zn_svg = re.search(r'<svg[^>]*>(.*)</svg>', PELNE, re.S)[1]


def warstwa(ids):
    p = ''.join(re.search(rf'<path id="{i}"[^>]*/>', zn_svg)[0] for i in ids)
    a = render(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><g transform="translate({x:.3f} {y:.3f}) scale({k:.6f})">{p}</g></svg>', W)
    c = a[..., 3:].astype('float32') / 255
    return np.concatenate([-np.log(1 - .97 * lin(a[..., :3].astype('float32') / 255)) / 1.35 * c, c], -1)


ids = re.findall(r'<path id="([^"]+)"', PELNE)
WAR = [warstwa([i for i in ids if i not in ('reksio', 'fight-team')]), warstwa(['reksio']), warstwa(['fight-team'])]
#        uderzenie, środek, czas lotu, skala startowa, siła
UD = [(.42, (540, 760), .34, 7.0, 1.0), (1.35, (540, y + 690 * k), .22, 4.2, .62), (1.95, (540, y + 930 * k), .18, 3.6, .42)]
CIEN = [rozmyj(w[..., 3], 12) for w in WAR]
CIEN2 = [rozmyj(w[..., 3], 34) for w in WAR]

r = np.random.default_rng(6)
# odłamki: x, y, vx, vy, obrót, prędkość obrotu, rozmiar, start, kształt
ODL = []
for (t0, (cx, cy), _, _, si), ile, rx, ry in zip(UD, (150, 70, 46), (330, 400, 260), (300, 60, 46)):
    for _ in range(ile):
        a = r.uniform(0, 2 * math.pi)
        v = r.gamma(2.6, 330) * si ** .5
        g = r.gamma(1.5, 6.5) + 2.5
        n = r.integers(4, 8)
        ks = np.c_[np.cos(np.sort(r.uniform(0, 6.28, n))), np.sin(np.sort(r.uniform(0, 6.28, n)))] * r.uniform(.6, 1.1, (n, 1))
        od = r.uniform(.45, 1.12)
        ODL.append((cx + rx * od * math.cos(a), cy + ry * od * math.sin(a), math.cos(a) * v * 1.35, math.sin(a) * v * 1.2 - 300, r.uniform(0, 6.28), r.normal(0, 7), g * r.uniform(.45, 1.5), t0 + r.uniform(-.01, .07), ks, r.uniform(.25, .75), r.uniform(.6, 1.7)))
# okruchy sypiące się później
for _ in range(60):
    ks = np.c_[np.cos(np.linspace(0, 5, 5)), np.sin(np.linspace(0, 5, 5))]
    ODL.append((r.uniform(150, 930), r.uniform(560, 1250), r.normal(0, 20), 0, 0, r.normal(0, 5), r.gamma(1.5, 2) + 1.2, r.uniform(1.0, 4.6), ks, r.uniform(.3, .7), 1.2))
PYL = [np.pad(szum(40 + j, 1200, 2400, 300, 5), ((0, H), (0, W)), mode='wrap') for j in range(2)]


def pyl(t, t0, cx, cy, si, j):
    """Kłąb pyłu: pierścień rozchodzi się, rzednie i opada."""
    a = t - t0
    if a <= 0 or a > 4:
        return None
    pr = 120 + 760 * si ** .5 * (1 - math.exp(-a / .42))
    s = 1 + .9 * (1 - math.exp(-a / .5))
    u, v = (xx - cx) / s, (yy - cy + 40 * a) / s
    n = cv2.remap(PYL[j], (u + 700 + 40 * j).astype('float32'), (v + 1300).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    d = np.hypot(xx - cx, (yy - cy) * 1.05) / pr
    m = np.exp(-((d - .62) / .36) ** 2) * np.clip(1.9 * n - .42, 0, 1)
    return m * min(a / .04, 1) * si * (.80 * math.exp(-a / .55) + .16 * math.exp(-a / 1.7))


def rzut(w, s, cx, cy, ob=0.):
    M = cv2.getRotationMatrix2D((cx, cy), ob, s)
    return cv2.warpAffine(w, M, (W, H), flags=cv2.INTER_LINEAR)


def skala(u, s0):
    """Lot od obiektywu do ściany: odległość maleje równomiernie, więc rozmiar gwałtownie spada."""
    return 1 / (1 / s0 + (1 - 1 / s0) * u ** 1.25)


def klatka(t, i):
    jest = [w[..., 3] for u, w in zip(UD, WAR) if t >= u[0]]      # pył jest głównie za tym, co już wisi
    PRZOD = np.maximum.reduce(jest) if jest else np.zeros((H, W), 'float32')
    a0 = t - UD[0][0]
    odk = np.zeros((H, W), 'float32')
    if a0 > 0:                                    # pęknięcia biegną od środka na zewnątrz
        pr = 260 + 1500 * (1 - math.exp(-a0 / .10))
        odk = 1 - prog(pr - 120, pr, rob)
    ob = (caly * (1 - odk[..., None]) + pek * odk[..., None]) * WIN * .92
    for j, ((t0, (cx, cy), lot, s0, si), w) in enumerate(zip(UD, WAR)):
        u = (t - (t0 - lot)) / lot
        if u <= 0:
            continue
        if u < 1:                                 # w locie: rozmycie ruchu z kilku pozycji
            acc = np.zeros((H, W, 4), 'float32')
            kr_ = 9
            for z in range(kr_):
                v = min(max(u + (z / kr_ - .5) * (.6 / FPS) / lot, .0), 1.)
                acc += rzut(w, skala(v, s0), cx, cy, (1 - v) * (-9, 4, -3)[j])
            acc /= kr_
            s = skala(u, s0)
            c = rzut(CIEN2[j], 1 + (s - 1) * .5, cx, cy + 60 * (s - 1)) * u ** 2
            ob = ob * (1 - .7 * c[..., None])
            kr_l = min(1., u * 4)
            ob = ob * (1 - acc[..., 3:] * kr_l) + acc[..., :3] * kr_l * (.55 + .45 * u)
        else:
            a = t - t0
            s = 1 + .035 * math.exp(-a / .07) * math.cos(a * 60)
            q = rzut(w, s, cx, cy) if a < .4 else w
            c1, c2 = CIEN[j], CIEN2[j]
            ob = ob * (1 - .62 * plyn0(c1, 7, 12)[..., None]) * (1 - .42 * plyn0(c2, 14, 26)[..., None])
            ob = ob * (1 - q[..., 3:]) + q[..., :3] * (1 + 1.1 * math.exp(-a / .10))
    # błysk uderzenia: światło przy krawędzi kontaktu
    for (t0, (cx, cy), _, _, si) in UD:
        e = gasnie(t, t0, .09, .012) * si
        if e > .01:
            g = np.exp(-(np.hypot((xx - cx) / 520, (yy - cy) / (430 if si == 1 else 170))) ** 2)
            ob += (g * e * .75 * (1 - .7 * PRZOD))[..., None] * np.array([1., .93, .84], 'float32')
    # gruz
    war = np.zeros((H, W, 4), 'uint8')
    for ox, oy, vx, vy, o0, om, g, t0, ks, sz, op in ODL:
        a = t - t0
        if a <= 0 or a > 2.6:
            continue
        q = (1 - math.exp(-op * a)) / op
        X, Y = ox + vx * q, oy + vy * q + 1150 * a * a
        if not (-40 < X < W + 40 and -40 < Y < H + 40):
            continue
        f = o0 + om * a
        R2 = np.array([[math.cos(f), -math.sin(f)], [math.sin(f), math.cos(f)]])
        P = ks @ R2.T * g * (1 + .5 * math.exp(-a * 3))
        for dx, dy, j in ((0, 0, sz * 150), (-.18 * g, -.24 * g, sz * 235)):
            m = .72 if j > sz * 200 else 1
            cv2.fillPoly(war, [np.round((P * m + (X + dx, Y + dy)) * 16).astype('int32')], (int(j), int(j * .98), int(j * .95), 255), cv2.LINE_AA, 4)
    wa = war.astype('float32') / 255
    ob = ob * (1 - wa[..., 3:]) + lin(wa[..., :3]) * .9 * wa[..., 3:]
    for j, (t0, (cx, cy), _, _, si) in enumerate(UD):
        p = pyl(t, t0, cx, cy, si, j % 2)
        if p is not None:
            p = np.clip(p, 0, .92)[..., None] * (1 - .62 * PRZOD[..., None])
            ob = ob * (1 - p) + p * np.array([.44, .425, .40], 'float32')
    dx = dy = ob_ = 0.
    zo = 1.045 - .02 * min(t / SEK, 1)
    for t0, _, _, _, si in UD:                    # wstrząs gaśnie jak sprężyna
        a = t - t0
        if a > 0:
            e = si * math.exp(-a / .17)
            dx += 34 * e * math.sin(61 * a + 1)
            dy += 40 * e * math.cos(53 * a)
            ob_ += 1.1 * e * math.sin(47 * a)
            zo += .035 * e
    ob = kamera(ob, zo, dx, dy, ob_)
    return ton(ob, 1.35, i)


def plyn0(m, dx, dy):
    return cv2.warpAffine(m, np.array([[1, 0, dx], [0, 1, dy]], 'float32'), (W, H))


if __name__ == '__main__':
    film('07-uderzenie', klatka, SEK, 5.2)
