"""39 Zębatki: tarcza jak zamek sejfu. Pierścienie z kawałkami logo obracają się w przeciwne strony i po kolei zaskakują na miejsce."""
from silnik import *

SEK = 7.8
k, x, y = polozenie()
M = {n: np.clip(m, 0, 1) for n, m in maski(k, x, y).items()}
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
rk = 1 - M['reksio']
SZ = szum(39, W, H, 300, 4)
SZ2 = szum(40, W, H, 26, 3)
DX, DY = xx - 540, yy - CY
RO = np.hypot(DX, DY)
FI = np.arctan2(DY, DX)
GR = [118, 222, 322, 412, 1e4]                                                    # granice pierścieni
NZ, R0, DZ = 72, 498., 27.                                                        # zęby dużego koła
NP_, RP0 = 16, 498. + DZ / 2                                                      # małe koła


def bok(d, sz, wys):
    d = np.clip(d, 0, sz) / sz
    return wys * np.sqrt(1 - (1 - d) ** 2)


def zeby(fi, n, r0, dz):
    """Promień krawędzi koła zębatego."""
    f = np.abs(((fi * n / (2 * np.pi) + .5) % 1) - .5) * 2                        # 0 środek zęba, 1 środek wrębu
    return r0 + dz * prog(.66, .34, f)


def frez(ro, fi, r):
    """Ślady toczenia: szum rozciągnięty po obwodzie."""
    t = cv2.resize(r.normal(0, 1, (1400, 60)).astype('float32'), (2048, 1400), interpolation=cv2.INTER_LINEAR)
    t = cv2.GaussianBlur(t, (0, 0), sigmaX=1, sigmaY=.8)
    t[:, -40:] = t[:, -40:] * np.linspace(1, 0, 40) + t[:, :40] * np.linspace(0, 1, 40)
    return cv2.remap(t, ((fi / (2 * np.pi)) % 1 * 2047).astype('float32'), np.minimum(ro * 1.3, 1398).astype('float32'), cv2.INTER_LINEAR)


def normalne(h):
    h = cv2.GaussianBlur(h.astype('float32'), (0, 0), .9)
    return cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / -8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / -8


def tarcza(z_logo):
    """Mapa złożonej tarczy: nachylenia, krycie, barwa, emalia, cień w rowkach."""
    r = np.random.default_rng(39)
    fz = frez(RO, FI, r)
    d = zeby(FI, NZ, R0, DZ) - RO
    kr = prog(-.8, .8, d)
    h = bok(d, 9, 10)
    row = np.zeros((H, W), 'float32')
    for g in GR[:-1]:
        row = np.maximum(row, prog(4.2, 2.2, np.abs(RO - g)))
        h = h - 9 * np.exp(-((RO - g) / 5.5) ** 2)
    alb = np.ones((H, W, 3), 'float32') * np.array([.036, .039, .045], 'float32')
    ema = np.zeros((H, W), 'float32')
    # podziałki i śruby na pierścieniach
    pod = np.zeros((H, W), 'float32')
    for g, n, dl in ((412, 120, 13), (322, 90, 11), (222, 60, 10), (118, 36, 9)):
        f = np.abs(((FI * n / (2 * np.pi)) + .5) % 1 - .5) * 2 * np.pi / n * RO
        du = np.abs((((FI * n / (2 * np.pi)) + .5) // 1) % 5) < .5
        pod = np.maximum(pod, prog(2.0, 1.0, f) * prog(0, 1.5, RO - g - 9) * prog(0, 1.5, g + 9 + np.where(du, dl * 1.7, dl) - RO))
    sr = np.zeros((H, W), 'float32')
    for ro_, n, wi, pz in ((478, 24, 6.5, .5), (394, 12, 6, 0), (304, 12, 5.5, .5)):
        for j in range(n):
            a = 2 * np.pi * (j + pz) / n
            dd = np.hypot(DX - ro_ * np.cos(a), DY - ro_ * np.sin(a))
            m = dd < wi * 2
            sr[m] = np.maximum(sr[m], prog(wi + .7, wi - .7, dd[m]))
            h[m] += (bok(wi - dd, 3.5, 4) - 4 * np.exp(-((dd - wi - 1.5) / 1.6) ** 2) - 2.5 * prog(1.7, .8, np.abs((DX - ro_ * np.cos(a)) * np.sin(j * 2.1) + (DY - ro_ * np.sin(a)) * np.cos(j * 2.1))) * (dd < wi - 1))[m]
    alb = alb * (1 - .2 * pod[..., None]) + pod[..., None] * np.array([.16, .13, .085], 'float32') + sr[..., None] * .07
    if z_logo:
        A = M['ALL'][..., None]
        alb = alb * (1 - A)
        for m, c, sz, wy in ((M['obwodka'] * rk, [.80, .79, .77], 7, 9), (M['tarcza'] * rk, [.0075, .0078, .0085], 6, -8), (M['piesci-biale'] * rk, [.80, .79, .77], 3, 4), (M['piesci-czerwone'] * rk, [.60, .014, .018], 3, 4),
                             (M['ring'] * (1 - M['obwodka']) * rk, [.60, .014, .018], 6, 9), (M['reksio'], [.62, .014, .018], 8, 13), (M['fight-team'], [.80, .79, .77], 6, 10)):
            alb = alb * (1 - m[..., None]) + m[..., None] * np.array(c, 'float32')
            h = h * (1 - .9 * m * (wy > 0)) + bok(odl(m), sz, abs(wy)) * np.sign(wy)
        ema = np.clip(M['ALL'], 0, 1)
        h = h - 9 * np.maximum.reduce([np.exp(-((RO - g) / 4.) ** 2) for g in GR[:-1]]) * ema
    gx, gy = normalne(h)
    st = (1 - ema)
    alb = alb * (1 + .16 * fz * st + .5 * (SZ - .5) * st)[..., None]
    alb *= (1 - .55 * st * prog(.60, .80, SZ2) * prog(.5, .7, SZ))[..., None]
    return np.dstack([gx, gy, kr, ema]).astype('float32'), np.dstack([np.clip(alb, 0, 1), 1 - .94 * row]).astype('float32')


def kolko(nr):
    """Małe koło napędowe z mosiądzu, na siatce 300×300."""
    r = np.random.default_rng(nr)
    q = 150
    v, u = np.mgrid[-q:q, -q:q].astype('float32')
    ro, fi = np.hypot(u, v), np.arctan2(v, u)
    rp = RP0 / NZ * NP_
    d = zeby(fi, NP_, rp - DZ / 2, DZ) - ro
    dz = np.minimum.reduce([np.hypot(u - 56 * np.cos(a), v - 56 * np.sin(a)) - 19 for a in np.arange(4) * np.pi / 2 + .4])
    d = np.minimum(d, dz)
    h = bok(d, 7, 9) + bok(30 - ro, 5, 7) - 5 * np.exp(-((ro - 32) / 2.5) ** 2) + bok(13 - ro, 5, 6) - 3 * np.exp(-((ro - 88) / 2.5) ** 2)
    gx, gy = normalne(h)
    fz = frez(ro, fi, r)
    al = np.array([.40, .235, .070], 'float32') * (1 + .15 * fz)[..., None]
    al = np.where((ro < 13)[..., None], .13, al)
    al *= (1 - .35 * prog(.45, .8, SZ2[:2 * q, :2 * q]))[..., None]
    return np.dstack([gx, gy, prog(-.8, .8, d), 0 * d]).astype('float32'), np.dstack([np.clip(al, 0, 1), 0 * d + 1]).astype('float32')


T1 = tarcza(True)
T0 = tarcza(False) if (len(sys.argv) < 2 or sys.argv[1] in ('t', 'tlo')) else None
KOLKA = []
for kt, nr in ((math.radians(52), 1), (math.radians(128), 2), (math.radians(-52), 3), (math.radians(-128), 4)):
    rr = RP0 + RP0 / NZ * NP_
    KOLKA.append((kt, 540 + rr * math.cos(kt), CY + rr * math.sin(kt), kolko(nr)))

B0 = tlo('tlo_mechanizm_9x16.jpg')
B0 = cv2.GaussianBlur(B0, (0, 0), 1.6) * .62
NRP = np.digitize(RO, GR[:-1])                                                    # numer pierścienia


def pudlo(rx, ry, cx, cy, a, b, mk):
    return prog(mk, -mk, np.abs(rx - cx) - a) * prog(mk, -mk, np.abs(ry - cy) - b)


def swiatlo(nx, ny, alb, ema, ao, px, py, fi, przes, alarm):
    """Metal toczony ze stożkowym odbłyskiem i gładka emalia."""
    nz = 1 / np.sqrt(1 + nx * nx + ny * ny)
    nx, ny = nx * nz, ny * nz
    vx, vy = (px - 540) / 2400, (py - 850) / 2400
    dt = -nx * vx - ny * vy + nz
    rx, ry = 2 * dt * nx + vx - przes, 2 * dt * ny + vy
    dif = np.clip(nz * .62 - nx * .50 - ny * .60, 0, 1.6)
    zim = np.clip(nz * .25 + nx * .55 - ny * .35, 0, 1)
    dol = np.clip(ny * .8, 0, 1)
    L = dif[..., None] * np.array([1.45, 1.18, .88], 'float32') + zim[..., None] * np.array([.22, .34, .50], 'float32') + dol[..., None] * np.array([.75, .06, .05], 'float32')
    ob = alb * L * 1.25
    # toczenie: odbłysk stoi w miejscu, chociaż koło się kręci
    ani = np.exp(-(np.sin(fi - math.radians(52)) / .20) ** 2) + .45 * np.exp(-(np.sin(fi - math.radians(-28)) / .13) ** 2)
    met = (1 - ema)[..., None]
    ob += met * alb * (ani * .9 + .25)[..., None] * np.array([1.5, 1.28, 1.05], 'float32') * np.clip(nz, 0, 1)[..., None] ** 3
    E = (pudlo(rx, ry, -.36, -.46, .30, .17, .10) * 1.5)[..., None] * np.array([1., .90, .76], 'float32') + (pudlo(rx, ry, .62, -.30, .07, .40, .05) * .7)[..., None] * np.array([.6, .8, 1.], 'float32')
    E += (pudlo(rx, ry, 0, .74, .6, .07, .05) * .9)[..., None] * np.array([1., .10, .08], 'float32')
    ob += E * (met * (.18 + alb * 1.1) + (1 - met) * .20)
    return ob * ao[..., None]


LOCK = [1.7, 2.45, 3.15, 3.85, 4.55]
KATY = [4.6, -4.0, 3.3, -2.7, 1.75]


def kat(j, t):
    a, tz = KATY[j], LOCK[j]
    if t < tz:
        return a * ((tz - t) / tz) ** 1.55
    u = t - tz
    return -.022 * math.copysign(1, a) * math.exp(-u / .09) * math.sin(u * 42)


r_ = np.random.default_rng(9)
ISK = []
for j, tz in enumerate(LOCK):
    g = GR[j] if j < 4 else 515.
    n = 40 if j < 4 else 170
    a = r_.random(n) * 6.283
    v = 260 + r_.random(n) * (420 if j < 4 else 800)
    q = r_.normal(0, .5, n) + a
    ISK.append(np.c_[540 + g * np.cos(a), CY + g * np.sin(a), v * np.cos(q), v * np.sin(q) - 160, tz + r_.random(n) * .05, .35 + .65 * r_.random(n), .35 + .7 * r_.random(n)])
ISK = np.concatenate(ISK).astype('float64')


def obraz(t, i, T, katy, przes, led, blyski, zam=0.):
    """Składa tło, małe koła i tarczę."""
    ob = B0.copy()
    cie = np.zeros((H, W), 'float32')
    war = []
    th = katy[4]
    for kt, cx, cy, (A, B) in KOLKA:
        tp = kt + math.pi - (math.pi - NZ * (kt - th)) / NP_
        c, s = math.cos(tp), math.sin(tp)
        Mx = np.float32([[c, -s, cx - c * 150 + s * 150], [s, c, cy - s * 150 - c * 150]])
        A1 = cv2.warpAffine(A, Mx, (W, H), flags=cv2.INTER_LINEAR)
        B1 = cv2.warpAffine(B, Mx, (W, H), flags=cv2.INTER_LINEAR)
        ya, yb, xa, xb = max(0, int(cy - 152)), int(cy + 152), max(0, int(cx - 152)), min(W, int(cx + 152))
        A1, B1 = A1[ya:yb, xa:xb], B1[ya:yb, xa:xb]
        nx, ny = c * A1[..., 0] - s * A1[..., 1], s * A1[..., 0] + c * A1[..., 1]
        o = swiatlo(nx, ny, B1[..., :3], A1[..., 3], B1[..., 3], xx[ya:yb, xa:xb], yy[ya:yb, xa:xb], np.arctan2(yy[ya:yb, xa:xb] - cy, xx[ya:yb, xa:xb] - cx), przes, 0)
        war.append((ya, yb, xa, xb, o, A1[..., 2]))
        cie[ya:yb, xa:xb] = np.maximum(cie[ya:yb, xa:xb], A1[..., 2])
    ka = np.array(katy, 'float32')[NRP]
    fs = FI - ka
    mx, my = 540 + RO * np.cos(fs), CY + RO * np.sin(fs)
    A1 = cv2.remap(T[0], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    B1 = cv2.remap(T[1], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    c, s = np.cos(ka), np.sin(ka)
    nx, ny = c * A1[..., 0] - s * A1[..., 1], s * A1[..., 0] + c * A1[..., 1]
    kr = A1[..., 2] * (RO < 530)
    c0 = np.maximum(cie, kr)
    ob *= (1 - .80 * np.roll(np.roll(rozmyj(c0, 24), 30, 0), 16, 1))[..., None]
    for ya, yb, xa, xb, o, m in war:
        cc = kr[ya:yb, xa:xb]
        ob[ya:yb, xa:xb] = ob[ya:yb, xa:xb] * (1 - m[..., None]) + o * m[..., None]
    ob *= (1 - .6 * np.roll(np.roll(cv2.GaussianBlur(kr, (0, 0), 7), 9, 0), 5, 1) * (1 - kr))[..., None]
    d = swiatlo(nx, ny, B1[..., :3], A1[..., 3], B1[..., 3], xx, yy, FI, przes, 0)
    row = (1 - B1[..., 3]) / .94
    d += (row * zam * .92)[..., None] * swiatlo(0 * nx, 0 * ny, B1[..., :3], A1[..., 3], 0 * nx + 1, xx, yy, FI, przes, 0)   # szczeliny się domykają
    lam = np.zeros((H, W), 'float32')
    for j, g in enumerate(GR[:-1]):
        lam = np.maximum(lam, prog(3.6, 1.6, np.abs(RO - g)) * led[j])
    d += lam[..., None] * np.array([1.9, .13, .08], 'float32')
    ob = ob * (1 - kr[..., None]) + d * kr[..., None]
    po = np.maximum(lam, np.exp(-((RO - 516) / 12) ** 2) * led[4] * .55 * (1 - kr))
    ob += rozmyj(po, 9)[..., None] * np.array([.55, .035, .02], 'float32') + rozmyj(po, 46)[..., None] * np.array([.60, .040, .025], 'float32')
    if blyski is not None:
        b = np.zeros((H, W, 3), 'float32')
        iskry(b, ISK, blyski, 900., 1.6, .035, .16)
        ob += b + rozmyj(b, 5) * .8
    ob += rozmyj(np.clip(ob - .85, 0, 3), 10) * .25
    return ob


def klatka(t, i):
    katy = [kat(j, t) for j in range(5)]
    zam = float(prog(4.62, 5.25, t))
    led = [float(prog(tz - .02, tz + .05, t)) * (.22 + 1.0 * math.exp(-max(t - tz, 0) / .22)) + .45 * gasnie(t, LOCK[4], .4) for tz in LOCK]
    led = [q * (1 - zam) for q in led[:4]] + [led[4] + .30 * zam * (1 + .35 * math.sin((t - 4.6) * 2.6))]
    prz = .10 * math.sin(t * .9) + (.55 * math.exp(-((t - 5.45) / .38) ** 2) if t > 4.6 else 0)
    ob = obraz(t, i, T1, katy, prz, led, t, zam)
    ob = ob * (1 + .16 * gasnie(t, LOCK[4], .35))
    tr = sum((2.2 if j < 4 else 7) * math.exp(-(t - a) / .07) * math.cos((t - a) * 75) for j, a in enumerate(LOCK) if t >= a)
    z = 1.09 - .09 * float(prog(0, 3.6, t)) + .020 * float(prog(4.6, 7.8, t))
    return ton(kamera(ob, z, 0, tr), 1.45, i)


def samo(t, i):
    """Pętla: ten sam mechanizm bez logo, pierścienie kręcą się bez końca."""
    w = math.pi * t / 6
    pul = .32 + .18 * math.sin(4 * w)
    return ton(obraz(t, i, T0, [2 * w, -2 * w, w, -w, w], .10 * math.sin(2 * w), [pul] * 5, None), 1.45, i)


if __name__ == '__main__':
    start('39-zebatki', klatka, SEK, 7.4, samo, 'zebatki')
