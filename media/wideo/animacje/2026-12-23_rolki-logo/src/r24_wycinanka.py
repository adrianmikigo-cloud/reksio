"""24 Wycinanka: warstwy kolorowego papieru rozsuwają się jak pudełko z głębią, a z kartonu składa się logo."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(24)

# faktura papieru: włókna i drobne ziarno, wspólna dla wszystkich arkuszy
wl = szum(1, W + 200, H + 200, 7, 2)
wl2 = cv2.GaussianBlur(r.normal(0, 1, (H + 200, W + 200)).astype('float32'), (0, 0), sigmaX=5, sigmaY=.8)
wl3 = cv2.GaussianBlur(r.normal(0, 1, (H + 200, W + 200)).astype('float32'), (0, 0), sigmaX=.9, sigmaY=4)
FAK = (wl - wl.mean()) * 1.3 + (wl2 / wl2.std() + wl3 / wl3.std()) * .16
gy, gx = np.gradient(cv2.GaussianBlur(FAK, (0, 0), .8))
FAK = np.clip(1 + .10 * FAK + .55 * (gx + gy), .72, 1.28).astype('float32')

# ---- otwory w kolejnych arkuszach: kształt tarczy powiększany i falowany
SD = odl(np.maximum(M['obwodka'], M['reksio'] * (yy < 1000)))
SD = cv2.GaussianBlur(odl(M['ALL']), (0, 0), 26)
kt = np.arctan2(yy - 850, xx - 540)
#           odległość od logo, kolor, falowanie
KOL = [(.030, .0045, .006), (.085, .008, .010), (.20, .013, .014), (.42, .022, .020), (.62, .045, .036), (.80, .60, .50)]
ODS = [58, 128, 206, 292, 388]
FAL = []
for j in range(5):
    n = np.pad(szum(30 + j, 1100, 2000, 300, 2), ((0, 0), (0, 0)))[:H, :W]
    FAL.append(((n - .5) * (46 + 26 * j) + (7 + 3 * j) * np.sin(kt * (5 + j) + j * 1.3)).astype('float32'))
T0 = [.62, .47, .33, .20, .08]                     # od głębi do wierzchu: kto kiedy się rozsuwa


def spr(t, a, d=.62):
    """Sprężyste dojście 0..1 z lekkim przestrzałem."""
    u = max(t - a, 0) / d
    return 1 - math.exp(-5.2 * u) * math.cos(6.4 * u) if u > 0 else 0.


def cien(m, dx, dy, s):
    q = rozmyj(m, s) if s > 1.2 else m
    return cv2.warpAffine(q, np.array([[1, 0, dx], [0, 1, dy]], 'float32'), (W, H), borderMode=cv2.BORDER_REPLICATE)


def pudelko(t, kl):
    """Arkusze jeden nad drugim, każdy rzuca cień na głębszy."""
    lx, ly = 10 + 5 * math.sin(kl), 15 + 4 * math.cos(kl * .8)
    ob = np.array(KOL[0], 'float32') * FAK[:H, :W, None] * (1.05 - .25 * prog(200, 700, np.hypot(xx - 540, yy - 850)))[..., None]
    for j in range(5):                             # j=0 najgłębszy
        s = spr(t, T0[j], .75)
        R = -60 + (ODS[j] + 60) * s
        d = -SD - R - FAL[j] * min(s, 1) - 3.5 * math.sin(1.1 * t + j) * min(s, 1)
        m = np.clip(d + .5, 0, 1)                  # 1 = papier, 0 = otwór
        c = cien(m, lx * (1 + .25 * j), ly * (1 + .25 * j), 15 + 3 * j)
        c2 = cien(m, 3, 4, 4)
        ob = ob * (1 - .62 * c[..., None]) * (1 - .30 * c2[..., None])
        kr_ = np.clip(1 - np.abs(d - 1.6) / 1.7, 0, 1)
        ox, oy = 37 * j % 190, 61 * j % 190
        pap = np.array(KOL[j + 1], 'float32') * FAK[oy:oy + H, ox:ox + W, None]
        pap = pap * (1.06 - .16 * prog(0, 1, yy / H))[..., None] + (kr_ * .11 * (1 + j * .3))[..., None] * np.array([1., .80, .74], 'float32')
        ob = ob * (1 - m[..., None]) + pap * m[..., None]
    return ob


# ---- logo z kartonu: kolejne elementy, kolejność i wysokość nad pudełkiem
BI, CZ, CA = np.array([.86, .81, .74], 'float32'), np.array([.64, .020, .022], 'float32'), np.array([.013, .012, .014], 'float32')
EL = []


def dodaj(m, c, t0, wys, os_=None, dy=0., kat=0.):
    ys, xs = np.nonzero(m > .02)
    if not len(ys):
        return
    EL.append(dict(m=m.astype('float32'), c=c, t=t0, w=wys, s=(xs.mean(), ys.mean()) if os_ is None else os_, dy=dy, kat=kat))


tar = M['obwodka']
lab, nr = czesci(M['ring'] * (1 - tar))
rn = M['ring'] * (1 - tar)
lewy, prawy = rn * (xx < 540), rn * (xx >= 540)
dodaj(lewy, CZ, 1.30, 1.0, (400, 760), 0, 34)
dodaj(prawy, CZ, 1.42, 1.0, (680, 760), 0, -34)
dodaj(tar, BI, 1.62, 1.6, (540, 800), 0, 0)
dodaj(M['tarcza'], CA, 1.86, .7, (540, 780), 0, 0)
dodaj(M['piesci-biale'], BI, 2.14, .6, None, 0, -12)
dodaj(M['piesci-czerwone'], CZ, 2.28, .6, None, 0, 12)
lab, nr = czesci(M['reksio'])
for j, n in enumerate(nr):
    m = M['reksio'] * cv2.dilate((lab == n).astype('uint8'), np.ones((5, 5), 'uint8'))
    dodaj(m, CZ, 2.45 + .10 * j, 1.5, None, 0, (-1) ** j * 16)
lab, nr = czesci(M['fight-team'])
for j, n in enumerate(nr):
    m = M['fight-team'] * cv2.dilate((lab == n).astype('uint8'), np.ones((5, 5), 'uint8'))
    dodaj(m, BI, 3.05 + .05 * j, 1.1, None, 0, (-1) ** j * 14)
for e in EL:                                       # wycinki, żeby klatka liczyła się szybko
    d = odl(e['m'])
    e['kr'] = np.clip(1 - np.abs(d - 1.4) / 1.5, 0, 1).astype('float32')


def klatka(t, i):
    kl = .55 * t
    ob = pudelko(t, kl)
    lx, ly = .55 + .28 * math.sin(kl), .80 + .2 * math.cos(kl * .8)
    for j, e in enumerate(EL):
        a = t - e['t']
        if a <= 0:
            continue
        s = spr(t, e['t'], .50)
        q = max(1 - s, -.2)
        ska = 1 + .55 * q if a < .9 else 1.
        wys = e['w'] * (1 + 7 * max(q, 0)) + .12 * math.sin(1.3 * t + j)
        m, kk = e['m'], e['kr']
        if a < .9:
            A = cv2.getRotationMatrix2D(e['s'], e['kat'] * q, ska)
            A[1, 2] += 130 * max(q, 0) ** 2
            m = cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_LINEAR)
            kk = cv2.warpAffine(kk, A, (W, H), flags=cv2.INTER_LINEAR)
        al = min(a / .10, 1)
        c1 = cien(m, lx * 9 * wys, ly * 9 * wys, 5 + 5 * wys)
        c2 = cien(m, 2.5, 3.5, 3)
        ob = ob * (1 - (.60 * al / (1 + .10 * wys)) * c1[..., None]) * (1 - .28 * al * c2[..., None])
        ox, oy = 53 * j % 190, 29 * j % 190
        pap = e['c'] * FAK[oy:oy + H, ox:ox + W, None] + (kk * (.10 if e['c'][0] > .1 else .045))[..., None] * np.array([1., .93, .88], 'float32')
        mm = (m * al)[..., None]
        ob = ob * (1 - mm) + pap * mm
    # ciepłe światło z góry, z lewej
    sw = .80 + .38 * np.exp(-(((xx - 300 - 60 * math.sin(kl)) / 700) ** 2 + ((yy - 420) / 900) ** 2))
    ob = ob * sw[..., None] * np.array([1.05, 1.0, .95], 'float32')
    ob += .05 * rozmyj(np.clip(ob - .6, 0, 4), 18)
    ob = kamera(ob, 1.07 - .05 * wyjscie(t, 0, 3.4) + .02 * float(prog(3.4, 7, t)), 5 * math.sin(.6 * t), 3 * math.cos(.5 * t))
    return ton(ob, 1.35, i)


def samo(t, i):
    ob = pudelko(9 + t, .8 * math.sin(math.pi * t / 3.5))
    sw = .80 + .38 * np.exp(-(((xx - 300) / 700) ** 2 + ((yy - 420) / 900) ** 2))
    return ton(kamera(ob * sw[..., None] * np.array([1.05, 1.0, .95], 'float32'), 1.03), 1.35, i)


if __name__ == '__main__':
    start('24-wycinanka', klatka, SEK, 6.4, samo, 'wycinanka')
