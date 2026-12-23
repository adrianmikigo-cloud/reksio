"""14 Dym: kłęby wpadają do ciemnej sali, skręcają się i gęstnieją w logo."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
sala = tlo('tlo_sala-ciemna_9x16.jpg') * winieta(.55)
F = 2                                              # dym liczony w połowie rozdzielczości
w2, h2 = W // F, H // F
yy, xx = np.mgrid[0:h2, 0:w2].astype('float32')
L2 = cv2.resize(np.dstack([kol, kr]), (w2, h2), interpolation=cv2.INTER_AREA)
PAD = 700
L2 = np.pad(L2, ((PAD, PAD), (PAD, PAD), (0, 0)))
L2m = rozmyj(L2, 9)


def wir(z, skala, n=1024):
    """Pole prędkości bez źródeł (rotacja szumu): dym się zwija, a nie rozjeżdża."""
    s = szum(z, n, n, skala, 4)
    s = (s - s.mean()) / s.std()
    gy, gx = np.roll(s, -1, 0) - np.roll(s, 1, 0), np.roll(s, -1, 1) - np.roll(s, 1, 1)
    v = np.dstack([gy, -gx]).astype('float32')
    return v / np.sqrt((v ** 2).sum(-1).mean())


POLA = [wir(80 + j, s) for j, s in enumerate((420, 300, 230, 330, 200, 260))]
CHM = [np.pad(szum(90 + j, 1200, 1200, s, 5), ((0, h2), (0, w2)), mode='wrap') for j, s in enumerate((420, 300))]


def cofnij(s, t, n=14):
    """Skąd przyszedł dym: n kroków wstecz po zmiennym polu wirów."""
    px, py = xx.copy(), yy.copy()
    for j in range(n):
        q = (j + .5) / n
        v = POLA[j % 6]
        u = cv2.remap(v, (px + 31 * t + 90 * j) % 1023, (py + 22 * t + 57 * j) % 1023, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        m = s * 520 / n * (.45 + .9 * q)
        bok = np.tanh((xx - w2 / 2) / 70) * .25 * s * 420 / n
        px += u[..., 0] * m * .62 - bok * q
        py += u[..., 1] * m * .62 - s * 300 / n * (.6 + .8 * q)
    return px, py


def klatka(t, i):
    s = (1 - prog(-.9, 3.3, t)) ** 1.25 * 1.0
    if t > 3.29:
        s = 0.
    q = float(prog(.0, .36, s))
    if s > .0005:                                  # dym to uśrednione kłęby o różnym wieku: rzadkie, miękkie, z drobnym włóknem
        a = 0.
        n = 6 if s > .05 else 3
        for j in range(n):
            u = (j + .5) / n - .5
            px, py = cofnij(s * (1 + .62 * u), t + .8 * u * q, 11)
            zr = L2 if (j % 3 == 1 and s < .5) else L2m
            a = a + cv2.remap(zr, (px + PAD).astype('float32'), (py + PAD).astype('float32'), cv2.INTER_LINEAR) / n
    else:
        a = L2[PAD:PAD + h2, PAD:PAD + w2]
    f = CHM[0][int(200 + 26 * t):, int(100 + 40 * t):][:h2, :w2]
    g = CHM[1][int(900 - 60 * t):, int(500 - 20 * t):][:h2, :w2]
    # ciemna tarcza też jest dymem: szary odcień zamiast czerni, póki się kłębi
    gest = a[..., 3]
    lum = a[..., :3].max(-1, keepdims=True)
    fak = np.clip(1.9 * f * g * 2 - .12, .10, 1.25)[..., None]
    odc = np.array([.205, .200, .215], 'float32') * gest[..., None] + a[..., :3] * np.array([.20, .13, .13], 'float32') + .055 * np.minimum(lum, 1)
    lam = 1 + 1.1 * np.exp(-((yy - 420) / 230) ** 2)[..., None]   # lampy pod sufitem podświetlają kłęby
    dym = a[..., :3] * (1 - q) + odc * fak * lam * q
    kryc = gest * (1 - q + q * np.clip(fak[..., 0], 0, 1) * .62)
    # tło: sala i smugi dymu w świetle lamp
    ob = sala * (.55 + .45 * float(prog(0, 1.4, t)))
    mg = np.clip(1.5 * f * g * 2 - .42, 0, 1) * (.42 + .5 * np.exp(-((yy - 700) / 260) ** 2))
    mg = cv2.resize(mg.astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)
    sw = cv2.resize(rozmyj(ob, 60), (W, H)) * 1.5 + np.array([.030, .028, .033], 'float32')
    ob = ob * (1 - .55 * mg[..., None]) + mg[..., None] * sw * (1.15 - .35 * float(prog(3, 5, t)))
    ob = ob * (1 - .35 * float(prog(2.2, 3.6, t)) * CIEN)
    D = cv2.resize(dym.astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)
    K = cv2.resize(kryc.astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    e = float(prog(3.0, 3.5, t))
    if e > 0:
        D, K = D * (1 - e) + kol * e, K * (1 - e) + kr * e
    bl = 1 + .9 * gasnie(t, 3.25, .30, .16)
    ob = ob * (1 - np.clip(K, 0, 1)) + np.maximum(D, 0) * bl
    # pojedyncze smużki dymu snują się jeszcze po gotowym znaku
    if t > 2.6:
        p = np.clip(1.9 * g * f * 2 - .92, 0, 1)
        p = cv2.resize(p.astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * (.26 * float(prog(2.6, 3.6, t)) * (1 - .45 * float(prog(5.0, 6.8, t))))
        ob = ob * (1 - p) + p * .34
    ob += .05 * rozmyj(np.clip(ob - .45, 0, 3), 22) + .05 * rozmyj(ob, 70)
    ob = kamera(ob, 1.075 - .055 * min(t / SEK, 1), 0, 0)
    return ton(ob, 1.35, i)


CIEN = rozmyj(np.clip(kr[..., 0], 0, 1), 60)[..., None]

if __name__ == '__main__':
    film('14-dym', klatka, SEK, 6.4)
