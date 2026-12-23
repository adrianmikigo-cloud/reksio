"""03 Pas mistrzowski: światło przesuwa się po złotej płaskorzeźbie i czerwonej emalii."""
from silnik import *

SEK = 6.5
PX, PY, PR = 541., 872., 336.                     # środek i promień pola na logo
baza = tlo('tlo_pas-mistrzowski_9x16.jpg')
lum = baza.mean(-1)
rel = np.clip(lum / (rozmyj(lum, 9) + .02) - 1, -.8, 1.2) * prog(.02, .10, rozmyj(lum, 6))
zloty = prog(.05, .16, baza[..., 0] - baza[..., 2]) * (baza[..., 1] > baza[..., 2] * 1.25)
polysk = cv2.GaussianBlur(zloty.astype('float32'), (0, 0), 1.2) + .035 * (1 - zloty)

# logo jako relief, liczone w podwójnej rozdzielczości (jak w grafice 17)
B = 860
lx, gy0 = round(PX - B / 2), round(PY - B / 2)
okno = np.s_[gy0:gy0 + B, lx:lx + B]
k = PR / 582
q = 2 * k
D = {i: odl(maska(sciezka(i), k, PX - lx - 590 * k, PY - gy0 - 532 * k, 2, B, B)) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}


def x2(a):
    return cv2.resize(a, (2 * B, 2 * B), interpolation=cv2.INTER_LINEAR)


blacha = x2(rozmyj(baza, 26)[okno])
blacha = blacha / blacha.max() * .95
szlif = cv2.GaussianBlur(np.random.default_rng(3).normal(size=(2 * B, 2 * B)).astype('float32'), (0, 0), sigmaX=15, sigmaY=.8)
szlif = 1 + .05 * szlif / szlif.std()
ob, re_, po = x2(baza[okno]), x2(rel[okno]), x2(polysk[okno])
L = np.array([-.55, -.66, .51], 'float32')


def aa(d):
    return np.clip(d + .5, 0, 1)


def cien(d, dx, dy, s, moc):
    global ob
    m = np.roll(rozmyj(aa(d), s), (round(dy * q), round(dx * q)), (0, 1))
    ob = ob * (1 - moc * m[..., None])


def zloto(d, faza, jas=1.):
    global ob, re_, po
    t = np.clip(d / (faza * q), 0, 1)
    h = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * faza * q, (0, 0), .35 * q)
    gy, gx = np.gradient(h)
    n = np.sqrt(gx * gx + gy * gy + 1)
    s = -gx / n * L[0] - gy / n * L[1] + L[2] / n
    r = s - L[2]
    kol = blacha * jas * szlif[..., None] * np.clip(1 + 2. * np.minimum(r, 0), .10, 1)[..., None]
    kol += np.clip(r, 0, 1)[..., None] ** 1.1 * np.array([1.25, .92, .42]) * 1.5
    a = aa(d)
    ob = ob * (1 - a[..., None]) + kol * a[..., None]
    re_ = re_ * (1 - a) + 1.7 * r * a
    po = po * (1 - a) + 1.15 * a


def emalia(d, kolor):
    global ob, re_, po
    ram = np.roll(rozmyj(np.clip(.5 - d, 0, 1), 2.6 * q), (round(2.4 * q), round(2 * q)), (0, 1))
    kol = np.array(kolor) * (1 - .75 * np.clip(ram * 1.3, 0, 1))[..., None]
    a = aa(d)
    ob = ob * (1 - a[..., None]) + kol * a[..., None]
    re_ = re_ * (1 - a)
    po = po * (1 - a) - .5 * a * (1 - ram)        # ujemny połysk = emalia: wąski, biały odblask


CZERW, CZARN = (.50, .008, .012), (.006, .006, .007)
cien(np.maximum(D['obwodka'], D['ring']), 7, 9, 7 * q, .72)
zloto(D['ring'] + 2.2 * q, 3.2, 1.05)
emalia(D['ring'] - 1.6 * q, CZERW)
cien(D['obwodka'], 4, 5, 4 * q, .6)
zloto(D['obwodka'], 9, 1.12)
emalia(D['tarcza'] + 2 * q, CZARN)
zloto(D['piesci-biale'] + .8 * q, 3, 1.35)
emalia(D['piesci-czerwone'] + 1.0 * q, (.72, .012, .015))
cien(D['reksio'] + 4 * q, 6, 8, 5 * q, .78)
zloto(D['reksio'] + 4.6 * q, 5.2, 1.18)
emalia(D['reksio'] - 1.6 * q, CZERW)
cien(D['fight-team'] + 2.6 * q, 3, 4, 3 * q, .6)
zloto(D['fight-team'] + 2.8 * q, 3, 1.18)
emalia(D['fight-team'] - .2 * q, CZARN)
for a, c in ((baza, ob), (rel, re_), (polysk, po)):
    a[okno] = cv2.resize(c.astype('float32'), (B, B), interpolation=cv2.INTER_AREA)
del D, ob, re_, po, blacha, szlif

yy, xx = np.mgrid[0:H, 0:W].astype('float32')
U = xx + .55 * (yy - PY)                          # oś przesuwania światła
# gwiazdki: najmocniej zwrócone ku światłu punkty złota, z dala od siebie
kand = (rel * (polysk > .8) * prog(.25, .6, lum + .3)).copy()
kand = cv2.GaussianBlur(kand.astype('float32'), (0, 0), 2)
GW = []
for _ in range(15):
    j = np.unravel_index(kand.argmax(), kand.shape)
    GW.append((int(j[1]), int(j[0])))
    cv2.circle(kand, GW[-1], 120, 0, -1)
r = 150
sy, sx = np.mgrid[-r:r + 1, -r:r + 1].astype('float32')
GWIAZDA = (np.exp(-np.abs(sy) / 1.4 - np.abs(sx) / 34) + np.exp(-np.abs(sx) / 1.4 - np.abs(sy) / 34) + .5 * np.exp(-(sx ** 2 + sy ** 2) / 60) + .06 * np.exp(-np.hypot(sx, sy) / 28))
rng = np.random.default_rng(12)
PYL = np.c_[rng.uniform(0, W, 90), rng.uniform(0, H, 90), rng.uniform(-14, 14, 90), rng.uniform(-34, -8, 90), rng.uniform(1.2, 3.6, 90), rng.uniform(0, 6.28, 90)]
PRZEJ = [(.05, 1.05, 230, .95), (1.75, 3.05, 150, 1.25), (4.35, 5.65, 150, 1.15)]     # start, koniec, szerokość, siła


def klatka(t, i):
    swiatlo = .020 + .980 * float(prog(.55, 1.9, t))
    o = baza * (swiatlo * (1 + .10 * math.sin(.9 * t) * rel))[..., None]
    zl = np.maximum(polysk, 0)
    em = np.maximum(-polysk, 0)
    for a, b, sz, si in PRZEJ:
        u = (t - a) / (b - a)
        if not -.25 < u < 1.25:
            continue
        s = -760 + 2600 * u * (1.1 - .1 * u)
        g = np.exp(-((U + 330 * np.clip(-rel, -1, 1) - s) / sz) ** 2)
        o += (si * g * zl * (.12 + 1.6 * np.clip(rel, 0, 1.2) + .55 * lum))[..., None] * np.array([1.35, .92, .34], 'float32')
        e = np.exp(-((U - s) / (sz * .42)) ** 2) + .5 * np.exp(-((U - s - sz) / (sz * .12)) ** 2)
        o += (si * e * em)[..., None] * np.array([.27, .24, .22], 'float32')
        for x, y in GW:
            m = math.exp(-((x + .55 * (y - PY) - s - 40) / 62) ** 2) * si
            if m > .02 and r < x < W - r and r < y < H - r:
                o[y - r:y + r + 1, x - r:x + r + 1] += (GWIAZDA * m * 1.5)[..., None] * np.array([1., .93, .74], 'float32')
    py = np.zeros((H // 2, W // 2), 'float32')
    for x, y, vx, vy, rr, f in PYL:
        X, Y = (x + vx * t + 12 * math.sin(t + f)) % W, (y + vy * t) % H
        cv2.circle(py, (int(X * 8), int(Y * 8)), int(rr * 8), float(.05 + .10 * max(0, math.sin(1.7 * t + f))), -1, cv2.LINE_AA, 4)
    o += cv2.resize(cv2.GaussianBlur(py, (0, 0), 1.4), (W, H))[..., None] * np.array([1., .78, .38], 'float32') * min(1, .4 + swiatlo)
    o += .10 * rozmyj(np.clip(o - .75, 0, 3), 22)
    kol = 1.5 * math.exp(-t / 2.4) * math.sin(2.1 * t + .6)      # pas lekko kołysze się po zawieszeniu
    o = kamera(o, 1.03 + .04 * t / SEK, obrot=kol * .8, cy=300)
    return ton(o, 1.35, i)


if __name__ == '__main__':
    film('03-pas-mistrzowski', klatka, SEK, 5.0)
