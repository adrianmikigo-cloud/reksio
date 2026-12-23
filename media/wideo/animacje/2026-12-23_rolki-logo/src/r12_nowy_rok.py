"""12 Nowy Rok: iskry na niebie odliczają 3, 2, 1, wybuchają fajerwerki i układają się w logo."""
from silnik import *

SEK = 9.0
k, x, y = polozenie(.66, 700)
b = tlo('tlo_miasto-noca_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
NIEBO = 1 - prog(1215, 1340, yy)
b = b * (.38 * NIEBO + .80 * (1 - NIEBO))[..., None]
jas = b.mean(-1)
FAKT = np.clip(jas / (rozmyj(jas, 60) + 1e-3), .4, 2.)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
r = np.random.default_rng(2027)
N = 15000


def cel(m, n):
    """Punkty równomiernie w środku kształtu, z przewagą krawędzi."""
    d = odl(m)
    w = np.where(d > 0, .35 + 1.6 * np.exp(-np.clip(d, 0, None) / 5), 0).ravel()
    i = r.choice(len(w), n, p=w / w.sum())
    return np.c_[i % W + r.random(n), i // W + r.random(n)]


CYF = []
for z in ('3', '2', '1'):
    m, (a0, g0, c0, d0) = napis(z, {'3': 400, '2': 390, '1': 270}[z], W / 2, 420)
    P = cel(m, N)
    CYF.append(P[np.lexsort((P[:, 1] + r.normal(0, 60, N), np.round(P[:, 0] / 60)))])      # sąsiad zostaje sąsiadem
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
lit = M['reksio']
bia = np.maximum(np.maximum(np.clip(M['obwodka'] - M['tarcza'], 0, 1) * (1 - lit), M['fight-team']), M['piesci-biale'] * (1 - lit))
cze = np.maximum(np.maximum(M['ring'] * (1 - M['obwodka']), lit), M['piesci-czerwone'] * (1 - lit))
nb = int(N * .46)
LG = np.r_[cel(bia, nb), cel(cze, N - nb)]
KL = np.r_[np.tile([1., .93, .82], (nb, 1)), np.tile([1., .09, .06], (N - nb, 1))]
o = r.permutation(N)
LG, KL = LG[o], KL[o]
ZL = np.array([1., .66, .26])
T = [.05, .95, 1.80, 2.62]                        # 3, 2, 1, wybuch
SR = np.array([540., 700.])
kat = r.uniform(0, 2 * math.pi, N)
v = np.sqrt(r.uniform(.05, 1, N)) * r.choice([900, 1500, 2100], N, p=[.3, .4, .3])
V = np.c_[np.cos(kat), np.sin(kat)] * v[:, None]
OP = r.uniform(0, .30, N)
FA, TE = r.random(N) * 6.28, r.uniform(5, 14, N)
SZ = r.normal(0, 1, (N, 2))


def poz(t):
    """Położenie iskier: cyfra -> cyfra -> cyfra -> wybuch -> logo."""
    if t < T[3]:
        j = 0 if t < T[1] else 1 if t < T[2] else 2
        if j == 0:
            u = wyj((t - T[0]) / .42 - .6 * OP)
            st = np.c_[540 + SZ[:, 0] * 30, 1330 + SZ[:, 1] * 20]
            p = st * (1 - u) + CYF[0] * u
        else:
            u = wyj((t - T[j]) / .40 - .8 * OP)
            luk = np.sin(np.pi * u) * 70
            p = CYF[j - 1] * (1 - u) + CYF[j] * u + SZ * luk
        return p + SZ[:, ::-1] * 1.1
    a = t - T[3]
    q = (1 - math.exp(-2.6 * a)) / 2.6
    w = CYF[2] * .25 + SR * .75 + V * q + np.array([0, 120.]) * a * a
    u = wyj((a - .62 - OP) / .95)
    return w * (1 - u) + LG * u + SZ * .5


def wyj(u):
    u = np.clip(u, 0, 1)
    u = u * u * (3 - 2 * u)
    return u[:, None] if np.ndim(u) else u


# pojedyncze rakiety: start, x, wysokość, kolor, liczba iskier, zasięg
RAK = [(2.62, 250, 420, (1., .75, .35), 420, 520), (2.95, 850, 330, (1., .12, .08), 420, 560), (3.45, 160, 250, (.95, .97, 1.), 380, 470), (3.9, 930, 560, (1., .70, .30), 360, 430),
       (4.75, 200, 300, (1., .12, .08), 420, 500), (5.35, 880, 260, (.95, .97, 1.), 420, 520), (6.15, 130, 470, (1., .70, .30), 380, 460), (6.75, 930, 400, (1., .12, .08), 420, 480), (7.6, 260, 260, (1., .75, .35), 420, 500)]
WYB = []
for t0, a, c, ko, n, z in RAK:
    f = r.uniform(0, 2 * math.pi, n)
    s = r.uniform(-1, 1, n)
    g = np.sqrt(1 - s * s)
    WYB.append((t0, a, c, np.array(ko), np.c_[np.cos(f) * g, s] * z * 2.6 * r.uniform(.86, 1.06, (n, 1)), r.uniform(.9, 1.7, n), r.random(n) * 6.28))
n1, R1 = napis('rok1', 470, 330, 1080)
n2, R2 = napis('rok2', 470, 330, 1200)
n3, R3 = napis('2027', 0 + 330, 800, 1096)
gy, gx = np.gradient(cv2.GaussianBlur(np.clip(odl(np.maximum(np.maximum(n1, n2), n3)), 0, 7), (0, 0), 1.3))
rel = np.clip(-.55 * gx - .75 * gy, -1, 1)
ZLO = (np.array([.86, .54, .18]) * (1 + .8 * rel)[..., None] + np.clip(rel, 0, 1)[..., None] ** 1.4 * np.array([1.1, .9, .55])).astype('float32') * 1.15


def klatka(t, i):
    buf = np.zeros((H, W, 3), 'float32')
    sw = np.zeros((H // 8, W // 8, 3), 'float32')
    # iskry główne ze smugą ruchu
    gas = 1 - .93 * float(prog(4.45, 5.3, t))
    na = min(1., max(t - T[0], 0) / .15) if t < 1 else 1.
    mig = (.45 + .55 * np.sin(FA + TE * t) ** 2) * na * gas
    ck = float(prog(3.0, 4.0, t))
    C = ZL * (1 - ck) + KL * ck
    if t < T[3]:
        C = np.tile(ZL, (N, 1)) * (1 + .9 * max(math.exp(-(t - q) / .12) if t >= q else 0 for q in T[:3]))
    elif t < T[3] + .4:
        C = C * (1 + 2.0 * math.exp(-(t - T[3]) / .12))
    p0, p1 = poz(t), poz(max(t - .022, 0))
    ns = 4 if np.abs(p0 - p1).mean() > 1.5 else 1
    for s in range(ns):
        p = p0 + (p1 - p0) * s / ns
        punkty(buf, p[:, 0], p[:, 1], C * (mig * .62 / ns ** .6)[:, None], np.full(N, 1.35))
    # fajerwerki w tle
    for t0, a, c, ko, U, zy, f in WYB:
        if t0 - .55 < t < t0:                      # rakieta leci w górę
            q = 1 - (t0 - t) / .55
            yr = 1330 + (c - 1330) * (1 - (1 - q) ** 1.8)
            for s in range(7):
                punkty(buf, np.array([a + 3 * math.sin(40 * t + s)]), np.array([yr + 9. * s]), np.array([[1., .75, .4]]) * (1.2 * (1 - s / 7)), np.array([2.4]))
        e = t - t0
        if 0 <= e < 1.75:
            for s in range(6):
                g = max(e - .020 * s, 0)
                q = (1 - math.exp(-2.6 * g)) / 2.6
                X, Y = a + U[:, 0] * q, c + U[:, 1] * q + 85 * g * g
                z = np.clip(1 - e / zy, 0, 1) ** 1.3 * (.6 + .4 * np.sin(f + 30 * e)) * (1 - s / 7)
                punkty(buf, X, Y, (ko * .8 + .2 * math.exp(-e / .2)) * z[:, None] * .95, np.full(len(U), 1.7))
            cv2.circle(sw, (int(a / 8), int(c / 8)), 22, [float(v_) for v_ in ko * 1.5 * math.exp(-e / .38)], -1)
    if t >= T[3]:
        cv2.circle(sw, (67, 87), 34, [float(v_) for v_ in ZL * 3.2 * math.exp(-(t - T[3]) / .30)], -1)
    ogolne = cv2.resize(cv2.GaussianBlur(sw, (0, 0), 26), (W, H)) * 1.5 + 5 * rozmyj(buf, 170)
    ob = b * (1 + 9 * ogolne * (.4 + .6 * NIEBO[..., None])) + ogolne * (NIEBO * FAKT * .040)[..., None]
    v_ = float(prog(4.05, 4.75, t))
    if v_ > 0:                                     # iskry zastygają w pełne logo
        ob = ob * (1 - kr * v_) + kol * v_ * (1 + .7 * gasnie(t, 4.5, .35, .15))
        ob += (rozmyj(kr[..., 0], 40) * (1 - kr[..., 0]) * .07 * v_)[..., None] * np.array([1., .7, .4], 'float32')
    ob += buf * 1.25 + .85 * rozmyj(buf, 5) + .95 * rozmyj(buf, 20)
    for m, (ra, rb, rc, rd), t0, dl in ((n1, R1, 4.75, .5), (n2, R2, 5.05, .5), (n3, R3, 5.45, .28)):
        p = (t - t0) / dl
        if p > 0:
            e = ra - 60 + (rc - ra + 170) * min(p, 1.05)
            mm = m * prog(0, 70, e - xx)
            s = 1.
            if m is n3:
                s = 1 + .35 * math.exp(-max(t - t0, 0) / .09)
                mm = cv2.warpAffine(m, cv2.getRotationMatrix2D(((ra + rc) / 2, (rb + rd) / 2), 0, s), (W, H)) * min(1, p * 3)
            bl = np.exp(-((xx + .5 * (yy - 1100) - (-300 + (t - 6.0) * 1100)) / 80) ** 2) if 6 < t < 8 else 0.
            ob = ob * (1 - .6 * rozmyj(mm, 9)[..., None]) * (1 - mm[..., None]) + (ZLO if s < 1.01 else np.array([.95, .62, .22], 'float32')) * (mm * (1 + .9 * bl + (1.2 * math.exp(-max(t - t0, 0) / .2) if m is n3 else 0)))[..., None]
            ob += (.10 * rozmyj(mm, 28))[..., None] * np.array([1., .62, .22], 'float32')
    ob = kamera(ob, 1.0 + .035 * t / SEK + .02 * gasnie(t, T[3], .2), cy=900)
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('12-nowy-rok', klatka, SEK, 7.0)
