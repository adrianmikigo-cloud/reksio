"""35 Tatuaż: na skórze widać kalkę, maszynka prowadzi kontur, cieniuje czernią i nabija czerwień. Na końcu świeży tusz łapie światło."""
from silnik import *

SEK = 8.5
k, x, y = polozenie()
M = {n: np.clip(m, 0, 1) for n, m in maski(k, x, y).items()}
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(35)
SK = tlo('tlo_skora-ludzka_9x16.jpg')
LS = SK.mean(-1)
FA = rozmyj(LS, 26)
FAK = np.clip(LS / np.maximum(cv2.GaussianBlur(LS, (0, 0), 5), .01), .5, 1.8)     # pory i zmarszczki
ZI = cv2.GaussianBlur(r.random((H, W)).astype('float32'), (0, 0), 1.1)
ZI = np.clip((ZI - ZI.mean()) / ZI.std() * .28 + .5, 0, 1)
SM = szum(6, W, H, 90, 4)
SM = prog(.42, .75, SM)
GX, GY = cv2.Sobel(rozmyj(FA, 20), cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(rozmyj(FA, 20), cv2.CV_32F, 0, 1, ksize=3)
s_ = 5.5 / max(np.percentile(np.hypot(GX, GY), 97), 1e-6)
UX, UY = np.clip(GX * s_, -8, 8), np.clip(GY * s_, -8, 8)                        # rysunek układa się na mięśniach

# ---------------------------------------------------------------- kontur w kolejności prowadzenia igły
rk = 1 - M['reksio']
GR = [(M['obwodka'] * rk, 1), (M['tarcza'] * rk, 1), (np.maximum(M['piesci-biale'], M['piesci-czerwone']) * rk, 1), (M['ring'] * (1 - M['obwodka']) * rk, 1),
      (M['reksio'], 0), (M['fight-team'], 0)]
seg = []
for m, _ in GR:
    cc, _h = cv2.findContours((m > .5).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    cc = [c[:, 0, :] for c in cc if len(c) > 34]
    cc.sort(key=lambda c: c[:, 0].min() if m is M['reksio'] or m is M['fight-team'] else c[:, 0].min() * .3 + c[:, 1].min())
    for c in cc:
        seg.append(np.roll(c, -int(c[:, 1].argmin()), 0))
dl = np.array([len(c) + 40 for c in seg], float)
T0, T1 = -.55, 4.05
gr = np.r_[0, np.cumsum(dl)] / dl.sum() * (T1 - T0) + T0
czas = np.full((H, W), 1e3, 'float32')
zero = np.full((H, W), 255, 'uint8')
PT, PX, PY = [], [], []
for c, a, b in zip(seg, gr[:-1], gr[1:]):
    n = len(c)
    tt = a + (b - a) * (40 + np.arange(n)) / (n + 40)
    czas[c[:, 1], c[:, 0]] = np.minimum(czas[c[:, 1], c[:, 0]], tt)
    zero[c[:, 1], c[:, 0]] = 0
    PT.append(tt), PX.append(c[:, 0]), PY.append(c[:, 1])
DK, lab = cv2.distanceTransformWithLabels(zero, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
lut = np.full(lab.max() + 1, 1e3, 'float32')
lut[lab[zero == 0]] = czas[zero == 0]
TL = lut[lab]
kon = np.zeros((H, W), 'float32')
for m, _ in GR:
    q = np.clip(m, 0, 1)
    kon = np.maximum(kon, prog(3.4, 1.8, np.abs(odl(q)) + .3 * (SM - .5)))
KON = cv2.GaussianBlur(kon, (0, 0), .6)
KAL = cv2.GaussianBlur(prog(2.6, .8, DK), (0, 0), .7) * (.55 + .45 * SM)

# ---------------------------------------------------------------- wypełnianie: strefa, od sekundy, do sekundy, kierunek
CZER_T = np.clip(M['CZA'], 0, 1)
ST = [('cza', CZER_T, 4.15, 5.25, 1), ('cz', M['reksio'], 5.35, 6.05, 1), ('cz', M['ring'] * (1 - M['obwodka']) * rk * (xx > 540), 6.05, 6.3, -1),
      ('cz', M['piesci-czerwone'] * rk, 6.3, 6.5, -1), ('cz', M['ring'] * (1 - M['obwodka']) * rk * (xx < 540), 6.5, 6.72, -1), ('cza', M['fight-team'], 6.78, 7.15, 1)]
TF = np.full((H, W), 1e3, 'float32')
CZA_M, CZE_M = np.zeros((H, W), 'float32'), np.zeros((H, W), 'float32')
RU = []
for typ, m, a, b, kier in ST:
    yy_, xx_ = np.where(m > .3)
    x0, x1, y0, y1 = xx_.min(), xx_.max(), yy_.min(), yy_.max()
    u = (xx - x0) / (x1 - x0)
    u = u if kier > 0 else 1 - u
    TF = np.where(m > .3, a + (b - a) * u + .10 * (SM - .5), TF)
    if typ == 'cza':
        CZA_M = np.maximum(CZA_M, m)
    else:
        CZE_M = np.maximum(CZE_M, m)
    RU.append((a, b, x0, x1, y0, y1, kier))
TF = cv2.erode(TF, np.ones((5, 5), 'uint8'))
PI = np.maximum(M['piesci-biale'], M['piesci-czerwone']) * rk
xt = np.where(CZER_T.max(0) > .3)[0]
TW = 4.15 + 1.1 * (xx - xt.min()) / (xt.max() - xt.min())                         # kontur pięści ustępuje, gdy dochodzi czerń
BIA_M = np.maximum(M['rama'], M['piesci-biale'] * rk)
PT, PX, PY = np.concatenate(PT), np.concatenate(PX).astype('float64'), np.concatenate(PY).astype('float64')


def igla(t):
    """Położenie igły."""
    if t <= T1:
        return float(np.interp(t, PT, PX)), float(np.interp(t, PT, PY)), 1.
    for j, (a, b, x0, x1, y0, y1, kier) in enumerate(RU):
        if t < b or j == len(RU) - 1:
            if t < a:                                                             # przejazd do następnej strefy
                xa, ya, _ = igla(T1) if j == 0 else igla(RU[j - 1][1] - 1e-4)
                aa = T1 if j == 0 else RU[j - 1][1]
                u = float(prog(aa, a, t))
                xb, yb, _ = igla(a)
                return xa + (xb - xa) * u, ya + (yb - ya) * u, 0.
            u = min((t - a) / (b - a), 1)
            u = u if kier > 0 else 1 - u
            return x0 + (x1 - x0) * u, (y0 + y1) / 2 + (y1 - y0) * .42 * math.sin(2 * math.pi * 5.2 * (t - a) + j), 1.


# ---------------------------------------------------------------- maszynka: bryła obrotowa policzona raz
SH, SWI, TIPX, TIPY = 2300, 1900, 160, 160
os_ = np.array([.60, .80]) / np.hypot(.60, .80)
sy, sx = np.mgrid[0:SH, 0:SWI].astype('float32')
s = (sx - TIPX) * os_[0] + (sy - TIPY) * os_[1]
c = -(sx - TIPX) * os_[1] + (sy - TIPY) * os_[0]
per = 1 + np.clip(s, 0, None) / 1500
q = np.clip(s, 0, None) / per
R = np.interp(q, [0, 34, 35, 60, 150, 152, 168, 170, 176, 500, 520, 522, 560, 562, 640, 960, 985, 1010, 1012, 3000],
              [1.6, 2.2, 7, 10, 25, 34, 34, 42, 47, 47, 42, 25, 25, 60, 74, 74, 68, 68, 40, 40]).astype('float32') * per
v = np.clip(c / R, -1, 1)                                                        # -1 z lewej (od światła) do 1
nz = np.sqrt(1 - v * v)
kr = np.clip((R - np.abs(c)) + .5, 0, 1) * (s > 0)
odb = np.interp(v, [-1, -.86, -.62, -.42, -.2, .1, .45, .7, .88, 1], [.05, .22, 1.35, .55, .16, .08, .05, .20, .34, .06]).astype('float32')
stal = odb[..., None] * np.array([.92, .96, 1.], 'float32') * .85
guma = (.012 + .045 * np.clip(-v * .7 + nz * .4, 0, 1) ** 2 + .05 * np.exp(-((v + .5) / .16) ** 2))[..., None] * np.array([1, 1, 1.06], 'float32')
kr_ = np.sin(q * .30 + v * 9) * np.sin(q * .30 - v * 9)
guma = guma * (.65 + .7 * prog(-.1, .35, kr_))[..., None]
lak = (.05 + .55 * np.clip(nz * .55 - v * .62, 0, 1) ** 1.6)[..., None] * np.array([1., .028, .030], 'float32') + (np.exp(-((v + .55) / .085) ** 2) * .9 + np.exp(-((v - .80) / .06) ** 2) * .10)[..., None] * np.array([1., .92, .90], 'float32')
MA = np.where(((q > 176) & (q < 500))[..., None], guma, stal)
MA = np.where(((q > 562) & (q < 985))[..., None], lak, MA)
for g in (584, 612, 930, 948):
    MA *= (1 - .8 * np.exp(-((q - g) / 3.2) ** 2))[..., None]
for g in (168, 176, 520, 562, 640):
    MA *= (1 - .45 * np.exp(-((q - g) / 4) ** 2))[..., None]
MA = np.dstack([MA * kr[..., None], kr])
B1, B2 = cv2.GaussianBlur(MA, (0, 0), 3.2), cv2.GaussianBlur(MA, (0, 0), 7)
w1, w2 = prog(180, 520, s)[..., None], prog(620, 1300, s)[..., None]
MA = (MA * (1 - w1) + B1 * w1) * (1 - w2) + B2 * w2
CI = cv2.GaussianBlur(kr, (0, 0), 5) * (1 - prog(0, 260, s)) + cv2.GaussianBlur(kr, (0, 0), 34) * prog(0, 260, s) * (1 - .75 * prog(300, 1500, s))
del sx, sy, s, c, per, q, R, v, nz, kr, odb, stal, guma, kr_, lak, B1, B2, w1, w2

LAMPA = (.16 + 1.12 * np.exp(-((xx - 520) / 640) ** 2 - ((yy - 800) / 760) ** 2)).astype('float32')
CIEP = np.array([1.02, .97, .93], 'float32')
SKO = np.minimum(SK, .62) * CIEP                                                  # bez przepalonego barku
POL = np.clip(FAK - 1, 0, None)
T_CZA, T_CZE = np.array([.040, .058, .105], 'float32'), np.array([.98, .055, .070], 'float32')
T_KAL = np.array([.24, .22, 1.02], 'float32')


def skora(t, i, T=None, dod=None, blask=0., bx=0., red=None, bi=None):
    """Skóra ze światłem lampy; T to przepuszczalność tuszu."""
    ob = SKO * LAMPA[..., None]
    if red is not None:
        ob = ob * (1 - red[..., None] * np.array([.02, .34, .36], 'float32'))
    if bi is not None:                                                             # biały pigment pod skórą
        b = np.clip(bi, 0, 1)[..., None] * .74
        ob = ob * (1 - b) + b * (np.array([.86, .83, .80], 'float32') * (LAMPA * (.55 + .45 * np.clip(FA / .22, .4, 1.5)) * (.75 + .25 * FAK))[..., None])
    if T is not None:
        ob = ob * T
    b = np.exp(-((xx + .45 * (yy - 850) - bx) / 150) ** 2) * blask
    ob += ((.05 + b) * POL * LAMPA * np.clip(FA / .2, .3, 1.4) * .55)[..., None] * np.array([1., .95, .9], 'float32')
    if dod is not None:
        ob += (b * dod * .085)[..., None] * np.array([1., .97, .94], 'float32')
    return ob


def odd(t):
    """Oddech: ledwo widoczne unoszenie."""
    return 1.012 + .007 * math.sin(2 * math.pi * t / 3)


def klatka(t, i):
    lk = KON * prog(-.015, .05, t - TL) * (1 - PI * prog(-.05, .25, t - TW))
    f = np.clip((t - TF) / .30, 0, 1)
    f = np.clip((f * 1.25 - ZI * .9) * 5 + f * .5, 0, 1) * (t > TF)
    ink_c, ink_r = np.maximum(lk, CZA_M * f), CZE_M * f
    swiez = np.maximum(KON * np.exp(-np.clip(t - TL, 0, 9) / .5) * (t > TL), np.maximum(CZA_M, CZE_M) * np.exp(-np.clip(t - TF, 0, 9) / .35) * (t > TF))
    konc = float(prog(6.9, 7.5, t))
    brud = rozmyj(np.clip(swiez, 0, 1), 9) * SM * 1.0 * (1 - konc)
    red = np.clip(rozmyj(np.maximum(KON * (t > TL), .6 * f * np.maximum(CZA_M, CZE_M)), 12) * 1.7, 0, 1) * (1 - .62 * konc)
    kal = KAL * (1 - prog(0, .1, t - TL)) * (1 - float(prog(4.0, 4.6, t)))
    T = 1 - kal[..., None] * .95 * (1 - T_KAL)
    T = T * (1 - ink_r[..., None] * (1 - T_CZE))
    T = T * (1 - np.clip(brud, 0, .8)[..., None] * .75 * (1 - np.array([.16, .13, .15], 'float32')))
    T = T * (1 - ink_c[..., None] * (1 - T_CZA))
    bi = BIA_M * prog(0, 1, (t - 4.9 - .9 * (yy - 440) / 640) / .8) * (1 - .3 * ZI)
    T = cv2.remap(T.astype('float32'), xx + UX, yy + UY, cv2.INTER_LINEAR)
    bi = cv2.remap(bi.astype('float32'), xx + UX, yy + UY, cv2.INTER_LINEAR)
    bx = -500 + 2100 * float(prog(7.05, 8.15, t))
    ob = skora(t, i, T, np.clip(np.maximum(ink_c, ink_r) + bi, 0, 1), 1.5, bx, red, bi)
    # maszynka, trzy położenia na klatkę: naturalna smuga ruchu
    wyj = float(prog(7.12, 7.75, t))
    if wyj < 1:
        px, py = [], []
        for d in (0, 1, 2):
            a, b, pr = igla(max(t - d / FPS / 3.4, T0 + .02))
            px.append(a), py.append(b)
        wys = 1 - igla(t)[2] + wyj * 3
        buz = 2.2 * math.sin(i * 2.4)
        am = np.zeros((H, W, 4), 'float32')
        cn = np.zeros((H, W), 'float32')
        for a, b in zip(px, py):
            dx = a - TIPX + os_[0] * (wys * 22 + buz) + 900 * wyj ** 1.6
            dy = b - TIPY + os_[1] * (wys * 22 + buz) + 1100 * wyj ** 1.6
            am += cv2.warpAffine(MA, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H)) / 3
            cn += cv2.warpAffine(CI, np.float32([[1, 0, dx + 6 + 34 * wys], [0, 1, dy + 3 + 20 * wys]]), (W, H)) / 3
        ob = ob * (1 - .62 * np.clip(cn, 0, 1))[..., None]
        ob = ob * (1 - am[..., 3:]) + am[..., :3] * (.55 + .6 * LAMPA)[..., None]
    zo = odd(t) + .035 * float(prog(6.9, 8.5, t)) + .05 * (1 - float(prog(0, 1.6, t)))
    return ton(kamera(ob, zo), 1.5, i)


def samo(t, i):
    """Pętla: sama skóra oddycha, a po niej wędruje światło lampy."""
    t = t % 6
    ob = skora(t, i, None, None, 1.6, 540 + 760 * math.sin(2 * math.pi * t / 6))
    return ton(kamera(ob, odd(t)), 1.5, i)


if __name__ == '__main__':
    start('35-tatuaz', klatka, SEK, 8.2, samo, 'skora')
