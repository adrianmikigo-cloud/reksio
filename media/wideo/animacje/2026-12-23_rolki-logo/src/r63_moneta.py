"""63 Moneta: rzut przed walką. Moneta leci, obraca się coraz wolniej i staje logo do kamery.

Każdy piksel to promień przecinający prawdziwy walec w 3D; relief z wektora, odbicia z mapy otoczenia.
"""
from silnik import *

SEK = 7.6
TLO = tlo('tlo_sala-bokserska_9x16.jpg')
TN = 1100                                                             # rozdzielczość lica monety
GRUB = .115


def lico(M_, skala_l, dy, pelne=True):
    """Relief i kolor jednej strony monety."""
    kk, x0, y0 = polozenie(skala_l, TN / 2 + dy, TN / 2)
    d = {i: maska(sciezka(i), kk, x0, y0, 1, TN, TN) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
    if not pelne:
        for i in ('ring', 'reksio', 'fight-team'):
            d[i] = d[i] * 0
    j, i_ = np.mgrid[0:TN, 0:TN].astype('float32')
    rr = np.hypot(i_ - TN / 2 + .5, j - TN / 2 + .5) / (TN / 2)
    lit = d['reksio']
    rama = np.clip(d['obwodka'] - d['tarcza'], 0, 1) * (1 - lit)
    tar = d['tarcza'] * (1 - lit)

    def skos(m, a):
        return np.clip(odl(m) / a, 0, 1)
    h = np.zeros((TN, TN), 'float32')
    h += 5.0 * skos(rama, 5) + 7.0 * skos(lit, 6) + 5.0 * skos(d['fight-team'], 4) + 4.0 * skos(d['ring'] * (1 - d['obwodka']), 4)
    h += 3.4 * skos(d['piesci-biale'] * (1 - lit), 2.5) + 3.0 * skos(d['piesci-czerwone'] * (1 - lit), 2.5)
    h -= 1.5 * skos(tar, 4)
    # wieniec z kulek i podniesiony brzeg
    kat = np.arctan2(j - TN / 2 + .5, i_ - TN / 2 + .5)
    n = 96
    a = (kat / (2 * np.pi) * n) % 1 - .5
    kul = np.clip(1 - np.hypot(a * 2 * np.pi * .915 / n, rr - .915) / .024, 0, 1)
    h += 9 * np.sqrt(kul)
    h += 9 * prog(.945, .965, rr) - 9 * prog(.985, 1.0, rr)
    h += 2.2 * (prog(.868, .874, rr) - prog(.884, .890, rr))
    h = cv2.GaussianBlur(h, (0, 0), 1.0)
    nx, ny = -cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * 1.25, -cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * 1.25
    pr = np.random.default_rng(5).normal(0, 1, (TN, TN)).astype('float32')
    szl = cv2.GaussianBlur(pr, (0, 0), 1.1) * .055                     # drobna faktura tła
    pole = 1 - np.clip(rama + lit + d['fight-team'] + d['ring'], 0, 1)
    nx, ny = nx + szl * pole, ny + np.roll(szl, 99, 0) * pole
    # kolor metalu: srebrny środek, złoty pierścień, czerwona i czarna emalia
    zl, sr = np.float32([1.0, .70, .27]), np.float32([.80, .82, .86])
    q = prog(.868, .876, rr)[..., None]
    alb = sr * (1 - q) + zl * q
    alb = alb * (1 - .74 * pole * (1 - q[..., 0]))[..., None]
    czer = np.maximum(np.maximum(d['ring'] * (1 - d['obwodka']), lit), d['piesci-czerwone'] * (1 - lit))
    em = np.zeros((TN, TN, 3), 'float32') + np.float32([.60, .012, .016]) * czer[..., None]
    czar = np.clip(tar - d['piesci-biale'] - d['piesci-czerwone'], 0, 1)
    em += np.float32([.0075, .0075, .009]) * czar[..., None]
    bial = np.maximum(np.maximum(rama, d['fight-team']), d['piesci-biale'] * (1 - lit))
    em += np.float32([.80, .79, .77]) * bial[..., None]
    kry = np.clip(czer + czar + bial, 0, 1)
    occ = np.clip(1 + (h - cv2.GaussianBlur(h, (0, 0), 6)) * .07, .45, 1.15)
    return np.dstack([nx, ny, alb * occ[..., None], em * occ[..., None], kry]).astype('float32')


AW, RE = lico(None, .815, -6), lico(None, .92, -8, False)
ENV = otoczenie(((.10, .11, .14), (.045, .02, .018)), [
    (.50, .16, .30, .16, (1.45, 1.4, 1.35)), (.30, .42, .05, .36, (2.0, .35, .28)), (.71, .40, .05, .40, (.9, 1.25, 1.8)),
    (.50, .80, .22, .06, (.8, .45, .25)), (.02, .35, .10, .3, (1.0, .9, .8)), (.0, .36, .34, .20, (.30, .31, .35)), (.60, .30, .03, .10, (2.4, 2.0, 1.4)), (.42, .33, .02, .08, (2.4, 1.6, 1.0))], ostrosc=9)


@njit(fastmath=True, cache=True)
def moneta(buf, kr, AW, RE, E, cx, cy, R, Rm, D, grub, x0, y0, x1, y1, x_oka):
    """Promień na piksel: lico, rewers albo ząbkowany brzeg walca. Rm: obrót monety (układ widoku <- układ monety)."""
    tn = AW.shape[0]
    eh, ew = E.shape[:2]
    gg = grub / 2
    ox, oy, oz = (W / 2 - cx) / R, (x_oka - cy) / R, -D / R
    o0 = Rm[0, 0] * ox + Rm[1, 0] * oy + Rm[2, 0] * oz
    o1 = Rm[0, 1] * ox + Rm[1, 1] * oy + Rm[2, 1] * oz
    o2 = Rm[0, 2] * ox + Rm[1, 2] * oy + Rm[2, 2] * oz
    for j in range(max(0, y0), min(buf.shape[0], y1)):
        for i in range(max(0, x0), min(buf.shape[1], x1)):
            vx, vy, vz = i + .5 - W / 2, j + .5 - x_oka, D
            q = math.sqrt(vx * vx + vy * vy + vz * vz)
            vx, vy, vz = vx / q, vy / q, vz / q
            d0 = Rm[0, 0] * vx + Rm[1, 0] * vy + Rm[2, 0] * vz
            d1 = Rm[0, 1] * vx + Rm[1, 1] * vy + Rm[2, 1] * vz
            d2 = Rm[0, 2] * vx + Rm[1, 2] * vy + Rm[2, 2] * vz
            best, typ = 1e9, 0
            zf = -gg if d2 > 0 else gg                                  # lico patrzy w -z
            if abs(d2) > 1e-7:
                s = (zf - o2) / d2
                a, b = o0 + s * d0, o1 + s * d1
                if a * a + b * b < 1:
                    best, typ = s, 1 if zf < 0 else 2
            A = d0 * d0 + d1 * d1
            if A > 1e-9:
                B = o0 * d0 + o1 * d1
                C = o0 * o0 + o1 * o1 - 1
                q = B * B - A * C
                if q > 0:
                    s = (-B - math.sqrt(q)) / A
                    if s < best and abs(o2 + s * d2) <= gg:
                        best, typ = s, 3
            if typ == 0:
                continue
            a, b, c = o0 + best * d0, o1 + best * d1, o2 + best * d2
            e0 = e1 = e2 = em = 0.
            if typ == 3:
                kat = math.atan2(b, a)
                z = math.cos(kat * 150)
                t0 = -math.sin(kat) * z * .5
                t1 = math.cos(kat) * z * .5
                n0, n1, n2 = a + t0, b + t1, (c / gg) ** 7 * .9
                a0, a1, a2 = .95, .66, .25
                cien = .55 + .45 * abs(z)
            else:
                T = AW if typ == 1 else RE
                u = (a if typ == 1 else -a) * tn / 2 + tn / 2 - .5
                v = b * tn / 2 + tn / 2 - .5
                iu, iv = min(tn - 2, max(0, int(u))), min(tn - 2, max(0, int(v)))
                fu, fv = u - iu, v - iv
                w0, w1, w2, w3 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv
                Z = np.empty(9)
                for m in range(9):
                    Z[m] = T[iv, iu, m] * w0 + T[iv, iu + 1, m] * w1 + T[iv + 1, iu, m] * w2 + T[iv + 1, iu + 1, m] * w3
                n0, n1, n2 = (Z[0] if typ == 1 else -Z[0]), Z[1], (-1. if typ == 1 else 1.)
                a0, a1, a2, e0, e1, e2, em = Z[2], Z[3], Z[4], Z[5], Z[6], Z[7], Z[8]
                cien = 1.
            wx = Rm[0, 0] * n0 + Rm[0, 1] * n1 + Rm[0, 2] * n2
            wy = Rm[1, 0] * n0 + Rm[1, 1] * n1 + Rm[1, 2] * n2
            wz = Rm[2, 0] * n0 + Rm[2, 1] * n1 + Rm[2, 2] * n2
            q = math.sqrt(wx * wx + wy * wy + wz * wz)
            wx, wy, wz = wx / q, wy / q, wz / q
            q = 2 * (vx * wx + vy * wy + vz * wz)
            rx, ry, rz = vx - q * wx, vy - q * wy, vz - q * wz
            u = (math.atan2(rx, rz) / (2 * math.pi) + .5) * ew
            v = math.acos(max(-1., min(1., -ry))) / math.pi * (eh - 1.001)
            iu, iv = int(u), int(v)
            fu, fv = u - iu, v - iv
            m0, m1 = iu % ew, (iu + 1) % ew
            fr = .05 + .95 * (1 - min(1., abs(q / 2))) ** 5
            dif = .35 + .65 * max(0., -.35 * wx - .62 * wy - .70 * wz)
            for m, (al, ee) in enumerate(((a0, e0), (a1, e1), (a2, e2))):
                l = (E[iv, m0, m] * (1 - fu) + E[iv, m1, m] * fu) * (1 - fv) + (E[iv + 1, m0, m] * (1 - fu) + E[iv + 1, m1, m] * fu) * fv
                met = al * cien * (l + .10 * dif)
                buf[j, i, m] += met * (1 - em) + em * (ee * dif * 1.25 + l * (.04 + fr * .5))
            kr[j, i] += 1


def obroty(t):
    """Kąt obrotu, położenie, promień i przechył osi."""
    T1 = 3.7
    s = min(t / T1, 1)
    kat = -2 * math.pi * 5 * (1 - s) ** 2.7
    if t > T1:
        kat += .30 * math.exp(-(t - T1) * 1.5) * math.sin((t - T1) * 5.2)
    kat += .10 * math.sin(t * 1.15) * float(prog(4.4, 5.4, t))
    # lot: z dołu w górę, potem opada do środka i zbliża się do kamery
    a = min(t / 1.25, 1)
    cy = 1960 - 1560 * (1 - (1 - a) ** 2)
    cy = cy + (CY - 400) * float(prog(1.15, 3.5, t))
    R = 128 + 384 * float(prog(1.0, 3.6, t)) ** 1.25
    cx = 540 + 90 * math.sin(t * 1.4) * (1 - s)
    osy = .34 * (1 - s) ** .8 * math.cos(t * 2.2) + .11 * math.sin(t * .9 + .6) * float(prog(4.4, 5.4, t))
    os_z = .16 * (1 - s) ** .9 * math.sin(t * 3.0 + .4)
    return kat, cx, cy, R, osy, os_z


def macierz(kat, osy, osz):
    c, s = math.cos(kat), math.sin(kat)
    X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    c, s = math.cos(osy), math.sin(osy)
    Y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    c, s = math.cos(osz), math.sin(osz)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ Y @ X


POZ = [TLO, rozmyj(TLO, 5), rozmyj(TLO, 14)]
r = np.random.default_rng(63)
PYL = np.c_[r.uniform(0, W, 150), r.uniform(0, H, 150), r.uniform(-14, 14, 150), r.uniform(-26, -6, 150), r.uniform(1.5, 7, 150), r.uniform(0, 6, 150)]
yy, xx = np.mgrid[0:H, 0:W].astype('float32')


def sala(t, os_):
    u = os_ * 1.999
    a = int(u)
    b = POZ[a] * (1 - u + a) + POZ[min(a + 1, 2)] * (u - a)
    p = np.zeros((H, W, 3), 'float32')
    m = .5 + .5 * np.sin(PYL[:, 5] + t * 1.3)
    punkty(p, (PYL[:, 0] + PYL[:, 2] * t) % W, (PYL[:, 1] + PYL[:, 3] * t) % H, (m[:, None] * np.float32([.13, .085, .05]) * (3 / PYL[:, 4:5])).astype('float32'), PYL[:, 4])
    return b * (1.05 - .25 * os_) + p


def rysuj(a, t, polo, lica=(AW, RE), n=5):
    """Moneta ze smugą ruchu (n położeń w czasie otwarcia migawki)."""
    b, kr = np.zeros((H, W, 3), 'float32'), np.zeros((H, W), 'float32')
    for u in range(n):
        kat, cx, cy, R, oy, oz = polo(t + (u / n - .5) / FPS * .8)
        z = int(R * 1.12 + 8)
        moneta(b, kr, *lica, ENV, cx, cy, R, macierz(kat, oy, oz), 3000., GRUB, int(cx) - z, int(cy) - z, int(cx) + z, int(cy) + z, 850.)
    return b / n, kr / n


def klatka(t, i):
    kat, cx, cy, R, *_ = obroty(t)
    a = sala(t, float(prog(.9, 3.2, t)))
    c = np.exp(-(((xx - cx) / (R * 1.25)) ** 2 + ((yy - cy - R * .12) / (R * 1.25)) ** 2) ** 2) * .55        # przygaszone tło za monetą
    a = a * (1 - c)[..., None]
    b, kr = rysuj(a, t, obroty, n=6 if t < 3.6 else 3)
    a = a * (1 - kr[..., None]) + b
    bl = gasnie(t, 3.72, .26, .10)
    if bl > .01:
        a += np.exp(-((np.hypot(xx - cx, yy - cy) - R - 420 * (t - 3.72)) / 16) ** 2)[..., None] * np.float32([.30, .21, .10]) * bl
    a += rozmyj(np.maximum(a - 1.05, 0), 22) * .8 + rozmyj(np.maximum(a - 1.05, 0), 6) * .3
    return ton(a * winieta(.35), 1.35, i, .8)


# samo tło: gładka moneta bez znaku kręci się nad blatem
_g = np.zeros((TN, TN), 'float32')
GL = AW.copy()
_j, _i = np.mgrid[0:TN, 0:TN].astype('float32')
_r = np.hypot(_i - TN / 2, _j - TN / 2) / (TN / 2)
_s = _r < .862
GL[_s] = 0
GL[..., 2:5][_s] = np.float32([.72, .74, .78])
_f = (np.sin(_r * 62) + .8 * np.sin(np.arctan2(_j - TN / 2, _i - TN / 2) * 48 + _r * 26)) * .085 * _s
GL[..., 0] += _f * (_i - TN / 2) / (TN / 2)
GL[..., 1] += _f * (_j - TN / 2) / (TN / 2)


def polo_tla(t):
    return -2 * math.pi * t / 3, 540 + 26 * math.sin(t * math.pi / 3), 1190 + 34 * math.sin(t * math.pi / 1.5), 205, .30 * math.sin(t * math.pi / 3), .10


def samo(t, i):
    a = sala(t, .35)
    b, kr = rysuj(a, t, polo_tla, (GL, GL))
    a = a * (1 - kr[..., None]) + b
    a += rozmyj(np.maximum(a - 1.05, 0), 18) * .7
    return ton(a * winieta(.35), 1.35, i, .8)


if __name__ == '__main__':
    start('63-moneta', klatka, SEK, 5.0, samo, 'moneta')
