"""42 Pryzmat: biały promień wchodzi z lewej, rozszczepia się i zapala logo pasmami tęczy."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
MM = maski(k, x, y)
WIN = winieta(.55)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
# paleta tęczy po przekątnej kadru
u = np.clip((xx * .65 + yy * .35) / 1500, 0, 1).ravel()
stops = np.array([0., .25, .5, .75, 1.])
pal = np.array([[.30, .02, .62], [.02, .10, .95], [.02, .72, .18], [.95, .78, .06], [.95, .05, .05]], 'float32')
SPECTRUM = np.stack([np.interp(u, stops, pal[:, c]) for c in range(3)], -1).reshape(H, W, 3).astype('float32')
DETAL = (.52 + .55 * np.clip(MM['BIA'], 0, 1) + .35 * np.clip(MM['CZE'], 0, 1)).astype('float32')
SPECTRUM = SPECTRUM * DETAL[..., None]
GLOW = SPECTRUM * rozmyj(kr[..., 0], 36)[..., None] * .55
BG = ((.004 + .010 * (1 - yy / H))[..., None] * np.array([.75, .9, 1.25], 'float32'))
# promień: od (-60,300) do (400,760)
x1, y1, dx, dy = -60., 300., 460., 460.
L2 = dx * dx + dy * dy
CPA = ((xx - x1) * dx + (yy - y1) * dy) / L2
CDI = np.abs((xx - x1) * dy - (yy - y1) * dx) / math.sqrt(L2)
BEAM = (np.exp(-(CDI / 24) ** 2) * prog(-.08, .04, CPA) * (1 - prog(.92, 1.08, CPA))).astype('float32')
BI = np.array([.92, .97, 1.1], 'float32')
dpt = np.hypot(xx - 400, yy - 760)
PT = np.exp(-(dpt / 34) ** 2)


def promien(t):
    pos = -.12 + 1.35 * ((t / 2.8) % 1)
    puls = np.exp(-((CPA - pos) / .14) ** 2)
    return BEAM[..., None] * BI * (.30 + 1.5 * puls[..., None]) * float(prog(.25, 1.1, t))


def klatka(t, i):
    ob = BG + promien(t)
    p = float(prog(1.0, 3.6, t))
    ob += SPECTRUM * kr * p * 1.7 + GLOW * p
    for t0 in (1.2, 2.4, 3.6):
        ob += (PT * gasnie(t, t0, .35, .05) * 1.6)[..., None] * BI
    pfin = float(prog(4.6, 5.9, t))
    if pfin > 0:
        swx = -120 + 1350 * float(prog(4.6, 5.9, t))
        sm = np.exp(-((xx - swx) / 85) ** 2) * kr[..., 0]
        ob = ob * (1 - kr * pfin) + kol * pfin + (sm * .8)[..., None] * BI
        ob += (rozmyj(kr[..., 0], 30) * pfin * .12)[..., None] * np.array([1., .8, .7], 'float32')
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .03 * float(prog(4.6, 7, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG + promien(t) * .8
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('42-pryzmat', klatka, SEK, 6.4, samo, 'pryzmat')
