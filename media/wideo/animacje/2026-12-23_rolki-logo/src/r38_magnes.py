"""38 Magnes: czarna ciecz magnetyczna pełznie po blacie, jeży się kolcami i układa w logo. Na końcu spływa z czerwieni i bieli."""
from silnik import *

SEK = 7.8
k, x, y = polozenie()
M = {n: np.clip(m, 0, 1) for n, m in maski(k, x, y).items()}
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
rk = 1 - M['reksio']
SZ = szum(38, W, H, 330, 4)
SZ2 = szum(39, W, H, 130, 3)
SZX = szum(40, W, H, 90, 3)
SZK = cv2.resize(szum(41, W, 480, 46, 2)[:, :], (W, H), interpolation=cv2.INTER_CUBIC)      # podłużne zacieki

# ---------------------------------------------------------------- docelowa kałuża i rzeźba logo
D_ALL = odl(M['ALL'])
wyp = cv2.morphologyEx((D_ALL > -34).astype('uint8'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91)))
FI_L = cv2.GaussianBlur(odl(wyp.astype('float32')), (0, 0), 9)                    # odległość od brzegu kałuży z logo


def faza(m, sz, wys):
    d = np.clip(odl(m), 0, sz) / sz
    return wys * np.sqrt(1 - (1 - d) ** 2)


REL = faza(M['obwodka'] * rk, 12, 17) - faza(M['tarcza'] * rk, 7, 12)
REL = REL + faza(np.maximum(M['piesci-biale'], M['piesci-czerwone']) * rk, 4, 6)
REL = np.maximum(REL, faza(M['ring'] * (1 - M['obwodka']) * rk, 7, 13))
REL = np.maximum(REL, faza(M['reksio'], 11, 27))
REL = np.maximum(REL, faza(M['fight-team'], 8, 19)).astype('float32')
REL1, REL2 = cv2.GaussianBlur(REL, (0, 0), 1.3), cv2.GaussianBlur(REL, (0, 0), 7)
BIA, CZE = np.clip(M['BIA'], 0, 1)[..., None], np.clip(M['CZE'], 0, 1)[..., None]
KOLO = BIA * np.array([.80, .79, .77], 'float32') + CZE * np.array([.62, .020, .024], 'float32')
KRY = np.clip(BIA + CZE, 0, 1)
KX, KY = obrys((FI_L > 10).astype('float32'), 44)                                  # korona kolców dookoła logo
gx_, gy_ = cv2.Sobel(cv2.GaussianBlur(FI_L, (0, 0), 14), cv2.CV_32F, 1, 0), cv2.Sobel(cv2.GaussianBlur(FI_L, (0, 0), 14), cv2.CV_32F, 0, 1)
kn = np.c_[-gx_[KY.astype(int), KX.astype(int)], -gy_[KY.astype(int), KX.astype(int)]]
kn /= np.maximum(np.hypot(*kn.T), 1e-6)[:, None]


@njit(fastmath=True, cache=True)
def kolce(h, NX, NY, NZ, F, X, Y, A, S, OX, OY):
    """Kolce jako prawdziwe bryły: wklęsły profil, wierzchołek odchylony w rzucie o OX, OY. Bufor wysokości i normalne."""
    hh, ww = h.shape
    for n in range(X.shape[0]):
        a, s, ox, oy = A[n], S[n], OX[n], OY[n]
        if a < 3.:
            continue
        for j in range(max(0, int(Y[n] - s - 3 + min(0., oy))), min(hh - 1, int(Y[n] + s + 3 + max(0., oy))) + 1):
            for i in range(max(0, int(X[n] - s - 3 + min(0., ox))), min(ww - 1, int(X[n] + s + 3 + max(0., ox))) + 1):
                dx, dy = i - X[n], j - Y[n]
                q, naj, traf, gora = 1., 1e9, False, 1.
                for m in range(27):                                               # od wierzchołka w dół: pierwsze trafienie widać
                    q = 1. - (m / 26.) ** 1.3
                    f = math.sqrt((dx - ox * q) ** 2 + (dy - oy * q) ** 2) - s * (1 - q) ** 1.55 - .7
                    naj = min(naj, f)
                    if f <= 0:
                        traf = True
                        break
                    gora = q
                F[j, i] = max(F[j, i], .5 - naj)
                if not traf:
                    continue
                dol = q
                for _ in range(4):
                    q = .5 * (gora + dol)
                    if math.sqrt((dx - ox * q) ** 2 + (dy - oy * q) ** 2) - s * (1 - q) ** 1.55 - .7 <= 0:
                        dol = q
                    else:
                        gora = q
                q = dol
                z = q * a
                if z <= h[j, i]:
                    continue
                ex, ey = dx - ox * q, dy - oy * q
                d = math.sqrt(ex * ex + ey * ey) + 1e-4
                st = 1.55 * s * (1 - q) ** .55 + .8
                nn = 1 / math.sqrt(a * a + st * st)
                h[j, i] = z
                NX[j, i], NY[j, i], NZ[j, i] = ex / d * a * nn, ey / d * a * nn, st * nn


def pudlo(rx, ry, cx, cy, a, b, mk=.05):
    u, v = np.abs(rx - cx) - a, np.abs(ry - cy) - b
    return prog(mk, -mk, u) * prog(mk, -mk, v)


def otoczenie(rx, ry, t):
    """Studio odbite w cieczy: duży softbox, czerwony pas, chłodna listwa."""
    d = .10 * math.sin(t * 1.0472)
    E = (pudlo(rx, ry, -.42 + d, -.52, .27, .15) * 2.3 + pudlo(rx, ry, .36 + d, -.74, .20, .045) * 1.1)[..., None] * np.array([1., .98, .95], 'float32')
    E += (pudlo(rx, ry, .70 - d, .10, .075, .42) * 1.9)[..., None] * np.array([1., .045, .05], 'float32')
    E += (pudlo(rx, ry, -.05 + d, .76, .46, .05) * .75)[..., None] * np.array([.55, .75, 1.], 'float32')
    q = np.hypot(rx, ry)
    E += (.030 * prog(.7, 1., q) + .006 + .17 * prog(.25, -.95, ry + .35 * rx) * prog(.1, .5, q))[..., None]
    return E


BLAT = (.47 * np.exp(-np.hypot((xx - 420) / 1050, (yy - 620) / 1350) ** 2) + .05)[..., None] * np.array([1., .985, .96], 'float32')
BLAT = BLAT * (1 + .05 * (SZ - .5) + .035 * (szum(50, W, H, 7, 2) - .5))[..., None]
VX, VY = (xx - 540) / 3100, (yy - 900) / 3100
n_ = np.arange(1, 330)
FIL = np.c_[np.sqrt(n_ - .5), n_ * 2.399963]


def rysuj(t, i, fi, KOL, u_logo, spl, zoom, rel=None):
    """fi: odległość od brzegu kałuży; KOL: lista kolców; u_logo: 0..1 rzeźba logo; spl: ile czerni spłynęło."""
    h = (30 * (1 - np.exp(-np.clip(fi, 0, None) / 17))).astype('float32')
    hk, kx, ky, kz, kf = (np.zeros((H, W), 'float32') for _ in range(5))
    kolce(hk, kx, ky, kz, kf, *[np.ascontiguousarray(a, dtype='float64') for a in KOL])
    ma = np.maximum(prog(-1.2, 1.2, fi), np.clip(kf, 0, 1))
    if u_logo is not None:
        h = h + (REL2 * (1 - u_logo) + REL1 * u_logo) * np.minimum(u_logo * 1.5, 1)
    h += 1.6 * np.sin(np.clip(fi, 0, 200) / 13 - t * 7.3304) * np.exp(-np.clip(fi, 0, None) / 60) * (fi > 0)
    h = cv2.GaussianBlur(h.astype('float32'), (0, 0), 1.0)
    if spl is not None:                                                            # wałek cieczy na brzegu spływu
        h = h + 7 * np.exp(-((spl) / 13) ** 2) * KRY[..., 0]
    hx, hy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1 / np.sqrt(1 + (hx * hx + hy * hy) * 1.0)
    nx, ny = -hx * nz, -hy * nz
    w = prog(1, 16, hk)                                                            # kolec wyrasta gładko z kałuży
    nx, ny, nz = nx * (1 - w) + kx * w, ny * (1 - w) + ky * w, nz * (1 - w) + kz * w
    n1 = 1 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6)
    nx, ny, nz = nx * n1, ny * n1, nz * n1
    vz = 1.
    dt = nx * -VX + ny * -VY + nz * vz
    rx, ry = 2 * dt * nx + VX, 2 * dt * ny + VY
    E = otoczenie(rx, ry, t)
    fre = (.42 + .58 * (1 - np.clip(nz, 0, 1)) ** 2)[..., None]
    cie = cv2.GaussianBlur(np.array([.0032, .0034, .0042], 'float32') + np.minimum(E * fre * .95, 1.8) * (1 - .55 * np.exp(-hk / 22) * w)[..., None], (0, 0), .55)
    if spl is not None:
        od = prog(-3, 3, spl)[..., None] * KRY
        rozp = np.clip(.80 + .42 * (nx * -.45 + ny * -.62), .25, 1.4)[..., None]
        kol = KOLO * rozp * 1.12 + np.minimum(E, 1.4) * .16
        cie = cie * (1 - od) + kol * od
    c1 = cv2.GaussianBlur(ma, (0, 0), 6)
    c2 = rozmyj(ma, 42)
    bl = BLAT * (1 - .55 * np.roll(np.roll(c1, 6, 0), 5, 1) - .40 * np.roll(np.roll(c2, 34, 0), 26, 1))[..., None]
    ob = bl * (1 - ma[..., None]) + cie * ma[..., None]
    ob += rozmyj(np.clip(ob - .9, 0, 3), 8) * .22
    return ton(kamera(ob, zoom), 1.55, i)


def kleks(t, mx, my, R, amp, obr=None):
    """Kałuża wędrująca za magnesem: brzeg i kolce ułożone w spiralę."""
    an = np.arctan2(yy - my, xx - mx)
    fi = R * (1 + .035 * np.sin(3 * an + 2.0944 * t) + .022 * np.sin(5 * an - 3.1416 * t)) - np.hypot(xx - mx, yy - my)
    c = 37.
    r_, a_ = FIL[:, 0] * c, FIL[:, 1] + (.22 * t if obr is None else obr)
    X, Y = mx + r_ * np.cos(a_), my + r_ * np.sin(a_)
    wz = prog(2, 46, R - r_)
    A = amp * 122 * wz * (.86 + .14 * np.sin(t * 6.2832 - r_ / 42)) * (.72 + .28 * np.exp(-(r_ / (R * .75)) ** 2))
    o = (.10 + .95 * np.sqrt(np.clip(r_ / 300, 0, 1.6))) * A
    return fi, X, Y, A, (34 + 5 * r_ / 300) * (.45 + .55 * wz), np.cos(a_) * o, np.sin(a_) * o


def klatka(t, i):
    u = wyjscie(t, -.5, 1.55)
    mx = 860 + (540 - 860) * u + 150 * math.sin(u * math.pi) * -1
    my = 1560 + (820 - 1560) * u
    R = 325 + 115 * float(prog(1.35, 2.55, t))
    amp = (.70 + .30 * math.sin(t * 4.2)) * (1 - float(prog(.6, 1.4, t))) + float(prog(.6, 1.4, t)) * (1 + .14 * math.sin(max(t - 1.4, 0) * 5))
    fi, X, Y, A, S, OX, OY = kleks(t, mx, my, R, amp)
    ul = None
    if t > 2.5:
        q = float(prog(2.55, 3.75, t))
        lok = np.clip(q * 1.5 - .5 * SZ, 0, 1)
        lok = lok * lok * (3 - 2 * lok)
        fi = fi * (1 - lok) + FI_L * lok
        A = A * (1 - prog(2.6, 3.5, t + .25 * np.cos(FIL[:, 1] * 3)))
        ul = prog(0, 1, (t - 2.95 - .35 * SZ2) / 1.0)
    KOL = [X, Y, A, S, OX, OY]
    if t > 3.0:
        nr = np.arange(len(KX))
        w = np.clip((t - 3.1 - .35 * np.abs(np.sin(nr * 2.4))) / .75, 0, 1.6)
        g = np.where(w < 1, 1 - (1 - np.minimum(w, 1)) ** 3, 1.) + .28 * np.exp(-((w - .75) / .2) ** 2)
        g = g * (w > 0) * (1 + .15 * np.sin(t * 3.4 - nr * 2 * math.pi * 5 / len(nr)))
        roz = .80 + .35 * ((nr * 7) % 5) / 4
        KOL = [np.r_[a, b] for a, b in zip(KOL, (KX, KY, 74 * g * roz, np.full(len(KX), 25.), kn[:, 0] * 92 * g * roz, kn[:, 1] * 92 * g * roz))]
    spl = None
    if t > 4.0:
        fr = 380 + 1010 * float(prog(4.05, 5.65, t)) ** 1.1
        spl = (fr - yy - 210 * (SZK - .45) - 60 * (SZX - .5)).astype('float32')
    return rysuj(t, i, fi.astype('float32'), KOL, ul, spl, 1 + .035 * float(prog(3.6, 7.8, t)) + .05 * (1 - wyjscie(t, 0, 2.4)))


def samo(t, i):
    """Pętla: sama ciecz krąży za magnesem i faluje kolcami."""
    w = 2 * math.pi * t / 6
    fi, X, Y, A, S, OX, OY = kleks(t, 540 + 90 * math.cos(w), 930 + 150 * math.sin(w), 385 + 25 * math.sin(2 * w), .92 + .2 * math.sin(2 * w + 1), .4 * math.sin(w))
    return rysuj(t, i, fi.astype('float32'), [X, Y, A, S, OX, OY], None, None, 1.)


if __name__ == '__main__':
    start('38-magnes', klatka, SEK, 7.2, samo, 'ciecz-magnetyczna')
