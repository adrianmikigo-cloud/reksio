"""33 Tablica odlotów: klapki z literami przewracają się falą. Zamiast lotów są ciosy i kopnięcia, a na końcu logo."""
from PIL import ImageDraw, ImageFont

from silnik import *

SEK = 7.5
CW, CH, KOL, WIE = 40, 60, 27, 32                    # wielkość klapki, kolumny i wiersze
S = 2                                                # klapki rysowane w podwójnej rozdzielczości
r = np.random.default_rng(33)
FONT = ImageFont.truetype(str(TU.parents[4] / 'site/assets/fonts/Oswald-Bold.ttf'), 88)
ZN = ' ABCDEFGHIJKLMNOPRSTUWYZĆŁÓŚŻ0123456789'
CZ = np.array([.016, .016, .018], 'float32')
BI, CR = np.array([.86, .85, .82], 'float32'), np.array([.80, .035, .035], 'float32')


def litera(z, kol, tlo_):
    im = Image.new('L', (CW * S, CH * S))
    ImageDraw.Draw(im).text((CW * S / 2, CH * S / 2 + 31), z, 255, FONT, anchor='ms')
    a = np.asarray(im).astype('float32')[..., None] / 255
    return tlo_ * (1 - a) + kol * a


AT = [litera(z, BI, CZ) for z in ZN] + [litera(z, CR, CZ) for z in ZN] + [litera(' ', BI, CR), litera(' ', BI, BI * .9)]
AT = np.array(AT, 'float32')
NZ, CEL = len(ZN), 1000                              # CEL: klapka z kawałkiem logo
k, x, y = polozenie(.86, 870)
SW, KR = logo('reksio_logo_primary_ciemne-tlo', k * S, x * S, y * S, 1, W * S, H * S)
OBR = (CZ * (1 - KR) + SW).astype('float32')

RUCHY = ['LEWY PROSTY', 'PRAWY PROSTY', 'LEWY SIERPOWY', 'PRAWY SIERPOWY', 'PODBRÓDKOWY', 'LOW KICK', 'MIDDLE KICK', 'HIGH KICK', 'FRONT KICK', 'KOLANO', 'UNIK', 'BLOK', 'KONTRA', 'KLINCZ', 'OBROTÓWKA']
PLAN = np.zeros((WIE, KOL), int)
for n, s in enumerate(RUCHY):
    w = 1 + 2 * n
    for c, z in enumerate(f'{n + 1:02d}'):
        PLAN[w, 2 + c] = ZN.index(z) + NZ
    for c, z in enumerate(s):
        PLAN[w, 6 + c] = ZN.index(z)
    PLAN[w, 24] = 2 * NZ if n % 3 != 1 else 2 * NZ + 1


def losowe(n):
    """Klapki po drodze: litery, czasem czerwona albo biała."""
    a = r.integers(1, NZ, n) + NZ * (r.random(n) < .30)
    b = r.random(n)
    return np.where(b < .10, 2 * NZ, np.where(b < .14, 2 * NZ + 1, a))


def ruchy(etapy, pocz):
    """etapy: lista (start[w,k], koniec[w,k], cel[w,k]); zwraca czasy klapnięć i kolejne klapki."""
    T, I = [], []
    for w in range(WIE):
        for c in range(KOL):
            tt, ii = [], [pocz[w, c]]
            for a, b, cel in etapy:
                n = max(1, int(round((b[w, c] - a[w, c]) / .10)))
                tt += list(a[w, c] + (b[w, c] - a[w, c]) * np.arange(n) / n)
                ii += list(losowe(n - 1)) + [cel[w, c]]
            T.append(tt)
            I.append(ii)
    n = max(map(len, T))
    return np.array([a + [99.] * (n - len(a)) for a in T]), np.array([a + [a[-1]] * (n + 1 - len(a)) for a in I])


ww, kk = np.mgrid[0:WIE, 0:KOL].astype('float64')
dc = np.hypot((kk - 13) * CW, (ww - 14) * CH) / 1000
e1a = .02 + r.random((WIE, KOL)) * .05
e1b = .25 + .030 * kk + .035 * np.abs(ww - 13) + r.random((WIE, KOL)) * .15
e2a = 2.35 + .75 * dc + r.random((WIE, KOL)) * .15
e2b = 3.45 + 1.35 * dc + r.random((WIE, KOL)) * .55
fala = 5.55 + (kk * CW + ww * CH * .55) / 1000 * .62
logo_ = np.full((WIE, KOL), CEL)
T1, I1 = ruchy([(e1a, e1b, PLAN), (e2a, e2b, logo_), (fala, fala + .1, logo_)], losowe(WIE * KOL).reshape(WIE, KOL))
# pętla tła: trzy plansze liter, na końcu wraca pierwsza
P0 = np.where(r.random((WIE, KOL)) < .42, losowe(WIE * KOL).reshape(WIE, KOL), 0)
P1 = np.where(r.random((WIE, KOL)) < .42, losowe(WIE * KOL).reshape(WIE, KOL), 0)
g0, g1 = .2 + .9 * dc + r.random((WIE, KOL)) * .3, 3.2 + (kk * CW + ww * CH) / 3000 * 1.3 + r.random((WIE, KOL)) * .3
T2, I2 = ruchy([(g0, g0 + .5, P1), (g1, g1 + .5, P0)], P0)
FL = .105                                            # czas jednego klapnięcia


@njit(fastmath=True, cache=True)
def probka(AT, OBR, i, w, c, u, v):
    """Kolor klapki i w punkcie u, v (0..1 w obrębie klapki)."""
    if i >= 1000:
        px, py = (c + u) * CW * S - .5, (w + v) * CH * S - .5
        a, h, b = OBR, OBR.shape[0], OBR.shape[1]
    else:
        px, py = u * CW * S - .5, v * CH * S - .5
        a, h, b = AT[i], CH * S, CW * S
    ix, iy = min(b - 2, max(0, int(px))), min(h - 2, max(0, int(py)))
    fx, fy = min(1., max(0., px - ix)), min(1., max(0., py - iy))
    o0 = (a[iy, ix, 0] * (1 - fx) + a[iy, ix + 1, 0] * fx) * (1 - fy) + (a[iy + 1, ix, 0] * (1 - fx) + a[iy + 1, ix + 1, 0] * fx) * fy
    o1 = (a[iy, ix, 1] * (1 - fx) + a[iy, ix + 1, 1] * fx) * (1 - fy) + (a[iy + 1, ix, 1] * (1 - fx) + a[iy + 1, ix + 1, 1] * fx) * fy
    o2 = (a[iy, ix, 2] * (1 - fx) + a[iy, ix + 1, 2] * fx) * (1 - fy) + (a[iy + 1, ix, 2] * (1 - fx) + a[iy + 1, ix + 1, 2] * fx) * fy
    return o0, o1, o2


@njit(fastmath=True, cache=True)
def rysuj(buf, AT, OBR, ST, NO, FA, JAS, zoom, sx, sy, bl):
    """Każdy piksel sprawdza, na której klapce leży i jak bardzo jest ona przechylona."""
    h, w = buf.shape[:2]
    for j in range(h):
        for q in range(w):
            for s in range(4):
                X = (q + .25 + .5 * (s % 2) - w / 2) / zoom + sx
                Y = (j + .25 + .5 * (s // 2) - 850) / zoom + sy
                c, r_ = int(math.floor(X / CW)), int(math.floor(Y / CH))
                if c < 0 or r_ < 0 or c >= KOL or r_ >= WIE:
                    continue
                u, v = X / CW - c, Y / CH - r_
                ex, ey = min(u, 1 - u) * CW, min(v, 1 - v) * CH
                if ex < 1.6 or ey < 1.9 or (ex < 4 and ey < 4 and math.hypot(4 - ex, 4 - ey) > 2.6):
                    m = .0022
                    buf[j, q, 0] += m
                    buf[j, q, 1] += m
                    buf[j, q, 2] += m
                    continue
                a, b, f = ST[r_, c], NO[r_, c], FA[r_, c]
                z = abs(v - .5) * 2                              # 0 przy zawiasie, 1 na brzegu
                cs = math.cos(math.pi * f)
                sw = 1.
                if v < .5:
                    if f < .5 and z < cs:
                        zz = z / cs
                        o = probka(AT, OBR, a, r_, c, u, .5 - zz / 2)
                        sw = .55 + .45 * cs + .9 * (1 - cs) * cs
                    else:
                        o = probka(AT, OBR, b, r_, c, u, v)
                        if f < .5:
                            sw = .35 + .65 * f * 2
                else:
                    if f > .5 and z < -cs:
                        zz = z / -cs
                        o = probka(AT, OBR, b, r_, c, u, .5 + zz / 2)
                        sw = .62 - .38 * cs - .25 * (1 + cs)
                    else:
                        o = probka(AT, OBR, a if f < 1 else b, r_, c, u, v)
                        if f < 1:
                            sw = 1 - .55 * min(1., f * 1.3)
                gr = (1.10 - .16 * z) if v < .5 else (.80 + .16 * z)      # górna połówka łapie światło
                rant = .035 * math.exp(-((ey - 2.4) / .8) ** 2) * (1 if v < .5 else .3)
                if abs(v - .5) * CH < .9:
                    gr *= .18
                if abs(v - .5) * CH < 4.5 and ex < 3.4:                   # zawias
                    gr, rant = .3, .05
                g = JAS[j, q] * sw * gr
                p = rant * JAS[j, q] + bl[j, q] * (.5 + .5 * (1 - z)) * .06
                buf[j, q, 0] += o[0] * g + p + bl[j, q] * o[0] * .5
                buf[j, q, 1] += o[1] * g + p + bl[j, q] * o[1] * .5
                buf[j, q, 2] += o[2] * g + p + bl[j, q] * o[2] * .5
    buf /= 4


yy, xx = np.mgrid[0:H, 0:W].astype('float32')
JAS = (1.12 - .72 * prog(.25, 1.15, np.hypot((xx - 540) / 800, (yy - 780) / 1250))).astype('float32')
FAK = (1 + .10 * (szum(3, W, H, 14, 3) - .5)).astype('float32')


def stan(T, I, t):
    n = (T <= t).sum(1)
    s = np.maximum(n - 1, 0)
    j = np.arange(len(T))
    f = np.where(n > 0, np.clip((t - T[j, s]) / FL, 0, 1), 1.)
    a = np.where(n > 0, I[j, s], I[:, 0])
    b = np.where(n > 0, I[j, n], I[:, 0])
    return a.reshape(WIE, KOL), b.reshape(WIE, KOL), f.reshape(WIE, KOL)


def tablica(T, I, t, zoom, sx, sy, bl):
    b = np.zeros((H, W, 3), 'float32')
    rysuj(b, AT, OBR, *stan(T, I, t), JAS * FAK, zoom, sx, sy, bl.astype('float32'))
    return b + rozmyj(np.clip(b - .3, 0, None), 12) * .12


def klatka(t, i):
    z = 2.7 - 1.70 * float(prog(.75, 2.5, t)) + .035 * float(prog(5.0, 7.5, t))
    sx = 540 - 90 * (1 - float(prog(.75, 2.5, t))) + 10 * t * (1 - float(prog(.75, 2.5, t)))
    sy = 850 - 140 * (1 - float(prog(.75, 2.5, t)))
    bl = np.exp(-(((xx + .55 * yy) / 1000 - (t - 5.55) / .62 - .1) / .09) ** 2) * (5.4 < t < 7.2)
    return ton(tablica(T1, I1, t, z, sx, sy, bl), 1.35, i)


def samo(t, i):
    t = t % 6
    return ton(tablica(T2, I2, t, 1.0, 540, 850, 0 * xx), 1.35, i)


if __name__ == '__main__':
    start('33-tablica', klatka, SEK, 7.2, samo, 'tablica-odlotow')
