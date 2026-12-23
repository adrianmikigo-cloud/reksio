"""15 Kałuża: nocny deszcz, mokry asfalt, a w kałuży odbija się neon z logo. Deszcz cichnie i odbicie się uspokaja."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
F = 3
w2, h2 = W // F, H // F
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
asf = tlo('tlo_kaluza_9x16.jpg')
lum = asf.mean(-1)

# lustro wody: ciemny, gładki środek zdjęcia
gl = rozmyj(np.abs(lum - rozmyj(lum, 3)), 5)
el = ((xx - 520) / 545) ** 2 + ((yy - 930) / 860) ** 2
wst = ((gl < .0045) & (el < 1.02)).astype('uint8')
wst = cv2.morphologyEx(wst, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
n, lab, st, _ = cv2.connectedComponentsWithStats(wst)
wst = (lab == 1 + int(st[1:, 4].argmax())).astype('uint8')
cc, _ = cv2.findContours(wst, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
wst = cv2.drawContours(np.zeros_like(wst), cc, -1, 1, -1)
WODA = rozmyj(cv2.morphologyEx(wst, cv2.MORPH_OPEN, np.ones((9, 9), 'uint8')).astype('float32'), 4)

# neon: jasne rurki z logo i lekko wypełnione pola
M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
lit = M['reksio']
bia = np.clip(M['obwodka'] - M['tarcza'], 0, 1) * (1 - lit)
bia = np.maximum(bia, M['piesci-biale'] * (1 - lit))
cze = np.maximum(np.maximum(M['ring'] * (1 - M['obwodka']), M['piesci-czerwone'] * (1 - lit)), lit)
BIEL, CZER = np.array([1.0, .97, .93], 'float32'), np.array([.92, .022, .026], 'float32')
#   kolejne sekcje neonu i chwila zapłonu
SEKCJE = [(bia, BIEL, 1.10), (cze, CZER, 1.75), (M['fight-team'], BIEL, 2.35)]
SW = []
for m, c, t0 in SEKCJE:
    r_ = np.clip(odl(m) / 7, 0, 1)
    rd = m * (.80 + .55 * r_)
    SW.append(((rd[..., None] * c * 1.15 + ((rozmyj(m, 14) * .24 + rozmyj(m, 48) * .20) * (1 - (.75 * cze if c is BIEL else 0)))[..., None] * c).astype('float32'), (rozmyj(m, 170) * 3.2)[..., None] * c, t0))
TARCZA = (M['tarcza'] * (1 - lit))[..., None]

# odległa łuna miasta odbita w wodzie: chłodna u góry, czerwona przy brzegu
ZACHOD = (np.exp(-((yy - 60) / 330) ** 2) * .035)[..., None] * np.array([.45, .65, 1.], 'float32') + (np.exp(-(((xx - 40) / 260) ** 2 + ((yy - 230) / 420) ** 2)) * .10)[..., None] * np.array([1., .10, .07], 'float32')

# krople: chwila, miejsce, siła; deszcz słabnie
r = np.random.default_rng(15)
KR = [(.10, 540, 830, 2.6), (3.0, 330, 1330, 1.0), (3.9, 760, 520, .7), (4.8, 620, 1290, .55)]
t = .15
while t < 5.6:
    gest = 74 * (1 - float(prog(1.2, 4.0, t))) + 1.6
    t += r.exponential(1 / gest)
    a, b = r.uniform(0, 1) ** .5, r.uniform(0, 2 * math.pi)
    KR.append((t, 520 + 500 * a * math.cos(b), 930 + 820 * a * math.sin(b), r.uniform(.25, .75) * (1 - .4 * float(prog(1, 4, t)))))
KR.sort()


def fale():
    """Równanie falowe na siatce 1/3 kadru, liczone raz przed zapisem klatek."""
    brz = cv2.resize(WODA, (w2, h2), interpolation=cv2.INTER_AREA)
    u = np.zeros((h2, w2), 'float32')
    v = np.zeros_like(u)
    gy, gx = np.mgrid[0:h2, 0:w2].astype('float32')
    out = np.zeros((round(SEK * FPS), h2, w2), 'float16')
    POD = 4
    jj = 0
    ker = np.array([[.05, .2, .05], [.2, -1, .2], [.05, .2, .05]], 'float32')
    for i in range(len(out)):
        for s in range(POD):
            tt = (i + s / POD) / FPS
            while jj < len(KR) and KR[jj][0] <= tt:
                _, a, b, si = KR[jj]
                R = 2.6 + 2.4 * si
                q = ((gx - a / F) ** 2 + (gy - b / F) ** 2) / R ** 2
                v -= si * 2.3 * (1 - q) * np.exp(-q)
                jj += 1
            v += .42 * cv2.filter2D(u, -1, ker)
            v *= .9915
            u += v
            u *= .9985 * (.25 + .75 * brz)
        out[i] = u
    return out


FALE = fale()
SMUGI = [(r.uniform(0, 7.5), r.uniform(-60, W), r.uniform(0, H), r.uniform(60, 170), r.uniform(.3, 1)) for _ in range(900)]


def zapal(t, t0):
    """Neon rozgrzewa się dwoma miękkimi pyknięciami, bez stroboskopu."""
    if t < t0:
        return 0.
    a = t - t0
    return float(.45 * prog(0, .06, a) * (1 - .55 * prog(.10, .24, a)) + .75 * prog(.30, .62, a) * (1 + .22 * math.exp(-max(a - .62, 0) / .35)))


def klatka(t, i):
    u = cv2.resize(cv2.GaussianBlur(FALE[min(i, len(FALE) - 1)].astype('float32'), (0, 0), .9), (W, H), interpolation=cv2.INTER_CUBIC)
    gy, gx = np.gradient(u)
    lekko = .8 * np.sin(yy / 46 + 1.3 * t) + .5 * np.sin(yy / 21 - 1.9 * t + xx / 90)
    px = np.clip(-gx * 78, -120, 120) + lekko * .9
    py = np.clip(-gy * 78, -120, 120)
    neon = np.zeros((H, W, 3), 'float32')
    dal = np.zeros((H, W, 3), 'float32')
    for a, b, t0 in SW:
        e = zapal(t, t0)
        if e > 0:
            neon += a * e
            dal += b * e
    od = cv2.remap(neon, xx + px, yy + py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ta = cv2.remap(TARCZA, xx + px, yy + py, cv2.INTER_LINEAR)[..., None]
    wo = asf * np.array([.30, .34, .42], 'float32') + od * .95 + ZACHOD * (.55 + .45 * od.max(-1, keepdims=True))
    # grzbiety fal łapią światło neonu i latarni
    bl = np.clip(gx * 1.9 - gy * 2.6, 0, 3)
    wo += (bl ** 1.5)[..., None] * (np.array([.20, .25, .34], 'float32') + rozmyj(neon, 70) * 1.6)
    wo *= 1 + np.clip(gy * 1.2, -.35, .5)[..., None]
    wo = wo * (1 - .45 * ta * min(zapal(t, 1.10), 1))
    # asfalt: mokre kamyki odbijają kolor neonu
    kam = asf * (.62 + dal * 7) + (np.clip(lum - .05, 0, 1))[..., None] * dal * 9
    ob = kam * (1 - WODA[..., None]) + wo * WODA[..., None]
    # błyski rozprysku w miejscach uderzeń
    buf = np.zeros((H, W, 3), 'float32')
    X, Y, C, R = [], [], [], []
    for (t0, a, b, si) in KR:
        q = t - t0
        if 0 <= q < .34:
            nn = 5 + int(9 * si)
            for j in range(nn):
                f = 6.283 * j / nn + a
                v = (90 + 60 * math.sin(17 * j + b)) * (.6 + si)
                X.append(a + math.cos(f) * v * q * 1.2)
                Y.append(b + math.sin(f) * v * q * .8 - 260 * si ** .5 * q + 900 * q * q)
                e = (1 - q / .34) * (.35 + .4 * si)
                C.append((e * .8, e * .9, e))
                R.append(1.5 + 1.2 * si)
    if X:
        punkty(buf, np.array(X), np.array(Y), np.array(C), np.array(R))
    # smugi deszczu w powietrzu
    ile = 1 - .93 * float(prog(1.6, 4.4, t))
    war = np.zeros((H, W), 'uint8')
    for j, (f, a, b, dl, js) in enumerate(SMUGI[:int(len(SMUGI) * .16 * ile) + 3]):
        q = (b + (t + f) * 3900) % (H + 400) - 200
        a_ = (a + 137 * int((b + (t + f) * 3900) // (H + 400))) % W
        cv2.line(war, (int(a_ * 8), int(q * 8)), (int((a_ - dl * .06) * 8), int((q + dl) * 8)), int(150 * js), 1, cv2.LINE_AA, 3)
    ob = ob + buf * (.5 + rozmyj(neon, 70) * 2) + cv2.GaussianBlur(war, (0, 0), .8).astype('float32')[..., None] / 255 * np.array([.10, .115, .14], 'float32')
    ob += .10 * rozmyj(np.clip(ob - .55, 0, 4), 10) + .10 * rozmyj(ob, 50)
    ob = kamera(ob, 1.09 - .06 * min(t / SEK, 1))
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('15-kaluza', klatka, SEK, 7.1)
