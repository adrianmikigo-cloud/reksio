"""92 Od drzewa do energii: cztery zdjęcia leżą na wielkim kole, które obraca się o ćwierć obrotu; na końcu koło
okazuje się środkiem piły z logo. Zdjęcia: drzewo, pnie, rebak, ciezarowka (../zdjecia, strona firmy)."""
from foto import *

SEK = 10.4
PX, PY_ = 540., 2560.                                # oś koła w kadrze przy pełnym zbliżeniu
RK, RH = 2590., 760.                                 # promień koła i piasty
NA = [('drzewo', 3.05, 845, 315, 540, 960, 100, 260), ('pnie', 3.05, 1185, 315, 540, 960, 100, 260),
      ('rebak', 2.45, 640, 500, 540, 1080, 150, 300), ('ciezarowka', 2.5, 722, 400, 540, 1010, 150, 340)]
KF = []
for n, sk, sx, sy, X, Y, go, do in NA:
    from foto import _cache
    a = rozszerz(kolorki(foto(n), 1.15, 1.04, .015, .94), go, do)
    if n == 'ciezarowka':                            # za prawym brzegiem same bele i drzewa, bez drugiej ciężarówki w odbiciu
        p = a[:, round(925 * FZ):]
        a = np.concatenate([a, p[:, ::-1], p, p[:, ::-1], p, p[:, ::-1]], 1)
    a = cv2.resize(a, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA)      # 1,5 piksela na piksel oryginału
    KF.append(Warstwa(a, np.ones(a.shape[:2], 'float32'), FZ * .6, 0, -go, brzeg=False))
    _cache.clear()
L = Logo(800, 540, 520)
Z = Znak(L, .4, 90)
RI, KO = L.duze('ring', .6), L.duze('kolo', .6)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
WIN = winietaf(.34)
TK = [1.3, 2.7, 4.1]                              # chwile obrotu
# kadr finałowy: cała ciężarówka z napisem firmy, nad nią ciemniejsze niebo na logo
TL = plakat('ciezarowka', lambda a: kolorki(a, 1.2, 1.05, .015, .85), sk=1.62, sx=608, sy=400, X=540, Y=1395, gora=500, dol=120, y_a=100, y_b=560)
_y = np.arange(TL.shape[0], dtype='float32')[:, None, None] - ZAP
_w = 1 - prog(700, 930, _y)
TL = TL * (1 - _w) + cv2.GaussianBlur(TL, (0, 0), 34) * _w
TL *= .30 + .70 * prog(350, 1150, _y)
TL = TL.astype('float32')
_cache.clear()
PYL = Pyl(90, 92, (1., .95, .7), .10, 18, -10)
RL = 270.                                            # promień koła z drzewem w układzie pliku logo


def kat_(t):
    k = 0.
    for x in TK:
        k += 90 * wych(t, x - .05, x + .62, .5)
    k += 90 * plynnie(t, 6.5, 9.2)
    return k


def klatka(t, i):
    kt = kat_(t)
    o1 = float(np.clip((t - 4.8) / 2.6, 0, 1))
    o1 = o1 * o1 * (3 - 2 * o1)                       # odjazd do całego koła
    o2 = plynnie(t, 7.7, 8.7)                       # koło wchodzi do logo
    s1 = 264 / RK
    s2 = RL * L.s / RK
    s = math.exp(math.log(1.) * (1 - o1) + math.log(s1) * o1)
    s = s * (s2 / s1) ** o2
    w = (1 / s - 1) / (1 / s1 - 1) if o1 > 0 else 0
    w = min(w, 1)
    # środek koła: poza kadrem -> środek kadru -> miejsce w logo
    ex, ey = 540., 860.
    cx = PX * (1 - o1) + ex * o1
    cy = ey + (PY_ - ey) * (s - s1) / (1 - s1) if o1 < 1 else ey
    cx, cy = cx + (L.ox - cx) * o2, cy + (L.oy - cy) * o2
    ob = ruch(TL, 1.03 + .008 * (t - 6), 8 * math.sin(t * .6)) if o1 > 0 else np.zeros((H, W, 3), 'float32')
    dx, dy = (xx - cx) / s, (yy - cy) / s
    R = np.hypot(dx, dy)
    th = np.degrees(np.arctan2(dx, -dy)) + kt          # 0 to góra; rośnie w prawo
    sek_ = np.floor((th + 45) / 90).astype('int32')
    v = abs(kat_(t + .012) - kat_(t - .012)) / .024 / FPS
    v *= 1 + 1.2 * min(v / 5, 1)                       # długie rozmycie przy pełnej prędkości: płynnie i bez migotania
    zd = np.zeros((H, W, 3), 'float32')
    for n in np.unique(sek_):
        m = sek_ == n
        if m.sum() < 30:
            continue
        nm, sk, sx, sy, X, Y, go, do = NA[n % 4]
        F_ = KF[n % 4]
        nn = min(int(v * 1.2) + 1, 16) if v > .7 and s > .5 else 1             # rozmycie ruchu przy obrocie
        for q in range(nn):
            b = (n * 90 - kt + (v * ((q + .5) / nn - .5))) if nn > 1 else n * 90 - kt
            zz = s * (1.05 + .010 * t * (1 - o1))
            # punkt (sx, sy) zdjęcia leży nad osią koła w odległości PY_-Y
            rx, ry = X - PX, Y - PY_
            c, sn = math.cos(math.radians(b)), math.sin(math.radians(b))
            px, py = cx + (rx * c - ry * sn) * s, cy + (rx * sn + ry * c) * s
            w_ = F_.rys(sk * zz, px, py, sx, sy, b, odbij=True)[..., :3]
            zd[m] += w_[m] / nn
    if v > .7 and s > .5:
        zd = smuga(zd, math.radians(v / min(int(v * 1.2) + 1, 16)) * 1500)      # wypełnia odstępy między próbkami
        zd = zd + (zd.mean((0, 1)) * .8 - zd) * .35 * min(v / 8, 1)      # w pędzie mniejszy kontrast
    zd = zd * (1 - .30 * plynnie(t, 4.8, 5.5) * (1 - plynnie(t, 6.9, 7.5)))      # przygaszenie na czas odjazdu
    # szprychy koła i piasta
    fr = np.abs(((th + 45 + 45) % 90) - 45) * math.pi / 180 * R
    gr = 9 + 26 * o1
    k = np.clip((gr - fr) * s / 1.3 + .5, 0, 1)[..., None]
    zd = zd * (1 - .35 * np.exp(-np.clip(fr - gr, 0, None) * s / 16))[..., None]
    zd = zd * (1 - k) + k * (.55 + .45 * (1 if o1 == 0 else plynnie(t, 6.9, 7.5)))
    kol = np.clip((RK - R) * s / 1.3 + .5, 0, 1)[..., None]
    zg = plynnie(t, 7.85, 8.55)
    zd = zd * (1 - zg)
    if o1 > 0:
        rg = RI.rys(s * RK / RL * .985, cx, cy, OS_X, OS_Y, -kt * .5 + .5 * kat_(99) if t < 9.4 else 0)
        rg = rg * plynnie(t, 6.65, 7.5)                # wieniec piły dopiero, gdy koło jest w kadrze (bez migotania)
        c = rozmyj(rg[..., 3], 22)
        ob = ob * (1 - .5 * c[..., None])
        ob = ob * (1 - kol * (1 - zg)) + zd * kol * (1 - zg)
        ob = naloz(ob, rg)
    else:
        ob = zd
    pi = wych(t, 7.85, 8.5, 1.4)
    if pi > 0:
        ob = naloz(ob, KO.rys(L.s * max(pi, .02) if o2 >= 1 else s * RK / RL * max(pi, .02), cx, cy, OS_X, OS_Y), min(pi * 1.6, 1))
    ob = Z.rys(ob, t, 7.7, ring=False, kolo=False, cien=False)
    return wyj(PYL.rys((ob * WIN).astype('float32').copy(), t, .8), i)


def tlo_(t, i):
    ob = ruch(TL, 1.05, 22 * math.sin(t * 1.0472))
    return wyj(PYL.rys((ob * WIN).astype('float32').copy(), t), i)


start('92-kolo-energii', klatka, SEK, 9.6, tlo_, 'ciezarowka-energia')
