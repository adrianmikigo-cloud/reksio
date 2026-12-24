"""46 Wireframe: węzły konturu łączą się w obrys znaku falą od góry, rzadsza siatka wypełnia środek, na końcu kolor klubu."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
M = maski(k, x, y)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
WIN = winieta(.55)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
GRID = np.zeros((H, W), 'float32')
GRID[::90, :] = .3
GRID[:, ::90] = .3
GRID = cv2.GaussianBlur(GRID, (0, 0), .7)
BG = ((.004 + .008 * (1 - yy / H))[..., None] * np.array([.7, .9, 1.3], 'float32')
      + GRID[..., None] * np.array([.015, .03, .055], 'float32'))
r = np.random.default_rng(46)
# węzły: gęste na konturze (obrys), rzadsze w środku
cx_, cy_ = obrys(M['ALL'], 15)
CONTOUR = np.c_[cx_, cy_]
INNER = punkty_w(M['ALL'], 340, r, kraw=10., kr=.8)
pts = np.vstack([CONTOUR, INNER]).astype('float64')
NC = len(CONTOUR)
# krawędzie: łańcuch konturu + krótkie połączenia wewnątrz (tylko bliskie pary)
ED = [(i, (i + 1) % NC) for i in range(NC)]
d2 = ((pts[NC:, None, :] - pts[None, :, :]) ** 2).sum(-1)
for a in range(len(INNER)):
    for b in np.argsort(d2[a])[:3]:
        if d2[a, b] < 95 ** 2:
            ED.append((NC + a, int(b)))
ED = np.array(sorted(set((min(a, b), max(a, b)) for a, b in ED)), 'int32')
EKEY = (pts[ED[:, 0], 1] + pts[ED[:, 1], 1]) / 2 / H
ORDER = np.argsort(EKEY)
ED, EKEY = ED[ORDER], EKEY[ORDER]
NKEY = pts[:, 1] / H
NCOL = np.where(r.random(len(pts))[:, None] < .4, np.array([1., .14, .11], 'float32'), np.array([.92, .95, 1.], 'float32')).astype('float64')
P1 = (pts[ED[:, 0]] * 8).astype('int32')
P2 = (pts[ED[:, 1]] * 8).astype('int32')
CZC = np.array([.95, .12, .10], 'float32')
r2 = np.random.default_rng(460)
KON = np.zeros((H, W), 'uint8')
rp = np.c_[r2.uniform(0, W, 160), r2.uniform(0, H, 160)]
for a in range(159):
    cv2.line(KON, tuple(rp[a].astype(int)), tuple(rp[a + 1].astype(int)), 90, 1, cv2.LINE_AA)
KONF = cv2.GaussianBlur(KON.astype('float32') / 255, (0, 0), 1.2)


def klatka(t, i):
    ob = BG.copy()
    rev = float(prog(.8, 4.8, t)) * 1.04
    n = int((EKEY < rev).sum())
    if n > 0:
        img = np.zeros((H, W), 'uint8')
        for a in range(n):
            cv2.line(img, tuple(P1[a]), tuple(P2[a]), 255, 3, cv2.LINE_AA, 3)
        seln = np.where(NKEY < rev)[0]
        for a in seln:
            cv2.circle(img, tuple((pts[a] * 8).astype(int)), 26, 255, -1, cv2.LINE_AA, 3)
        edges = img.astype('float32') / 255
        glow = rozmyj(edges, 5)
        ob += edges[..., None] * CZC * 1.35 + glow[..., None] * CZC * .55
    pfin = float(prog(5.0, 6.4, t))
    if pfin > 0:
        ob = ob * (1 - kr * pfin) + kol * pfin * (1 + .3 * gasnie(t, 5.0, .45, .08))
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .05 * float(prog(5.0, 7.5, t)), cy=850), 1.35, i)


if __name__ == '__main__':
    start('46-wireframe', klatka, SEK, 6.9, lambda t, i: ton(kamera(BG + KONF[..., None] * np.array([.10, .16, .28], 'float32') * (.7 + .3 * math.sin(2 * math.pi * t / 3)), 1.04 + .02 * math.sin(2 * math.pi * t / 6), 12 * math.sin(2 * math.pi * t / 6), cy=900) * WIN, 1.35, i), 'wireframe')
