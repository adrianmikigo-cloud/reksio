"""11 Święta: lampki zapalają się na gałązkach i wokół tarczy, pada śnieg, pojawia się napis „Wesołych Świąt”."""
from silnik import *

SEK = 8.5
k, x, y = polozenie(.66, 760)
las = tlo('tlo_swieta-galazki_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
r = np.random.default_rng(25)
CIEP, CZW = np.array([1., .62, .22]), np.array([1., .10, .06])

# lampki na gałązkach: tylko tam, gdzie na zdjęciu jest zieleń
jas = rozmyj(las.mean(-1), 9)
L = []
for _ in range(9000):
    a, b = r.uniform(10, W - 10), r.choice([r.uniform(0, 470), r.uniform(1330, H - 10)])
    if jas[int(b), int(a)] > .020 and all((a - q[0]) ** 2 + (b - q[1]) ** 2 > 46 ** 2 for q in L):
        L.append((a, b))
    if len(L) > 150:
        break
L = np.array(L)
gal = np.c_[L, np.where(L[:, 1] < 700, .12 + L[:, 1] / 470 * .7, .55 + (H - L[:, 1]) / 600 * .7) + r.uniform(0, .15, len(L)), r.random(len(L)) < .22, np.full(len(L), 4.6)]
# łańcuch wokół tarczy
obw = maska(sciezka('obwodka'), k, x, y)
ox, oy = obrys(rozmyj((obw > .5).astype('float32'), 9) > .055, 27)
n = len(ox)
u = np.arange(n) / n
tk = 1.15 + 1.35 * np.minimum(2 * u, 2 - 2 * u)
lan = np.c_[ox, oy, tk, np.arange(n) % 4 == 0, np.full(n, 4.4)]
lit = cv2.dilate(np.maximum(maska(sciezka('reksio'), k, x, y), maska(sciezka('fight-team'), k, x, y)), np.ones((15, 15)))
wolne = lit[oy.astype(int), ox.astype(int)] < .1     # bez lampek na literach
lan, u = lan[wolne], u[wolne]
P = np.r_[gal, lan]
FAZ, TEM = r.random(len(P)) * 6.28, r.uniform(1.2, 3.2, len(P))
CP = np.where(P[:, 3:4] > 0, CZW * 1.1, CIEP)
czy_l = np.arange(len(P)) >= len(gal)
# drucik pod łańcuchem
drut = np.zeros((H, W), 'uint8')
cv2.polylines(drut, [np.round(np.c_[ox, oy + 2.5 * np.sin(np.arange(n) * math.pi)] * 16).astype('int32')], True, 255, 2, cv2.LINE_AA, 4)
drut = drut.astype('float32') / 255 * (1 - np.maximum(kr[..., 0], lit))

nap, (na, nb, nc, nd) = napis('swieta', 840, W / 2, 1160)
dn = odl(nap)
gy, gx = np.gradient(cv2.GaussianBlur(np.clip(dn, 0, 7), (0, 0), 1.3))
rel = np.clip(-.55 * gx - .75 * gy, -1, 1)
ZLOTO = (np.array([.82, .50, .16]) * (1 + .9 * rel)[..., None] + np.clip(rel, 0, 1)[..., None] ** 1.4 * np.array([1.1, .9, .55])).astype('float32') * 1.1
nbl = [rozmyj(nap, 7), rozmyj(nap, 30)]
iskx = np.nonzero(nap > .5)
IS = r.integers(0, len(iskx[0]), 170)
IS = np.c_[iskx[1][IS], iskx[0][IS]].astype('float64')

# śnieg w trzech planach
SN = [(r.uniform(0, W, m), r.uniform(0, H, m), r.uniform(v * .7, v * 1.3, m), r.uniform(0, 6.28, m), r.uniform(a, b, m), j)
      for m, v, a, b, j in ((260, 62, .9, 1.7, .16), (120, 120, 1.7, 3.0, .26), (26, 230, 6, 13, .055))]


def klatka(t, i):
    a = t - P[:, 2]
    I = np.clip(a / .12, 0, 1) * (1 + 1.6 * np.exp(-np.clip(a, 0, None) / .16)) * (a > 0)
    I = I * (.72 + .28 * np.sin(FAZ + TEM * t))
    if t > 6.3:                                    # łańcuch na koniec biega światłem dookoła
        faz = (np.r_[np.zeros(len(gal)), u] * 6 - (t - 6.3) * 1.6) % 1
        I = np.where(czy_l, I * (.55 + 1.1 * np.exp(-((faz - .5) / .16) ** 2)), I)
    buf = np.zeros((H, W, 3), 'float32')
    punkty(buf, P[:, 0], P[:, 1], CP * I[:, None] * 1.9, P[:, 4])
    bia = np.zeros((H, W, 3), 'float32')
    punkty(bia, P[:, 0], P[:, 1], np.array([1., .9, .7]) * I[:, None] * 1.6, P[:, 4] * .48)
    sw = 6.5 * rozmyj(buf, 60) + 9 * rozmyj(buf, 170)
    ob = las * (.16 + 1.9 * sw + 2.2 * rozmyj(buf, 24))
    ob += np.array([.0012, .0020, .0022], 'float32') + .05 * rozmyj(buf, 170)
    ob += (drut * .10)[..., None] * (np.array([.2, .35, .2], 'float32') * .25 + sw * .8)
    # logo: podświetla je łańcuch, potem pełne kolory
    v = float(prog(2.35, 3.0, t))
    lam = min(1, max(0, (t - 1.2) / 1.4))
    s = 1 + .05 * math.exp(-max(t - 2.35, 0) / .16) * (t > 2.35)
    M = cv2.getRotationMatrix2D((W / 2, 760), 0, s)
    kk, rr = cv2.warpAffine(kol, M, (W, H), flags=cv2.INTER_CUBIC), cv2.warpAffine(kr, M, (W, H), flags=cv2.INTER_CUBIC)[..., None]
    ob = ob * (1 - rr) + np.maximum(kk, 0) * (.006 + .10 * lam + sw * .5 * (1 - v)) * (1 - v) + np.maximum(kk, 0) * v * (1 + .5 * gasnie(t, 2.5, .3, .1))
    ob += buf + bia + .9 * rozmyj(buf, 9) + .8 * rozmyj(buf, 26)
    # napis pisze się od lewej
    p = (t - 3.25) / 1.35
    if p > 0:
        e = na - 60 + (nc - na + 160) * min(p, 1.05)
        m = nap * prog(0, 70, e - xx - .25 * (yy - nb))
        bl = np.exp(-((xx + .4 * (yy - nb) - (na - 300 + (t - 5.0) * 900)) / 70) ** 2) if 4.6 < t < 7 else 0.
        front = np.exp(-((e - 40 - xx - .25 * (yy - nb)) / 34) ** 2) * (p < 1.05)
        ob = ob * (1 - .55 * rozmyj(m, 9)[..., None])
        ob = ob * (1 - m[..., None]) + ZLOTO * m[..., None] * (1 + 1.4 * front + .9 * bl)[..., None]
        ob += (.10 * rozmyj(m, 30) + .5 * front * nbl[0])[..., None] * np.array([1., .62, .22], 'float32')
        g = np.clip((e - 40 - IS[:, 0]) / 60, 0, 1)
        mig = np.clip(np.sin(IS[:, 0] * 12.9 + 2.4 * t + IS[:, 1]), 0, 1) ** 14 * g * 1.5
        punkty(ob, IS[:, 0], IS[:, 1], mig[:, None] * np.array([1., .9, .7]), np.full(len(IS), 2.6))
    for j, (sx, sy, sv, sf, sr, ja) in enumerate(SN):
        X = (sx + 26 * np.sin(.7 * t + sf) + (12 + 8 * j) * t) % (W + 60) - 30
        Y = (sy + sv * t) % (H + 60) - 30
        ja2 = ja * (.45 + .55 * min(1, t / 1.5))
        punkty(ob, X, Y, np.repeat(ja2, len(X))[:, None] * np.array([.9, .95, 1.]), sr)
    ob = kamera(ob, 1.0 + .04 * t / SEK, cy=900)
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('11-swieta', klatka, SEK, 6.0)
