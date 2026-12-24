"""85 Pokos: dron nad łąką, zgrabiarka przejeżdża przez kadr i zostawia za sobą logo ułożone na polu.
Zdjęcie: ../zdjecia/grabie.jpg (strona firmy), obrócone o 90 stopni; kierunek jazdy zgodny z rzędami."""
from foto import *
from foto import _cache

SEK = 8.0
a = kolorki(foto('grabie'), 1.18, 1.05, .02, .74)
m = maskaz('grabie')
hh, ww = m.shape
# łąka bez maszyny: pas pola z prawej strony wchodzi w miejsce maszyny i jej cienia
xx = np.arange(ww, dtype='float32')[None] / FZ
yy = np.arange(hh, dtype='float32')[:, None] / FZ
cz = cv2.dilate(cv2.resize(m, (ww, hh)), np.ones((31, 31)))
cien = np.zeros_like(m)
cv2.rectangle(cien, (int(618 * FZ), int(20 * FZ)), (int(790 * FZ), int(560 * FZ)), 1, -1)
cien = np.maximum(cv2.GaussianBlur(cien, (0, 0), 12), cv2.GaussianBlur(cz, (0, 0), 6))
prz = np.roll(a, -round(300 * FZ), 1)
prz2 = np.roll(a, round(330 * FZ), 1)
mix = np.clip((xx - 640) / 160, 0, 1)[..., None]
lata = prz2 * (1 - mix) + prz * mix
lata *= (rozmyj(a, 60).mean((0, 1)) / lata.mean((0, 1)))
P = a * (1 - cien[..., None]) + lata * cien[..., None]
P = np.rot90(P, -1).copy()                           # góra zdjęcia -> prawa strona kadru
SKP = W / 630
hp = P.shape[0] / FZ
POLE = Warstwa(cv2.resize(P, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), np.ones((round(P.shape[0] * .6), round(P.shape[1] * .6)), 'float32'), FZ * .6, brzeg=False)

MR = np.rot90(m, -1).copy()
AR = np.rot90(a, -1).copy()
_cache['_g'] = AR
MASZ = wytnij('_g', m=MR)
del prz, prz2, mix, lata, AR, MR, P, a, cz, cien
_cache.clear()
# maszyna na obróconym zdjęciu: środek zgrabiarki
MX, MY = 630 - 300, 720                              # (x', y') = (630 - y, x)
DLX = 300 * SKP * 1.12                               # od środka do dziobu ciągnika

L = Logo(860, 540, 860)
CIEN = podklad(L, .40, 80)
C = L.cz('wszystko')
r = np.random.default_rng(85)
# logo ułożone z trawy: włókna wzdłuż jazdy modulują krycie i jasność
wl = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('float32'), (0, 0), sigmaX=9, sigmaY=.9)
wl /= wl.std()
wl2 = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('float32'), (0, 0), sigmaX=2.2, sigmaY=1.1)
wl2 /= wl2.std()
wl = wl * .6 + wl2 * .8
al = C[..., 3]
gz = cv2.GaussianBlur(al, (0, 0), 2.2)
TR = np.clip((gz - .5 + .16 * wl) * 5 + .5, 0, 1)
kol = np.where(al[..., None] > .02, C[..., :3] / np.maximum(al[..., None], .02), 0)
kol = cv2.dilate(kol.astype('float32'), np.ones((7, 7)))
TRAWA = np.dstack([kol * np.array([.86, .84, .66], 'float32') * np.clip(.74 + .20 * wl, .2, 1.1)[..., None] * TR[..., None], TR]).astype('float32')
gx = cv2.GaussianBlur(TR, (0, 0), 5)
SWR = cv2.warpAffine(gx, np.float32([[1, 0, 7], [0, 1, 13]]), (W, H))
SWR = np.clip(SWR - TR, 0, 1)

TA, TB = 0., 3.75
n = 5200
tw = r.uniform(TA - .5, TB, n)
YB = 860


def xm(t):
    """Środek maszyny w kadrze (układ logo)."""
    return 215 + (t - TA) / (TB - TA) * 1325


yw = YB + r.choice([-1, 1], n) * np.abs(r.normal(190, 90, n))
WI = Wiory(tw, xm(tw) - r.uniform(20, 330, n), yw, -r.uniform(60, 520, n), r.normal(0, 260, n), 86, graw=0, opor=3.2, rozm=(5, 19), zycie=1.0)
WI.sz *= .45
WI.c = (np.array([[.42, .50, .12], [.62, .60, .22], [.25, .36, .07], [.75, .72, .38]], 'float32')[r.integers(0, 4, n)] * .55)
PY = Pyl(70, 85, (1., .95, .7), .08, -30, 8)
WIN = winietaf(.42)
CH = cv2.resize(szum(4, 270, 480, 170, 3), (W, H))
CH = prog(.42, .75, CH).astype('float32')


def kam(t):
    """Kamera: najpierw nisko nad maszyną, potem w górę do całego kadru."""
    v = plynnie(t, .5, 4.0)
    z = 1.75 - .75 * v - .015 * plynnie(t, 4, 9)
    fx = xm(t) + 100
    x = (540 - fx) * (1 - v) * .9
    return z, x, (960 - YB) * (1 - v), 5 * (1 - v)


def widok(t, i, znak=True, masz=True, prz_=0.):
    z, x, y, ob_ = kam(t) if znak else (1.0, 0, 0, 0)
    M = cv2.getRotationMatrix2D((540, YB), ob_, z).astype('float32')
    M[:, 2] += (x * z, y)
    # pole
    zp = 1.10
    q = POLE.macierz(SKP * zp, 540, YB, 315, MY + 60 + prz_, 0, 0)
    poz = 0
    K = np.vstack([M, [0, 0, 1]]) @ np.vstack([q, [0, 0, 1]])
    ob = cv2.warpAffine(POLE.p[poz], K[:2].astype('float32'), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., :3]
    if znak:
        ob = ob * (1 - CIEN * plynnie(t, 3.4, 5.0))
        gr = np.clip((xm(t) - 60 - XX) / 130 + .25 * wl, 0, 1)
        d = plynnie(t, 4.2, 5.3)                      # trawa przechodzi w czyste białe logo
        cz_ = np.dstack([(TRAWA * (1 - d) + C * d) * gr[..., None], SWR * gr * .62])
        cz_ = cv2.warpAffine(cz_, M, (W, H), flags=cv2.INTER_LINEAR)
        ob = ob * (1 - cz_[..., 4:])
        ob = naloz(ob, cz_[..., :4])
    xm_ = xm(t)
    if masz and xm_ < 1700:
        s = SKP * 1.16
        k = MASZ.macierz(s, xm_, YB, MX, MY, .5 * math.sin(t * 9), 0)
        K = (np.vstack([M, [0, 0, 1]]) @ np.vstack([k, [0, 0, 1]]))[:2].astype('float32')
        w = cv2.warpAffine(MASZ.p[0], K, (W, H), flags=cv2.INTER_LINEAR)
        c = cv2.GaussianBlur(w[..., 3], (0, 0), 5)
        c = cv2.warpAffine(c, np.float32([[1, 0, 16 * z], [0, 1, 30 * z]]), (W, H))
        ob = naloz(ob * (1 - .55 * c[..., None]), w)
        wd = WI
        x0, y0, dd = wd.poz(t)
        ok = (dd > 0) & (dd < wd.z)
        if ok.any():
            X = M[0, 0] * x0 + M[0, 1] * y0 + M[0, 2]
            Y = M[1, 0] * x0 + M[1, 1] * y0 + M[1, 2]
            ob = ob.astype('float32').copy()
            wiory_rys(ob, X[ok], Y[ok], (wd.k0 + wd.vk * dd * .6)[ok], (wd.dl * z)[ok], (wd.sz * z)[ok], wd.c[ok].astype('float64'), np.clip((wd.z - dd) / .4, 0, 1)[ok])
    # cień chmury przesuwa się po polu
    ch = cv2.warpAffine(CH, np.float32([[1.7, 0, -500 + 60 * math.sin(t * 1.05)], [0, 1.7, -500 + 40 * math.cos(t * 1.05)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return ob * (1 - .26 * ch[..., None])


XX = np.mgrid[0:H, 0:W][1].astype('float32')


def klatka(t, i):
    ob = widok(t, i)
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


def tlo_(t, i):
    ob = widok(t, i, False, False, 30 * math.sin(t * 1.05))
    return wyj(PY.rys(ob.astype('float32').copy(), t) * WIN, i)


start('85-pokos', klatka, SEK, 6.8, tlo_, 'laka-z-drona')
