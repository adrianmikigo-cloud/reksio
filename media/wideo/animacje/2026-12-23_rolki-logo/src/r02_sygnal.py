"""02 Sygnał na niebie: reflektor z zamku się włącza, szuka miejsca na chmurach i ustawia ostrość."""
from silnik import *
from numba import prange

SEK = 7.5
b = tlo('tlo_miasto-noca_9x16.jpg')
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
HOR = 1330.                                       # powyżej: niebo, poniżej: wzgórza i miasto
SRC = (112., 1383.)                               # zamek na wzgórzu
CEL, R = (540., 760.), 465.
jas = b.mean(-1)
FAKT = cv2.GaussianBlur(np.clip(jas / (rozmyj(jas, 70) + 1e-3), .35, 1.9), (0, 0), 1.3)
NIEBO = 1 - prog(HOR - 120, HOR + 5, yy)          # ile piksel „jest niebem”
# linia wzgórz: ciemniejsze niż niebo nad nimi
WYS = np.clip((HOR - 40 - yy) / (HOR - 40), 0, 1) ** .8
ks = R * .86 / 582
mono = (SVG / 'reksio_logo_mono_czarny.svg').read_text()
zn = np.maximum.reduce([maska(sciezka(i, mono), ks, CEL[0] - 590 * ks, CEL[1] - 532 * ks) for i in ('ring', 'tarcza', 'reksio', 'fight-team')])
OSTR = [1.6, 5, 14, 34, 70]
ZN = [cv2.GaussianBlur(zn, (0, 0), s) if s < 10 else rozmyj(zn, s) for s in OSTR]
okna = (b.max(-1) > .30) & (yy > HOR + 40) & (b[..., 0] > b[..., 2] * 1.6)
n, lab, st, sr = cv2.connectedComponentsWithStats(okna.astype('uint8'))
rng = np.random.default_rng(8)
faza = rng.random(n).astype('float32')
gasna = (rng.random(n) < .12) & (st[:, 4] < 420)      # bez tła i dużych plam światła
KOLR = np.array([.86, .94, 1.], 'float32')


@njit(parallel=False, fastmath=True, cache=True)
def oswietl(ob, fakt, znak, cx, cy, r, moc, snop, sx, sy, t, ostro):
    h, w = fakt.shape
    ax, ay = cx - sx, cy - sy
    dl = math.sqrt(ax * ax + ay * ay)
    out = np.empty((h, w, 3), np.float32)
    kr0, kr1 = 1.02 + .10 * (1 - ostro), .90 - .28 * (1 - ostro)
    for j in range(h):
        zi = min(max((j - 1290.) / 70., 0.), 1.)       # 1 = ziemia
        zi = zi * zi * (3 - 2 * zi)
        for i in range(w):
            f = fakt[j, i]
            d = math.sqrt((i - cx) ** 2 + (j - cy) ** 2) / r + .07 * (f - 1)
            u = min(max((kr0 - d) / (kr0 - kr1), 0.), 1.)
            krag = u * u * (3 - 2 * u) * (1.02 - .34 * min(d, 1.) ** 2) * (1 - zi)
            z = znak[j, i] * krag
            chm = min(max(.66 + .78 * (f - 1), .16), 1.25)
            L = moc * (krag - .985 * z) * chm
            tl = (.62 + .38 * zi) * (1 - .45 * moc * z)
            # poświata wokół kręgu
            L += moc * .050 * math.exp(-max(d - 1, 0.) * 2.4) * (1 - u) * (1 - zi) * f
            # snop
            wz = ((i - sx) * ax + (j - sy) * ay) / dl
            if wz > 0:
                wp = ((i - sx) * ay - (j - sy) * ax) / dl
                tt = min(wz / dl, 1.)
                pol = 4. + (r * .84 - 4.) * tt
                e = abs(wp) / pol
                if e < 2.2:
                    s = math.exp(-1.3 * e ** 3.2) * (.0095 / (tt + .024) + .085 * (1 - .35 * tt)) * (1 - u)
                    s *= .80 + .35 * (f - 1) * (1 - zi) + .10 * math.sin(.021 * wz - 5 * t + .02 * wp)
                    L += snop * s
            ds = math.sqrt((i - sx) ** 2 + (j - sy) ** 2)
            L += snop * (1.3 * math.exp(-ds / 9.) + .16 * math.exp(-ds / 46.))
            out[j, i, 0] = ob[j, i, 0] * tl + L * .86
            out[j, i, 1] = ob[j, i, 1] * tl + L * .94
            out[j, i, 2] = ob[j, i, 2] * tl + L
    return out


def zapal(t):
    a = t - .30
    if a < 0:
        return 0.
    if a < .36:
        return (.35, .0, .7, .15)[min(int(a / .09), 3)]
    return 1.


def klatka(t, i):
    dx = 26 * (t - 5) * WYS + 6 * np.sin(yy / 170 + .5 * t) * WYS     # chmury płyną tym szybciej, im wyżej
    mx, my = xx - dx, yy + 4 * np.sin(xx / 210 + .4 * t) * WYS
    ob = cv2.remap(b, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = cv2.remap(FAKT, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if gasna.any():
        mig = np.ones(n, 'float32')
        mig[gasna] = (np.mod(faza[gasna] * 9 + t, 9) > 2.2) * .85 + .15
        ob = ob * cv2.GaussianBlur(mig[lab], (0, 0), 1.5)[..., None]
    m = zapal(t)
    p = wyjscie(t, .75, 2.45)                      # przejazd kręgu przez niebo
    w = 1 - p
    kol = math.sin(p * math.pi) * -150
    cx = CEL[0] + w * 760 + 7 * math.sin(.9 * t)
    cy = CEL[1] + w * 260 + kol + 5 * math.sin(1.3 * t + 1)
    if t > 2.0:                                    # lekkie dobicie na miejsce
        cx -= 26 * math.exp(-(t - 2.0) / .28) * math.sin((t - 2.0) * 9)
    ost = float(prog(2.25, 3.15, t))
    s = (1 - ost) * (len(OSTR) - 1)
    a = min(int(s), len(OSTR) - 2)
    z = ZN[a] * (1 - (s - a)) + ZN[a + 1] * (s - a)
    z = cv2.warpAffine(z, np.array([[1, 0, cx - CEL[0]], [0, 1, cy - CEL[1]]], 'float32'), (W, H)) * float(prog(1.7, 2.7, t))
    m *= 1 + .35 * gasnie(t, 3.0, .35, .12)
    o = oswietl(ob, f, z, cx, cy, R * (1 + .10 * (1 - ost)), m, m, *SRC, t, ost)
    o = kamera(o, 1 + .035 * t / SEK, cy=1100)
    return ton(o, 1.7, i)


if __name__ == '__main__':
    film('02-sygnal', klatka, SEK, 6.6)
