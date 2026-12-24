"""48 Aurora: zielono-fioletowe zasłony falują nad nocą, logo zapala się w ich świetle i wraca do kolorów klubu."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
SKY = ((.004 + .030 * (1 - yy / H))[..., None] * np.array([.55, .75, 1.3], 'float32'))
r = np.random.default_rng(48)
st = np.zeros((H, W), 'uint8')
sx = r.integers(0, W, 750)
sy = r.integers(0, 1350, 750)
for a in range(750):
    cv2.circle(st, (int(sx[a]), int(sy[a])), int(r.integers(1, 3)), int(r.integers(110, 256)), -1, cv2.LINE_AA)
STARS = cv2.GaussianBlur(st.astype('float32') / 255, (0, 0), .7)
HILL = prog(6, 26, yy - (1545 + 65 * np.sin(xx / 330) + 38 * np.sin(xx / 97)))
GLOW = rozmyj(kr[..., 0], 42)
GRN = np.array([.04, .85, .28], 'float32')
PUR = np.array([.45, .10, .55], 'float32')


def zaslona(t, base, phase, moc):
    curve = base + 235 * np.sin(xx / 430 + .55 * t + phase) + 120 * np.sin(xx / 165 - 1.15 * t + 2 * phase) + 36 * np.sin(xx / 53 + 2.2 * t + phase)
    d = (yy - curve) / 270
    band = np.exp(-d * d * 1.5) * (1 - prog(1180, 1380, yy))
    q = np.clip(-d * .5 + .35, 0, 1)
    col = GRN * (1 - q[..., None]) + PUR * q[..., None]
    rays = .86 + .14 * np.sin(xx * .07 + 2.4 * np.sin(xx / 400 + .7 * t + phase))
    return col * (band * rays * moc)[..., None]


def scena(t, i, moc_logo):
    ob = SKY + (STARS * (.75 + .25 * math.sin(1.7 * t)))[..., None] * np.array([.8, .85, 1.], 'float32') * .55
    ob = ob + zaslona(t, 430, 0., .68) + zaslona(t, 640, 2.1, .34)
    ob = ob * (1 - HILL[..., None]) + HILL[..., None] * np.array([.002, .003, .006], 'float32')
    if moc_logo > 0:
        ob += (GLOW * moc_logo * .18)[..., None] * GRN
        ob = ob * (1 - kr * moc_logo) + kol * moc_logo * 1.25
    ob = ob * WIN
    return ton(ob, 1.35, i)


def klatka(t, i):
    p1 = float(prog(2.2, 4.4, t)) * .72
    pfin = float(prog(5.4, 6.7, t))
    mo = p1 + pfin * .28
    framed = scena(t, i, min(mo, 1.))
    # scena rysuje już logo z mocą mo; finalne rozjaśnienie koloru dokładamy osobno
    return framed


def samo(t, i):
    return scena(t, i, 0.)


if __name__ == '__main__':
    start('48-aurora', klatka, SEK, 6.9, samo, 'aurora')
