"""08 Haft: igła wyszywa logo na czarnym materiale, nitka po nitce, a kamera odjeżdża z makro."""
from silnik import *

SEK = 7.5
SS = 2                                            # haft liczony w podwójnej rozdzielczości
k, x, y = polozenie()
q = k * SS
tk = tlo('tlo_material-czarny_9x16.jpg', W * SS, H * SS)
tk = tk / np.percentile(tk, 98) * .060
yy, xx = np.mgrid[0:H * SS, 0:W * SS].astype('float32')
r = np.random.default_rng(14)
LOS = r.random((4096, 64)).astype('float32')
SW = np.array([-.50, -.62, .60], 'float32')


def nici(m, kat, gr, dl, kolor, jas=1.):
    """Ścieg wypełniający: rzędy nici pod kątem kat, grubość gr, długość dl. Zwraca kolor, połysk i współrzędną rzędu."""
    a = math.radians(kat)
    ca, sa = math.cos(a), math.sin(a)
    p, v = -xx * sa + yy * ca, xx * ca + yy * sa          # w poprzek i wzdłuż nici
    return _cien(p, v, ca, sa, gr, dl, kolor, jas), p


def _cien(p, v, ca, sa, gr, dl, kolor, jas):
    rz = np.floor(p / gr)
    f = p / gr - rz
    ri = rz.astype('int32') % 4096
    vv = v + LOS[ri, 0] * dl
    sc = np.floor(vv / dl)
    g = vv / dl - sc
    los = LOS[ri, 1 + sc.astype('int32') % 60]
    u = 2 * f - 1
    kon = np.clip(np.minimum(g, 1 - g) * dl / (gr * 1.1), 0, 1)
    wys = np.sqrt(np.clip(1 - u * u, 0, 1)) * (.35 + .65 * np.sqrt(kon))
    np_ = u * .85                                         # normalna w poprzek nici
    nv = np.where(g < .5, -1, 1) * (1 - kon) * .7
    nx, ny = -np_ * sa + nv * ca, np_ * ca + nv * sa
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .05, 1))
    dif = np.clip(nx * SW[0] + ny * SW[1] + nz * SW[2], 0, 1)
    th = ca * (SW[0]) + sa * (SW[1])
    pol = (np.clip(dif, 0, 1) ** 7) * wys * (1 - .5 * abs(th))
    c = (.10 + 1.22 * dif) * (.16 + .84 * wys) * (.82 + .36 * los) * jas
    return c[..., None] * np.array(kolor, 'float32'), pol


def luk(m):
    """Długość łuku najbliższego punktu konturu: nitki satyny układają się w poprzek obrysu."""
    cc, _ = cv2.findContours((m > .5).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    zero = np.full(m.shape, 255, 'uint8')
    war = np.zeros(m.shape, 'float32')
    s0 = 0.
    for c in cc:
        c = c[:, 0, :].astype('float32')
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        ci = c.astype('int32')
        zero[ci[:, 1], ci[:, 0]] = 0
        war[ci[:, 1], ci[:, 0]] = s + s0
        s0 += s[-1] + 50
    d, lab = cv2.distanceTransformWithLabels(zero, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros(lab.max() + 1, 'float32')
    lut[lab[zero == 0]] = war[zero == 0]
    return lut[lab], d


CZERW, BIEL, CZERN = (.74, .020, .022), (.86, .86, .84), (.0095, .0095, .0115)
MA = {i: maska(sciezka(i), k, x, y, SS) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
WARS = []


def dodaj(m, kol, pol, czas, nierowno=1.2, podn=1.):
    """Zapisuje fragment haftu: kolor+połysk (8 bitów), krycie, czas wyszycia, w dwóch wielkościach."""
    ys, xs = np.nonzero(m > .02)
    a, b, c, d = max(ys.min() - 60, 0), ys.max() + 60, max(xs.min() - 60, 0), xs.max() + 60
    s = np.s_[a:b, c:d]
    rgbs = np.dstack([np.clip(kol[s], 0, 1) ** (1 / 2.2), np.clip(pol[s], 0, 1)])
    kr = np.clip(odl(m[s]) + .5 + nierowno * SS * .5, 0, 1)
    cz = np.where(kr > 0, czas[s], 1e3).astype('float32')
    h2, w2 = (b - a) // 2, (d - c) // 2
    duzy = ((rgbs * 255).astype('uint8'), kr.astype('float32'), cz)
    maly = tuple(cv2.resize(v[:h2 * 2, :w2 * 2], (w2, h2), interpolation=cv2.INTER_AREA) for v in duzy[:2]) + (cv2.resize(cz[:h2 * 2, :w2 * 2], (w2, h2), interpolation=cv2.INTER_NEAREST),)
    WARS.append(((c, a), duzy, maly))


def po_osi(m, os_, t0, t1):
    w = os_[m > .5]
    a, b = np.percentile(w, .2), np.percentile(w, 99.8)
    return t0 + (t1 - t0) * (os_ - a) / (b - a)


# 1. tarcza (gotowa od początku), 2. obwódka satyną, 3. ring, 4. pięści, 5. litery, 6. podpis
(c, s), p = nici(MA['tarcza'], 32, 7.6, 74, CZERN, 1.5)
dodaj(MA['tarcza'], c, s * .8, np.full_like(p, -1.))
lu, d = luk(MA['obwodka'])
c, s = _cien(lu, d, 0., 1., 7.0, 400, BIEL, 1.1)
obr = np.clip(MA['obwodka'] - MA['tarcza'], 0, 1)
cz, _, tory_o = tor(MA['obwodka'], 1.25, 2.35, (SS * (x + 590 * k), SS * (y + 42 * k)), True)
dodaj(obr, c * (.72 + .28 * np.clip(np.sin(np.pi * np.clip(d / (19 * q), 0, 1)), 0, 1))[..., None], s, cz)
(c, s), p = nici(MA['ring'], -14, 7.2, 70, CZERW, 1.1)
dodaj(MA['ring'], c, s, np.minimum(po_osi(MA['ring'], np.abs(xx - W * SS / 2), 1.95, 2.85), 2.9))
for n, col, a, b in (('piesci-biale', BIEL, -.25, .85), ('piesci-czerwone', CZERW, .45, 1.45)):
    lu, d = luk(MA[n])
    (c, s), p = nici(MA[n], 62 if n == 'piesci-biale' else 118, 6.0, 46, col, 1.2)
    dodaj(MA[n], c, s, po_osi(MA[n], xx + .25 * yy, a, b), 1.8)
(c, s), p = nici(MA['reksio'], 84, 7.2, 80, CZERW, 1.15)
dodaj(MA['reksio'], c, s, po_osi(MA['reksio'], xx, 2.70, 3.95))
(c, s), p = nici(MA['fight-team'], 4, 6.2, 52, BIEL, 1.2)
dodaj(MA['fight-team'], c, s, po_osi(MA['fight-team'], xx, 3.95, 4.75))
CI = []
del MA, lu, d, c, s, p, obr, cz
TKM = cv2.resize(tk, (W, H), interpolation=cv2.INTER_AREA)
LUT = (np.arange(256) / 255.) ** 2.2
LUT = LUT.astype('float32')

# droga igły: środek świeżo szytego miejsca w każdej klatce
print('droga igły')
NM = int(SEK * FPS) + 1
IGLA = np.full((NM, 2), np.nan)
for i in range(NM):
    t = i / FPS
    naj = None
    for (ox, oy), _, (rgb, kr, cz) in WARS[1:]:
        z = (cz > t) & (cz < t + 1.5 / FPS) & (kr > .5)
        if z.sum() > 5:
            ys, xs = np.nonzero(z)
            naj = (xs, ys, ox / 2, oy / 2)
    if naj is not None:
        xs, ys, ox, oy = naj
        j = np.random.default_rng(i).integers(len(xs))
        IGLA[i] = xs[j] + ox, ys[j] + oy
OST = int(np.nonzero(~np.isnan(IGLA[:, 0]))[0].max())
KAM_T = [0, .9, 1.5, 2.5, 3.0, 3.9, 4.9, SEK]
KAM_Z = [3.1, 2.7, 2.0, 1.36, 1.42, 1.36, 1.05, 1.10]
KAM_X = [470, 560, 560, 540, 470, 610, 540, 540]
KAM_Y = [690, 700, 760, 860, 1010, 1040, 850, 850]


def gl(t, V):                                    # gładka krzywa przez punkty kamery
    m = np.gradient(V, KAM_T)
    j = min(max(np.searchsorted(KAM_T, t) - 1, 0), len(V) - 2)
    h = KAM_T[j + 1] - KAM_T[j]
    u = (t - KAM_T[j]) / h
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * V[j] + (u ** 3 - 2 * u ** 2 + u) * h * m[j] * .6 + (-2 * u ** 3 + 3 * u ** 2) * V[j + 1] + (u ** 3 - u ** 2) * h * m[j + 1] * .6)


def widok(poz, z, cx, cy, t, maly):
    s = 1 if maly else 2
    A = z / s
    base = TKM if maly else tk
    M0 = np.array([[A, 0, W / 2 - cx * z], [0, A, CY - cy * z]], 'float32')
    fl = cv2.INTER_LINEAR
    ob = cv2.warpAffine(base, M0, (W, H), flags=fl, borderMode=cv2.BORDER_REFLECT)
    po = np.zeros((H, W), 'float32')
    for (ox, oy), duzy, mal in WARS:
        rgb, kr, cz = mal if maly else duzy
        if cz.min() > t:
            continue
        M = M0.copy()
        M[0, 2] += ox / 2 * z
        M[1, 2] += oy / 2 * z
        a = cv2.warpAffine(kr * (cz <= t), M, (W, H), flags=fl)
        c = cv2.warpAffine(rgb, M, (W, H), flags=fl)
        # haft jest wypukły: cień na materiale obok
        ci = cv2.GaussianBlur(a, (0, 0), 3.2 * z)
        ci = cv2.warpAffine(ci, np.array([[1, 0, 2.4 * z], [0, 1, 3.4 * z]], 'float32'), (W, H))
        ob = ob * (1 - .72 * ci[..., None]) * (1 - a[..., None]) + LUT[c[..., :3]] * a[..., None]
        po = po * (1 - a) + c[..., 3].astype('float32') / 255 * a
    return ob, po


def igla(ob, X, Y, z, i, moc):
    """Stalowa igła: wbija się w miejsce szycia, z cieniem i nitką."""
    s = z ** .75
    skok = (0, 46, 74, 30)[i % 4] * s
    kx, ky = .34, -.94                             # kierunek igły na kadrze
    tx, ty = X + kx * skok, Y + ky * skok
    L = 1500
    w = 9.5 * s

    def blok(px, py, dx, dy, w0, dl, kolor, mw, roz):
        im = np.zeros((H, W), 'uint8')
        nx, ny = -dy, dx
        P = [(px, py), (px + dx * 60 * s + nx * w0, py + dy * 60 * s + ny * w0), (px + dx * dl + nx * w0 * 1.5, py + dy * dl + ny * w0 * 1.5),
             (px + dx * dl - nx * w0 * 1.5, py + dy * dl - ny * w0 * 1.5), (px + dx * 60 * s - nx * w0, py + dy * 60 * s - ny * w0)]
        cv2.fillPoly(im, [np.round(np.array(P) * 16).astype('int32')], 255, cv2.LINE_AA, 4)
        im = im.astype('float32') / 255 * mw
        return cv2.GaussianBlur(im, (0, 0), roz) if roz else im

    c = blok(X + skok * .5, Y + skok * .12, .80, -.60, w * 1.2, L, 0, .62 * moc, 5 * s)
    ob = ob * (1 - c[..., None])
    a = blok(tx, ty, kx, ky, w, L, 0, moc, 0)
    n = np.zeros((H, W), 'float32')
    yy_, xx_ = np.mgrid[0:H, 0:W].astype('float32')
    e = ((xx_ - tx) * -ky + (yy_ - ty) * kx) / (w * 1.4)          # -1..1 w poprzek igły
    met = .10 + .75 * np.exp(-((e + .35) / .22) ** 2) + .28 * np.exp(-((e - .55) / .16) ** 2)
    ob = ob * (1 - a[..., None]) + (met * a)[..., None] * np.array([.95, .97, 1.], 'float32')
    # oczko i nitka
    ex, ey = tx + kx * 92 * s, ty + ky * 92 * s
    im = np.zeros((H, W), 'uint8')
    cv2.ellipse(im, (int(ex), int(ey)), (int(15 * s), int(3.6 * s)), math.degrees(math.atan2(ky, kx)), 0, 360, 255, -1, cv2.LINE_AA)
    ob = ob * (1 - .92 * (im.astype('float32') / 255 * moc)[..., None])
    u = np.linspace(0, 1, 40)
    px = ex + (-190 * s) * u + 60 * s * np.sin(u * 3.1 + i * .7) * u
    py = ey - 900 * u ** 1.3 * s + 30 * s * np.sin(u * 5 + i * .9) * u
    im = np.zeros((H, W), 'uint8')
    cv2.polylines(im, [np.round(np.c_[px, py] * 16).astype('int32')], False, 255, max(2, int(4.4 * s)), cv2.LINE_AA, 4)
    nit = im.astype('float32') / 255 * moc
    kol = NIT(i / FPS)
    return ob * (1 - nit[..., None]) + (nit * (.55 + .45 * cv2.GaussianBlur(nit, (0, 0), 1.5)))[..., None] * kol


def NIT(t):
    return np.array(BIEL if t < .85 or 1.45 < t < 2.35 or t > 3.95 else CZERW, 'float32')


def klatka(t, i):
    z, cx, cy = gl(t, KAM_Z), gl(t, KAM_X), gl(t, KAM_Y)
    uk = min(1, .4 + t) if t < .6 else 1
    dr = 2.2 * math.sin(i * 2.4) * (1 if i <= OST else math.exp(-(i - OST) / 5))      # materiał drży od maszyny
    z = max(z, 1.03)
    cx = min(max(cx, W / 2 / z), W - W / 2 / z)                # kadr zawsze w granicach materiału
    cy = min(max(cy, CY / z), H - (H - CY) / z) + dr / z * .6
    if z > 1.5:
        ob, po = widok(None, z, cx, cy, t, False)
    elif z < 1.2:
        ob, po = widok(None, z, cx, cy, t, True)
    else:
        a, b = widok(None, z, cx, cy, t, False), widok(None, z, cx, cy, t, True)
        w = (z - 1.2) / .3
        ob, po = a[0] * w + b[0] * (1 - w), a[1] * w + b[1] * (1 - w)
    # połysk nici: stały i przesuwający się pas światła na koniec
    sy, sx = np.mgrid[0:H, 0:W].astype('float32')
    U = sx + .5 * sy
    pas = .50 + .20 * np.exp(-((U - 700 - 160 * t) / 420) ** 2)
    if t > 4.7:
        pas = pas + 1.25 * np.exp(-((U - (100 + 1500 * (t - 4.8))) / 170) ** 2)
    ob = ob * 1.45 + (po * pas)[..., None] * np.array([1., .97, .92], 'float32') * (.10 + 1.2 * ob ** .5)
    j = min(i, NM - 1)
    zn = 1 - prog(OST / FPS - .02, OST / FPS + .35, t)
    if zn > 0:
        q = IGLA[min(j, OST)]
        if np.isnan(q[0]):
            q = IGLA[OST]
        X, Y = (q[0] - cx) * z + W / 2, (q[1] - cy) * z + CY
        w = 1 - zn
        ob = igla(ob, X + 420 * w, Y - 1500 * w, z, i, 1.)
    ob = ob * winieta_
    return ton(ob, 1.55, i)


winieta_ = winieta(.55)

if __name__ == '__main__':
    film('08-haft', klatka, SEK, 7.0)
