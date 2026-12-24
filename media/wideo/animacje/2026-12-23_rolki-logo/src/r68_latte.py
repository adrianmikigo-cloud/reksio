"""68 Latte: mleko, czekolada i syrop wirują w filiżance, aż wzór się rozkręca i zostaje logo na piance."""
from silnik import *

SEK = 8.0
TLO = tlo('tlo_kawa_9x16.jpg')
CX, CYK, RK = 542., 804., 424.
KROKI = 90
k, x, y = polozenie(.625, 810, CX)
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
rr = np.hypot(xx - CX, yy - CYK)
KAWA = prog(RK - 2, RK - 16, rr)
# rysunek na piance: 0 pianka mleczna, 1 syrop, 2 czekolada
otok = cv2.GaussianBlur(cv2.dilate(M['ALL'], np.ones((13, 13))), (0, 0), 3)
CZEK = np.maximum(M['CZA'], M['fight-team'])
RYS = np.dstack([np.maximum(otok, M['BIA']), M['CZE'], CZEK]).astype('float32')
gx, gy = np.mgrid[0:H // 4, 0:W // 4].astype('float32')[::-1]
rg = np.hypot(gx * 4 - CX, gy * 4 - CYK) / RK
BRZEG = np.clip(1 - rg * rg, 0, 1).astype('float32') ** 1.5
MAPA = mapy_ruchu(KROKI, 681, 8.5, 0., ((300, .8), (130, .9), (60, .45)), brzeg=BRZEG)
PIANA, SYROP, CZ = (np.float32(c) ** 2.2 * 1.15 for c in ([.95, .87, .75], [.74, .13, .13], [.21, .115, .075]))
r = np.random.default_rng(68)
# mikropęcherzyki
B = np.zeros((H, W), 'float32')
for a, n in ((1.2, 26000), (2.0, 5200), (3.4, 420)):
    P = np.zeros((H, W), 'float32')
    P[r.integers(0, H, n), r.integers(0, W, n)] = r.uniform(.4, 1, n)
    B += cv2.GaussianBlur(P, (0, 0), a) * a * a * 6.28 * .5
RELB = np.clip(cv2.Sobel(B, cv2.CV_32F, 1, 0) + cv2.Sobel(B, cv2.CV_32F, 0, 1), -1, 1) * .10
PARA = [szum(690 + i, 1400, 2300, 420, 4) for i in range(2)]
KRAW = prog(RK - 70, RK - 6, rr) * .55
SWIATLO = (1.10 - .30 * ((xx - CX) / RK * .7 + (yy - CYK) / RK * .7)).astype('float32')
OKO = prog(1.0, .25, rr / RK)


def wzor(RY, t, n, obrot, skret):
    """Rysunek przepuszczony przez wir (mocniejszy w środku) i drobne zawirowania."""
    th = obrot * prog(1.02, .80, rr / RK) + skret * np.exp(-(rr / RK / .55) ** 2) * KAWA
    c, s = np.cos(th).astype('float32'), np.sin(th).astype('float32')
    px, py = (xx - CX) * c - (yy - CYK) * s + CX, (xx - CX) * s + (yy - CYK) * c + CYK
    mx, my = mapa_w(MAPA, n)
    dx, dy = mx - xx, my - yy
    ax = cv2.remap(dx, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ay = cv2.remap(dy, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(RY, px + ax, py + ay, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def scena(RY, t, n, obrot, skret, sila=1.):
    q = wzor(RY, t, n, obrot, skret)
    q = cv2.GaussianBlur(q, (0, 0), .9 + 1.2 * min(n / 40, 1))
    pi, sy, cz = (np.clip(q[..., i:i + 1], 0, 1) * sila for i in range(3))
    baza = TLO
    a = baza * (1 - pi) + PIANA * SWIATLO[..., None] * pi
    a = a * (1 - sy) + SYROP * SWIATLO[..., None] * sy
    a = a * (1 - cz) + CZ * SWIATLO[..., None] * cz
    # brzegi rysunku lekko wypukłe, w piance pęcherzyki
    wys = cv2.GaussianBlur(q[..., 0] * .5 + q[..., 1] * .3 - q[..., 2] * .15, (0, 0), 2.2)
    rel = (cv2.Sobel(wys, cv2.CV_32F, 1, 0) + cv2.Sobel(wys, cv2.CV_32F, 0, 1)) * .20 + RELB * (.4 + .6 * q[..., 0])
    a = a * (1 + np.clip(rel, -.35, .45) * KAWA)[..., None]
    a = a * (1 - KRAW * KAWA)[..., None]
    a = TLO + (a - TLO) * KAWA[..., None]
    # para
    p = plyn(PARA[0], 60 + t * 18, 200 + t * 130) * plyn(PARA[1], 400 - t * 24, 100 + t * 90)
    p = np.clip(p - .22, 0, 1) * prog(1500, 500, yy) * prog(1.6, .5, np.abs(xx - CX) / 420)
    return a + np.float32([.55, .50, .46]) * (p * .42)[..., None]


def klatka(t, i):
    s = min(t / 5.2, 1)
    u = (1 - s) ** 1.75
    a = scena(RYS, t, (KROKI - 2) * (1 - s) ** 1.5, -2.6 * u, -8.6 * u)
    b = float(prog(5.1, 5.6, t) * (1 - prog(5.8, 6.9, t)))
    if b > 0:
        pas = np.exp(-(((xx + yy * .4) - 330 - 1100 * (t - 5.1) / 1.7) / 90) ** 2) * KAWA
        a = a + (.22 * b * pas)[..., None]
    z = 1.50 - .36 * float(prog(0, 5.2, t)) + .015 * max(t - 5.2, 0) / 2.8
    a = kamera(a, z, (W / 2 - CX) * (z - 1) * 1.2, 0, 7 * (1 - float(prog(0, 5.2, t))), CX, CYK)
    return ton(a, 1.35, i, .7)


# samo tło: krem i czekolada kręcą się w filiżance bez końca
sm = szum(695, W, H, 330, 3)
MIES = np.dstack([prog(.42, .60, sm), 0 * sm, prog(.60, .66, szum(696, W, H, 300, 3))]).astype('float32')


def samo(t, i):
    return ton(scena(MIES, t, 34 + 5 * math.sin(t * 1.05), -.9 * t, 5.5 + .55 * t, 1.), 1.35, i, .7)


start('68-latte', klatka, SEK, 7.4, samo, 'kawa-wir')
