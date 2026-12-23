"""40 Kulki (niespodzianka): tysiące kulek spada, miesza się w wirze i osiada. Dopiero wtedy widać, że to logo.

Ruch to prawdziwa symulacja zderzeń. Każda kulka dostaje kawałek obrazu z miejsca, w którym na końcu się zatrzyma.
"""
from silnik import *

SEK = 8.0
N, SUB, ITER = 17900, 5, 7
r = np.random.default_rng(40)
R = r.uniform(4.7, 6.1, N).astype('float64')
X0, X1, POD = -4., W + 4., H + 6.


@njit(fastmath=True, cache=True)
def wiry(x, y, W3):
    """Prędkość w polu wirów (bez źródeł, więc kulki się nie ściskają). W3: cx, cy, rx, ry, siła."""
    u = v = 0.
    for m in range(W3.shape[0]):
        cx, cy, rx, ry, s = W3[m]
        a, b = (x - cx) / rx, (y - cy) / ry
        if abs(a) >= 1 or abs(b) >= 1 or s == 0:
            continue
        fa, fb = 1 - a * a, 1 - b * b
        u += s * fa * fa * (-4 * b * fb) / ry
        v -= s * fb * fb * (-4 * a * fa) / rx
    return u, v


@njit(fastmath=True, cache=True)
def krok(P, V, R, dt, g, mix, W3, iters, cw, siatka, nast, nx, ny, oy):
    """Jeden krok: siły, przewidziane położenia, rozpychanie kulek od dołu do góry, nowe prędkości."""
    n = P.shape[0]
    Q = P.copy()
    for i in range(n):
        V[i, 1] += g * dt
        v = math.hypot(V[i, 0], V[i, 1])
        if v > 3600:
            V[i, 0] *= 3600 / v
            V[i, 1] *= 3600 / v
        dx, dy = V[i, 0], V[i, 1]
        if mix > 0:
            a, b = wiry(P[i, 0], P[i, 1], W3)
            a, b = wiry(P[i, 0] + a * dt / 2, P[i, 1] + b * dt / 2, W3)
            dx, dy = dx * (1 - mix) + a * mix, dy * (1 - mix) + b * mix
        P[i, 0] += dx * dt
        P[i, 1] += dy * dt
    siatka[:] = -1
    for i in range(n):
        cx = min(nx - 1, max(0, int((P[i, 0] + 20) / cw)))
        cy = min(ny - 1, max(0, int((P[i, 1] - oy) / cw)))
        nast[i] = siatka[cy, cx]
        siatka[cy, cx] = i
    ciez = .47 * (1 - mix)
    for it in range(iters):
        for cy in range(ny - 1, -1, -1):
            for c in range(nx):
                cx = c if it % 2 == 0 else nx - 1 - c
                i = siatka[cy, cx]
                while i >= 0:
                    if P[i, 0] < X0 + R[i]:
                        P[i, 0] = X0 + R[i]
                    if P[i, 0] > X1 - R[i]:
                        P[i, 0] = X1 - R[i]
                    if P[i, 1] > POD - R[i]:
                        P[i, 1] = POD - R[i]
                    # sąsiedzi: ta sama komórka, prawo i trzy wyżej, więc każda para raz
                    for m in range(5):
                        if m == 0:
                            xx, yy, j = cx, cy, nast[i]
                        else:
                            xx, yy = (cx + 1, cy) if m == 1 else (cx + m - 3, cy - 1)
                            if xx < 0 or xx >= nx or yy < 0:
                                continue
                            j = siatka[yy, xx]
                        while j >= 0:
                            ex, ey = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]
                            s = R[i] + R[j]
                            d2 = ex * ex + ey * ey
                            if d2 < s * s and d2 > 1e-9:
                                d = math.sqrt(d2)
                                q = (s - d) / d
                                wi = .5 + ciez * ey / d            # niższa kulka prawie się nie rusza: ciężar idzie na dno
                                P[i, 0] -= ex * q * wi
                                P[i, 1] -= ey * q * wi
                                P[j, 0] += ex * q * (1 - wi)
                                P[j, 1] += ey * q * (1 - wi)
                            j = nast[j]
                    i = nast[i]
    for i in range(n):
        a, b = (P[i, 0] - Q[i, 0]) / dt * .996, (P[i, 1] - Q[i, 1]) / dt * .996
        v0, v1 = math.hypot(V[i, 0], V[i, 1]) + 8, math.hypot(a, b)
        if mix > 0:
            v0 = max(v0 * (1 - mix), 300.)
        if v1 > v0:                                 # zderzenie nie dodaje energii
            a, b = a * v0 / v1, b * v0 / v1
        V[i, 0], V[i, 1] = a, b


def symuluj():
    plik = Path('/tmp/kulki.npy')
    if plik.exists():
        return np.load(plik)
    kol = 82
    P = np.empty((N, 2))
    P[:, 0] = X0 + 8 + (np.arange(N) % kol + .5) * (X1 - X0 - 16) / kol + r.uniform(-.8, .8, N)
    P[:, 1] = 1750 - (np.arange(N) // kol) * 19. + r.uniform(-4, 4, N)
    V = np.c_[r.normal(0, 60, N), 1300 + r.normal(0, 160, N)]
    cw, oy = 12.6, -3000.
    nx, ny = int((X1 - X0 + 60) / cw) + 1, int((POD - oy + 20) / cw) + 1
    siatka, nast = np.empty((ny, nx), 'int64'), np.empty(N, 'int64')
    n = round(SEK * FPS)
    F = np.empty((n + 1, N, 2), 'float32')
    dt = 1 / FPS / SUB
    for f in range(n + 1):
        F[f] = P
        t = f / FPS
        for t0, m in ((2.0, 1100), (2.6, 1500)):                         # dwa uderzenia od spodu
            if f == round(t0 * FPS):
                fala = .55 + .45 * np.sin(P[:, 0] / 1080 * 2 * np.pi * 1.5 + t0 * 3)
                V[:, 1] -= m * fala * r.uniform(.75, 1.15, N)
                V[:, 0] += r.normal(0, 260, N)
        mix = float(prog(2.95, 3.15, t)) * (1 - float(prog(5.15, 5.45, t)))
        # małe wiry mieszają na przemian, potem jeden wielki wir rozplątuje obraz
        a, b, c = (float(prog(p, p + .15, t) * (1 - prog(q - .15, q, t))) for p, q in ((2.95, 3.45), (3.35, 3.85), (3.75, 5.45)))
        W3 = np.array([[270, 700, 274, 480, 2.3e5 * a], [810, 1450, 274, 470, 2.3e5 * a],
                       [810, 700, 274, 480, -2.3e5 * b], [270, 1450, 274, 470, -2.3e5 * b],
                       [540, 1000, 544, 880, 7.2e5 * c]])
        if t >= 6.55:                                                    # koniec: kulki stoją, obraz jest ostry
            continue
        Z = P.copy()
        for _ in range(SUB):
            krok(P, V, R, dt, 2700. * (1 - mix), mix, W3, ITER, cw, siatka, nast, nx, ny, oy)
        if t > 5.5:
            V *= .93
        if t > 6.05:
            P[:] = Z + (P - Z) * (1 - float(prog(6.05, 6.55, t)))
    np.save(plik, F)
    return F


F = symuluj()
k, x, y = polozenie(.86, 860)
SW, KR = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
PM = 40                                                                    # zapas obrazu poza kadrem
OB = np.pad(SW, ((PM, PM), (PM, PM), (0, 0))).astype('float32')
KO = np.pad(KR, ((PM, PM), (PM, PM), (0, 0))).astype('float32')[..., 0]
CZARNE = (KO > .5) & (OB.max(-1) < .05)
odc = r.random(N)
BAZA = np.where((odc < .80)[:, None], np.array([.034, .034, .039]) * r.uniform(.55, 1.5, N)[:, None], np.array([.085, .007, .009]) * r.uniform(.6, 1.35, N)[:, None]).astype('float32')
KON = F[-1]


@njit(fastmath=True, cache=True)
def maluj(buf, A, B, KON, R, BAZA, OB, KO, PM, np_, sil, lx, ly, sam):
    """Kulki z cieniowaniem i smugą ruchu. Obraz na kulce pochodzi z jej końcowego miejsca."""
    h, w = buf.shape[:2]
    lz = math.sqrt(max(.05, 1 - lx * lx - ly * ly))
    for i in range(A.shape[0]):
        rr = R[i]
        dx, dy = B[i, 0] - A[i, 0], B[i, 1] - A[i, 1]
        ile = min(np_, 1 + int(math.hypot(dx, dy) * .5 / 2.5))
        for s in range(ile):
            u = .5 * (s + .5) / ile
            cx, cy = A[i, 0] + dx * u, A[i, 1] + dy * u
            if cy < -10 or cy > h + 10:
                continue
            for j in range(max(0, int(cy - rr)), min(h - 1, int(cy + rr) + 1) + 1):
                for q in range(max(0, int(cx - rr)), min(w - 1, int(cx + rr) + 1) + 1):
                    ex, ey = q - cx, j - cy
                    d = math.sqrt(ex * ex + ey * ey)
                    a = min(1., rr - d + .5)
                    if a <= 0:
                        continue
                    a /= ile
                    nx, ny = ex / rr, ey / rr
                    nz = math.sqrt(max(0., 1 - nx * nx - ny * ny))
                    dif = max(0., nx * lx + ny * ly + nz * lz)
                    hz = (nz * (1 + lz) + nx * lx + ny * ly) / math.sqrt(2 + 2 * lz)
                    sp = max(0., hz) ** 38
                    odb = max(0., ny) ** 2 * .055                          # czerwone światło od dołu
                    fx, fy = KON[i, 0] + ex + PM, KON[i, 1] + ey + PM
                    ix, iy = int(fx), int(fy)
                    c0, c1, c2 = BAZA[i, 0], BAZA[i, 1], BAZA[i, 2]
                    if sam == 0 and 0 <= ix < OB.shape[1] and 0 <= iy < OB.shape[0]:
                        z = KO[iy, ix]
                        c0 = c0 * (1 - z) + OB[iy, ix, 0]
                        c1 = c1 * (1 - z) + OB[iy, ix, 1]
                        c2 = c2 * (1 - z) + OB[iy, ix, 2]
                    m = (.30 + .82 * dif) * sil[j, q]
                    sp *= .24 * sil[j, q]
                    g = 1 - a
                    buf[j, q, 0] = buf[j, q, 0] * g + a * (c0 * m + sp + odb * .55)
                    buf[j, q, 1] = buf[j, q, 1] * g + a * (c1 * m + sp + odb * .03)
                    buf[j, q, 2] = buf[j, q, 2] * g + a * (c2 * m + sp + odb * .035)


d0 = np.hypot((xx - 540) / 760, (yy - 820) / 1150)
SWIAT = (1.32 - .80 * prog(.25, 1.05, d0)).astype('float32')
TYL = (np.array([.016, .004, .006], 'float32') * np.exp(-(np.hypot(xx - 540, (yy - 300) * .8) / 560) ** 2)[..., None] + .003).astype('float32')


def scena(A, B, t, po, sam=0):
    jas = 1. if sam else .55 + .45 * float(prog(.7, 1.9, t))               # w szybkim opadaniu ciemniej, żeby nie migało
    ob = TYL.copy()
    maluj(ob, A.astype('float64'), B.astype('float64'), KON, R, BAZA, OB, KO, PM, 6, SWIAT * jas + po, -.42, -.55, sam)
    ob += rozmyj(np.clip(ob - .35, 0, None), 14) * .13
    return ob


def klatka(t, i):
    j = min(i, len(F) - 2)
    po = .55 * np.exp(-(((xx - 540) * .9 + (yy - 860) * .45 - 1500 * (t - 6.75)) / 110) ** 2) if t > 5.7 else 0 * xx
    ob = scena(F[j], F[j + 1], t, po.astype('float32'))
    z = 1.22 - .22 * float(prog(.1, 2.2, t)) + .05 * float(prog(3.2, 4.2, t)) * (1 - float(prog(4.6, 6.2, t))) + .035 * float(prog(6.3, 8, t))
    trz = sum(m * math.exp(-max(t - a, 0) / .16) * (t >= a) for a, m in ((2.0, 9), (2.6, 11)))
    return ton(kamera(ob, z, trz * math.sin(70 * t) * .3, trz * math.cos(57 * t), cy=900), 1.35, i)


def samo(t, i):
    """Pętla: wir miesza kulki i cofa się tą samą drogą."""
    u = .5 - .5 * math.cos(2 * math.pi * t / 6)
    a = 3.45 * FPS + u * 26
    j = int(a)
    f = a - j
    A = F[j] * (1 - f) + F[j + 1] * f
    return ton(scena(A, A, t, np.zeros((H, W), 'float32'), 1), 1.35, i)


if __name__ == '__main__':
    start('40-kulki', klatka, SEK, 7.3, samo, 'kulki')
