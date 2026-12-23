"""06 Ring: reflektory zapalają się jeden po drugim i zbiegają się na logo."""
from silnik import *

SEK = 6.5
CYR = 800
k, x, y = polozenie(cy=CYR)
hala = tlo('tlo_ring-ciemny_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
LAMPY = [(96., 137.), (310., 137.), (525., 139.), (748., 139.), (981., 139.)]
#        zapłon, cel startowy, cel końcowy, kolor, siła
CZ, BI = (1., .10, .07), (.92, .96, 1.)
R = [(.12, (-260, 1560), (300, 1530), CZ, 1.0), (.62, (1340, 1560), (780, 1530), CZ, 1.0),
     (1.12, (60, 1560), (420, 1530), BI, .75), (1.62, (1020, 1560), (660, 1530), BI, .75), (2.25, (540, 1540), (540, 1530), BI, 1.25)]
NR = [0, 4, 1, 3, 2]
DYM = np.pad(szum(21, 1500, 2600, 420, 5), ((0, H), (0, W)), mode='wrap')
DYM2 = np.pad(szum(22, 1500, 2600, 230, 5), ((0, H), (0, W)), mode='wrap')
MATA = prog(1455, 1480, yy) * (1 - prog(1572, 1580, yy))
SCIANA = 1 - prog(1380, 1470, yy)


@njit(fastmath=True, cache=True)
def wiazka(out, lx, ly, tx, ty, moc, r, g, b, dym):
    h, w = dym.shape
    ax, ay = tx - lx, ty - ly
    dl = math.sqrt(ax * ax + ay * ay)
    for j in range(100, h):
        for i in range(w):
            wz = ((i - lx) * ax + (j - ly) * ay) / dl
            if wz <= 0:
                continue
            wp = ((i - lx) * ay - (j - ly) * ax) / dl
            tt = wz / dl
            pol = 26. + 150. * tt
            e = abs(wp) / pol
            if e > 1.9:
                continue
            kon = 1. if j < 1500 else max(0., 1 - (j - 1500) / 90.)
            s = moc * math.exp(-1.6 * e ** 2.6) * (.070 + .34 * math.exp(-tt * 2.6)) * (.45 + 1.1 * dym[j, i]) * kon
            out[j, i, 0] += s * r
            out[j, i, 1] += s * g
            out[j, i, 2] += s * b


def moc(t, t0):
    a = t - t0
    if a < 0:
        return 0.
    return (.5 if a < .05 else .15 if a < .09 else 1 + .9 * math.exp(-(a - .09) / .16))


def klatka(t, i):
    dym = .6 * DYM[int(200 + 14 * t):, int(46 * t):][:H, :W] + .4 * DYM2[int(900 - 20 * t):, int(500 - 60 * t):][:H, :W]
    wia = np.zeros((H, W, 3), 'float32')
    sw = np.full((H, W, 3), .055, 'float32')
    lg = np.full((H, W, 3), .010, 'float32')
    lamp = np.zeros((H // 2, W // 2, 3), 'float32')
    zb = float(prog(2.0, 3.1, t))
    for (t0, ca, cb, barwa, si), nr in zip(R, NR):
        m = moc(t, t0) * si
        if m == 0:
            continue
        lx, ly = LAMPY[nr]
        p = wyjscie(t, t0, 3.1)
        tx = ca[0] + (cb[0] - ca[0]) * p + 46 * math.sin(.9 * t + nr * 1.7) * (.35 + .65 * (1 - zb))
        ty = 1530.
        wiazka(wia, lx, ly, tx, ty, m, *barwa, dym)
        c = np.array(barwa, 'float32')
        plama = np.exp(-((xx - tx) / 215) ** 2 - ((yy - 1525) / 62) ** 2)
        rozp = np.exp(-((xx - tx) / 520) ** 2 - ((yy - 1500) / 330) ** 2)
        sw += (m * (1.5 * plama * MATA + .50 * rozp + .035 * SCIANA))[..., None] * c
        # światło na znaku: snop przecina wysokość logo w tym miejscu
        lx2 = lx + (tx - lx) * (yy - ly) / (ty - ly)
        lg += (m * (.30 * np.exp(-((xx - lx2) / 120) ** 2) + .022))[..., None] * (.35 + .65 * c)
        pt = (int(lx / 2), int(ly / 2))
        cv2.circle(lamp, pt, 11, [float(v) for v in (c * .5 + .5) * m * 3.2], -1, cv2.LINE_AA)
    lam = lamp + cv2.GaussianBlur(lamp, (0, 0), 7) * .9 + rozmyj(lamp, 34) * .75 + cv2.GaussianBlur(lamp, (0, 0), sigmaX=26, sigmaY=.8) * .30
    pelne = float(prog(2.25, 2.75, t))
    ob = hala * sw * 2.6 + wia
    lg = lg * (1 - pelne) + pelne * (1 + .55 * gasnie(t, 2.30, .35, .1))
    aur = float(prog(2.2, 2.6, t))
    ob = ob * (1 - kr) + kol * lg
    if aur:
        g = rozmyj(kr[..., 0], 60) * (1 - kr[..., 0])
        ob += (g * aur * (.05 + .03 * math.sin(2 * t) + .25 * gasnie(t, 2.3, .4, .1)))[..., None] * np.array([1., .5, .45], 'float32')
    ob += wia * kr * .22 * (.6 + .8 * dym[..., None])           # odrobina mgły także przed znakiem
    ob += cv2.resize(lam, (W, H), interpolation=cv2.INTER_LINEAR)
    ob = kamera(ob, 1.0 + .05 * t / SEK + .012 * gasnie(t, 2.3, .25), cy=1000)
    return ton(ob, 1.35, i)


if __name__ == '__main__':
    film('06-ring', klatka, SEK, 5.8)
