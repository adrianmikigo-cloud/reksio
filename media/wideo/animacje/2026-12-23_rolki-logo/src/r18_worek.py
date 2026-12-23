"""18 Worek: skórzany worek treningowy, trzy ciosy, kurz z magnezji. Worek obraca się i staje logo do kamery."""
from silnik import *

SEK = 7.0
R, D = 392., 2600.                                 # promień worka i odległość kamery (px)
GORA, DOL, OKO = 262., 1500., 850.                 # góra i dół worka, wysokość oka
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(18)

# ---- rzut walca: dla każdego piksela kąt i wysokość na worku
th = np.linspace(-1.45, 1.45, 6000)
ex = R * np.sin(th) * D / (D - R * np.cos(th)) * (D - R) / D
im = int(ex.argmax()), int(ex.argmin())
lo, hi = min(im), max(im)
TH = np.interp(np.arange(W) - W / 2 + .0, ex[lo:hi], th[lo:hi]).astype('float32')
XM = float(ex[hi])
PER = (D / (D - R * np.cos(TH)) * (D - R) / D)[None, :].astype('float32')
V = OKO + (yy - OKO) / PER
KRY = np.clip(XM - np.abs(xx - W / 2) + .5, 0, 1) * np.clip(V - GORA + .5, 0, 1) * np.clip(DOL - V + .5, 0, 1)
dolny = prog(DOL - 46, DOL, V)                      # zaokrąglone dno
gorny = 1 - prog(GORA, GORA + 26, V)

# ---- tekstura po rozwinięciu: skóra, szwy, nadruk
TW, TH_ = int(round(2 * math.pi * R)), 1920
sk = szum(1, TW, TH_, 9, 2)
sk2 = szum(2, TW, TH_, 300, 4)
sk3 = szum(3, TW, TH_, 30, 4)
WYS = (cv2.GaussianBlur(sk, (0, 0), 1.0) * 2.0 + sk3 * 2.6).astype('float32')
v_, u_ = np.mgrid[0:TH_, 0:TW].astype('float32')
for w0 in (330, 1420):                             # pasy obszycia z podwójnym szwem
    WYS += 3.0 * (prog(w0 - 34, w0 - 30, v_) - prog(w0 + 30, w0 + 34, v_))
SZEW = np.zeros((TH_, TW), 'float32')
for w0 in (306, 354, 1396, 1444):
    SZEW = np.maximum(SZEW, np.exp(-((v_ - w0) / 2.6) ** 2) * (np.sin(u_ * 2 * math.pi / 15.02) > -.35))
bok = TW * .02
SZEW = np.maximum(SZEW, np.exp(-((u_ - bok - 14) / 2.6) ** 2) * (np.sin(v_ * 2 * math.pi / 15) > -.35) * (v_ > 370) * (v_ < 1380))
WYS -= 4.5 * np.exp(-((u_ - bok) / 3.2) ** 2) * (v_ > 366) * (v_ < 1386)
WYS += SZEW * 2.4
k = .735
nadr, nk = logo('reksio_logo_czyste_ciemne-tlo', k, TW / 2 - 590 * k, 868 - 523 * k, w=TW, h=TH_)
nk = nk[..., 0]
starte = 1 - .85 * prog(.80, .90, sk3 * .6 + sk * .5) * (sk2 > .5)       # nadruk minimalnie popękany
nk = nk * starte
nadr = nadr * starte[..., None]
WYS += cv2.GaussianBlur(nk, (0, 0), 1.2) * 1.4
tgy, tgx = np.gradient(cv2.GaussianBlur(WYS, (0, 0), .8))
ALB = (.0085 + .007 * sk2)[..., None] * np.array([1., .97, .98], 'float32') + (SZEW * .10)[..., None] * np.array([1., .95, .9], 'float32')
TEX = np.dstack([ALB * (1 - nk[..., None]) + nadr, nk]).astype('float32')
NRM = np.dstack([tgx, tgy]).astype('float32')
TEX = np.pad(TEX, ((0, 0), (0, 1200), (0, 0)), mode='wrap')
NRM = np.pad(NRM, ((0, 0), (0, 1200), (0, 0)), mode='wrap')

# ---- ruch: wahadło, odchylenie w głąb i skręt łańcucha (całkowane krokowo)
#      cios: chwila, x, y, pchnięcie w bok, w głąb, nowy kąt docelowy
CIOSY = [(.42, 640, 700, -1.55, 1.9, 1.75), (1.22, 420, 930, 1.75, 1.6, .60), (2.02, 560, 800, -.95, 2.9, 0.)]


def ruch():
    n, pod = round(SEK * FPS) + 4, 40
    dt = 1 / FPS / pod
    a, va, z, vz, f, vf, cel = .055, 0., 0., 0., 3.0, .12, 3.0
    out = []
    zap = [c[0] for c in CIOSY]
    for i in range(n * pod):
        t = i * dt
        if i % pod == 0:
            out.append((a, z, f, vf))
        for j, c in enumerate(CIOSY):
            if zap[j] is not None and t >= zap[j]:
                va += c[3] * .125
                vz += c[4] * .30
                cel = c[5]
                vf += (-8.5, -7., -3.5)[j]
                zap[j] = None
        va += (-(2.9 ** 2) * a - .75 * va) * dt
        a += va * dt
        vz += (-(3.6 ** 2) * z - 1.5 * vz) * dt
        z += vz * dt
        vf += (-(15. if cel < 2.9 else 1.) * (f - cel) - 5.0 * vf) * dt
        f += vf * dt
    return out


RUCH = ruch()
sala = tlo('tlo_sala-ciemna_9x16.jpg')
sala = rozmyj(kamera(sala, 1.10, 0, 0), 5) * winieta(.6)
CHM = [np.pad(szum(40 + j, 1200, 2400, 260, 5), ((0, H), (0, W)), mode='wrap') for j in range(2)]
PYL = []
for j, (t0, cx, cy, _, _, _) in enumerate(CIOSY):
    for _ in range(420):
        f = r.uniform(0, 2 * math.pi)
        s = r.gamma(2.0, 210)
        PYL.append((cx + r.normal(0, 40), cy + r.normal(0, 40), math.cos(f) * s, math.sin(f) * s * .8 - 60, t0 + r.uniform(0, .04), r.uniform(.6, 2.8), r.gamma(2, .55) + .7))
for _ in range(120):                               # drobinki wiszące w świetle od początku
    PYL.append((r.uniform(0, W), r.uniform(200, 1700), r.normal(0, 14), r.normal(8, 10), -r.uniform(.5, 3), 12., r.gamma(2, .45) + .7))
PYL = np.array(PYL)

SW = [  # kierunek, kolor, moc rozproszona, połysk, wykładnik
    ((-.30, -.52, .80), (1.0, .97, .93), 1.08, .115, 30),
    ((-.90, -.22, -.55), (1.0, .72, .45), .50, .62, 20),
    ((.86, -.10, -.95), (1.0, .06, .045), .80, 1.0, 22),
]


def worek(t, f, moc_kl):
    u = (R * (TH[None, :] + f) + TW / 2) % TW
    mx, my = np.broadcast_to(u, (H, W)).astype('float32'), V.astype('float32')
    # wgniecenie po ciosie
    dn = np.zeros((H, W), 'float32')
    for (t0, cx, cy, _, _, _) in CIOSY:
        q = t - t0
        if 0 <= q < .7:
            e = math.exp(-q / .085) * math.cos(q * 26) * min(q / .012 + .3, 1)
            dn += 46 * e * np.exp(-(((xx - cx) / 150) ** 2 + ((yy - cy) / 135) ** 2))
    if np.abs(dn).max() > .3:
        gy, gx = np.gradient(dn)
        mx = mx - gx * 26
        my = my - gy * 26
    else:
        gx = gy = 0.
    T = cv2.remap(TEX, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    N = cv2.remap(NRM, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    s, c = np.sin(TH)[None, :], np.cos(TH)[None, :]
    bx, by = -N[..., 0] * .55 + gx * 1.5, -N[..., 1] * .55 + gy * 1.5
    # zaokrąglenie góry i dna
    by = by + .9 * dolny ** 2 - .9 * gorny ** 2
    nx, ny, nz = s + bx * c, by, c - bx * s
    q = 1 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx * q, ny * q, nz * q
    ob = T[..., :3] * .10
    nd = T[..., 3]
    for j, (L, kol, dif, sp, wy) in enumerate(SW):
        L = np.array(L, 'float32')
        L = L / np.linalg.norm(L)
        m = moc_kl if j == 0 else 1.
        d = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
        h_ = L + np.array([0, 0, 1.], 'float32')
        h_ = h_ / np.linalg.norm(h_)
        p = np.clip(nx * h_[0] + ny * h_[1] + nz * h_[2], 0, 1) ** wy
        kk = np.array(kol, 'float32')
        ob = ob + T[..., :3] * (d * dif * m * 1.02)[..., None] * kk + (p * sp * m * (.30 - .20 * nd))[..., None] * kk
    ob *= (1 - .45 * prog(1000, 1520, V) - .25 * gorny)[..., None]
    return ob


def osprzet(f):
    """Taśmy, pierścień i łańcuch: rysowane nad workiem, obracają się razem z nim."""
    w = np.zeros((H, W, 4), 'uint8')
    px, py = 540, -40
    kat = sorted([f + math.pi / 4 + j * math.pi / 2 for j in range(4)], key=lambda a: math.cos(a))
    for a in kat:
        X = 540 + (XM - 16) * math.sin(a)
        rant = OKO + (GORA - OKO) * float(PER[0, int(np.clip(X, 0, W - 1))])
        Y = rant + (26 if math.cos(a) > .12 else 3)
        g = int(26 + 26 * (math.cos(a) + 1) / 2)
        sz = 26
        e = np.array([[px - 9, py], [px + 9, py], [X + sz * .8, Y], [X - sz * .8, Y]])
        cv2.fillPoly(w, [np.round(e * 16).astype('int32')], (g, g, g + 1, 255), cv2.LINE_AA, 4)
        for s in (-.55, .55):
            cv2.line(w, (int((px + 9 * s) * 16), int(py * 16)), (int((X + sz * .8 * s) * 16), int(Y * 16)), (g + 42, g + 40, g + 38, 255), 2, cv2.LINE_AA, 4)
        if math.cos(a) > .12:
            zw = max(math.cos(a), .35)
            cv2.rectangle(w, (int(X - 24 * zw), int(Y - 8)), (int(X + 24 * zw), int(Y + 50)), (g - 8, g - 8, g - 8, 255), -1, cv2.LINE_AA)
            cv2.rectangle(w, (int(X - 27 * zw), int(Y - 14)), (int(X + 27 * zw), int(Y + 2)), (150, 146, 140, 255), 5, cv2.LINE_AA)
            for q in (14, 36):
                cv2.circle(w, (int(X), int(Y + q)), 6, (176, 170, 160, 255), -1, cv2.LINE_AA)
                cv2.circle(w, (int(X - 2), int(Y + q - 2)), 2, (250, 246, 240, 255), -1, cv2.LINE_AA)
    return w.astype('float32') / 255


def klatka(t, i):
    a, z, f, vf = RUCH[i]
    a2, z2, f2, _ = RUCH[i + 1]
    ob = sala * (1.0 + .25 * float(prog(2.0, 3.2, t)))
    # snop światła z góry
    sn = np.exp(-((xx - 540) / (190 + .30 * yy)) ** 2) * np.exp(-yy / 1500)
    d = CHM[0][int(60 * t):, int(40 * t):][:H, :W]
    moc = .85 + .25 * float(prog(1.9, 2.8, t))
    ob += (sn * (.020 + .060 * d) * moc)[..., None] * np.array([1., .95, .88], 'float32')
    kier = 6 if abs(vf) > 2.2 else 3 if abs(vf) > .6 else 1
    W_ = sum(worek(t, f + (f2 - f) * .6 * j / kier, moc) for j in range(kier)) / kier
    kl = KRY[..., None]
    o = osprzet(f)
    war = W_ * kl
    kr = kl.copy()
    oa = o[..., 3:]
    war = war * (1 - oa) + lin(o[..., :3]) * .9 * oa
    kr = np.maximum(kr, oa)
    M = cv2.getRotationMatrix2D((540, -900), math.degrees(-a), 1.)
    s = 1 / (1 + .16 * z)
    M2 = np.array([[s, 0, 540 * (1 - s)], [0, s, 700 * (1 - s)], [0, 0, 1]])
    P = M2 @ np.vstack([M, [0, 0, 1]])
    wk = cv2.warpAffine(np.dstack([war, kr]).astype('float32'), P[:2], (W, H), flags=cv2.INTER_CUBIC)
    wk = np.maximum(wk, 0)
    cien = rozmyj(wk[..., 3], 40)[..., None]
    ob = ob * (1 - .35 * cien) * (1 - np.clip(wk[..., 3:], 0, 1)) + wk[..., :3]
    # kurz: obłok magnezji i drobinki
    for j, (t0, cx, cy, _, _, _) in enumerate(CIOSY):
        q = t - t0
        if 0 < q < 3.2:
            pr = 70 + 400 * (1 - math.exp(-q / .30))
            sk_ = 1 + 1.1 * (1 - math.exp(-q / .5))
            n = cv2.remap(CHM[j % 2], ((xx - cx) / sk_ + 800).astype('float32'), ((yy - cy + 30 * q) / sk_ + 1300).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            dd = np.hypot(xx - cx, yy - cy) / pr
            m = np.exp(-(dd / .82) ** 2) * np.clip(2.1 * n - .62, 0, 1) * min(q / .035, 1) * (.95 * math.exp(-q / .30) + .26 * math.exp(-q / 1.0))
            m = np.clip(m, 0, .85)[..., None]
            ob = ob * (1 - m) + m * np.array([.50, .47, .44], 'float32')
    q = t - PYL[:, 4]
    ok = (q > 0) & (q < PYL[:, 5])
    P_, q = PYL[ok], q[ok]
    w = (1 - np.exp(-2.6 * q)) / 2.6
    w = np.where(P_[:, 5] > 10, q, w)
    X, Y = P_[:, 0] + P_[:, 2] * w + 6 * np.sin(q * 1.7 + P_[:, 1]), P_[:, 1] + P_[:, 3] * w + 26 * q * q * (P_[:, 5] < 10)
    u = np.where(P_[:, 5] > 10, .35, (1 - q / P_[:, 5]) ** 1.3) * (.25 + .75 * np.exp(-((X - 540) / 420) ** 2))
    b = np.zeros((H, W, 3), 'float32')
    punkty(b, X, Y, (u * .62)[:, None] * np.array([1., .94, .86]), P_[:, 6])
    ob += b
    ob += .10 * rozmyj(np.clip(ob - .75, 0, 4), 12) + .05 * rozmyj(ob, 60)
    dx = dy = zo = 0.
    for (t0, _, _, kx, _, _) in CIOSY:
        q = t - t0
        if q > 0:
            e = math.exp(-q / .11)
            dx += 15 * e * math.sin(64 * q) * np.sign(kx)
            dy += 11 * e * math.cos(57 * q)
            zo += .022 * e
    ob = kamera(ob, 1.025 + .02 * float(prog(2.2, 6.5, t)) + zo, dx, dy)
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('18-worek', klatka, SEK, 6.5)
