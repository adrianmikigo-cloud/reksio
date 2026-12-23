"""36 Stary film: odliczanie z taśmy, czarno-biała kronika z rysami i przeskokiem klatki, potem w obraz wchodzi kolor."""
from silnik import *
from PIL import ImageDraw, ImageFont

SEK = 8.
k, x, y = polozenie()
M = {n: np.clip(m, 0, 1) for n, m in maski(k, x, y).items()}
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
RT = tlo('tlo_ring-retro_9x16.jpg').mean(-1)
LOGO, KRL = logo('reksio_logo_czyste_ciemne-tlo', k, x, y, eksp=1.4)
ZUZ, _k = logo('reksio_logo_primary_ciemne-tlo', k, x, y, eksp=1.4)          # wersja z przetarciami na zużytą taśmę
CIEN = rozmyj(KRL[..., 0], 26)
SEP = np.array([1.05, .97, .84], 'float32')
SZ = szum(36, W, H, 380, 5)
MG = szum(37, W * 2, H, 560, 4)
SNOP = np.exp(-((xx - 648) / (120 + .42 * np.clip(yy - 250, 0, None))) ** 2) * prog(230, 330, yy) * np.exp(-np.clip(yy - 250, 0, None) / 1100)
LS = ZUZ @ np.array([.55, .30, .15], 'float32')                                 # czerwień na taśmie wychodzi jasnoszara
LS = cv2.GaussianBlur(np.minimum(LS * 1.05, .75), (0, 0), 1.3)
KRS = cv2.GaussianBlur(KRL[..., 0], (0, 0), 1.3)
ZF = np.random.default_rng(3).normal(0, 1, (H + 128, W + 128)).astype('float32')
ZF = cv2.GaussianBlur(ZF, (0, 0), 1.25) * 2.6


# ---------------------------------------------------------------- kolor sceny
def wielokat(pkt, bl=2.5):
    b = np.zeros((H, W), 'uint8')
    cv2.fillPoly(b, [np.round(np.array(pkt) * 1080 / 882).astype('int32')], 255, cv2.LINE_AA)
    return cv2.GaussianBlur(b.astype('float32') / 255, (0, 0), bl)


SPOD = wielokat([(0, 1352), (110, 1366), (365, 1402), (882, 1325), (882, 1570), (0, 1570)])
NAR = np.maximum.reduce([wielokat([(166, a), (216, a), (216, a + 38), (166, a + 38)]) for a in (1042, 1147, 1250)] + [wielokat([(112, 1008), (166, 1008), (166, 1366), (105, 1366)]) * .8,
                        wielokat([(834, 1046), (866, 1046), (866, 1262), (834, 1262)]) * .8, wielokat([(588, 1034), (622, 1034), (626, 1230), (592, 1230)]) * .7])
wl = np.exp(-np.hypot((xx - 648) / 760, (yy - 420) / 1150) ** 2)[..., None]
KOL = RT[..., None] * (np.array([.42, .74, 1.10], 'float32') * (1 - wl) + np.array([1.55, 1.02, .52], 'float32') * wl)
cz = np.maximum(SPOD, NAR)[..., None]
KOL = KOL * (1 - cz) + (RT * 1.75 + .005)[..., None] * np.array([1.25, .045, .050], 'float32') * cz
KOL += (np.exp(-np.hypot((xx - 60) / 520, (yy - 1500) / 560) ** 2) * .035)[..., None] * np.array([1., .05, .05], 'float32')
STARE = cv2.GaussianBlur(RT, (0, 0), 1.5)
STARE = STARE * .9 + rozmyj(np.clip(RT - .25, 0, None), 22) * .8


# ---------------------------------------------------------------- odliczanie
def cyfra(z):
    f = ImageFont.truetype(io.BytesIO(FONT), 620)
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((W / 2, CY + 8), z, font=f, fill=255, anchor='mm')
    return cv2.GaussianBlur(np.asarray(im).astype('float32') / 255, (0, 0), 1.6)


from fontTools.ttLib import TTFont  # noqa: E402
_f = TTFont(next((TU.parents[4] / 'site' / 'assets' / 'fonts').glob('*swald*')))
_f.flavor = None
_b = io.BytesIO()
_f.save(_b)
FONT = _b.getvalue()
CYF = [cyfra(z) for z in '321']
ro = np.hypot(xx - W / 2, yy - CY)
fi = (np.arctan2(xx - W / 2, -(yy - CY)) / (2 * np.pi)) % 1
OKR = np.exp(-((ro - 400) / 4.5) ** 2) + np.exp(-((ro - 352) / 4.5) ** 2)
KRZ = np.exp(-((xx - W / 2) / 2.2) ** 2) + np.exp(-((yy - CY) / 2.2) ** 2)
TC = .5                                                                          # sekund na cyfrę


def odlicz(t):
    j = min(int(t / TC), 2)
    u = (t - j * TC) / TC
    a = .24 + .035 * SZ
    a = a * (1 - .42 * prog(0, .006, u - fi) * (u < 1))
    a = a * (1 - .80 * np.clip(np.maximum(OKR, KRZ * .75), 0, 1))
    return a * (1 - .93 * CYF[j]) + .006


# ---------------------------------------------------------------- zniszczona taśma
def tasma(f, sila):
    """Rysy, włoski, kurz i ziarno jednej klatki taśmy (f to numer klatki taśmy). Zwraca mnożnik i dodatek."""
    r = np.random.default_rng(5000 + f)
    cie, jas = np.zeros((H, W), 'uint8'), np.zeros((H, W), 'uint8')
    for n, xr in enumerate((188, 731, 962)):                                        # długie rysy wędrują powoli
        if math.sin(f * .37 + n * 2.1) > .1:
            xa = xr + 26 * math.sin(f * .05 + n) + r.normal(0, 1.2)
            cv2.line(jas, (round(xa * 8), 0), (round((xa + 5 * math.sin(n + f * .1)) * 8), H * 8), int(60 + 50 * r.random()), 1 + (n == 1), cv2.LINE_AA, 3)
    for _ in range(r.integers(0, 3)):
        xa, ya, dl = r.random() * W, r.random() * H, 80 + 500 * r.random()
        cv2.line(jas, (int(xa), int(ya)), (int(xa + r.normal(0, 4)), int(ya + dl)), int(70 + 90 * r.random()), 1, cv2.LINE_AA)
    for _ in range(r.integers(7, 20)):
        c = cie if r.random() < .6 else jas
        cv2.ellipse(c, (int(r.random() * W), int(r.random() * H)), (int(1 + r.exponential(2.6)), int(1 + r.exponential(2.2))), r.random() * 180, 0, 360, int(120 + 120 * r.random()), -1, cv2.LINE_AA)
    if r.random() < .30:                                                         # włosek
        a, kx, ky = r.random() * 6.28, r.random() * W, r.random() * H
        pk = []
        for _ in range(26):
            pk.append((kx, ky))
            a += r.normal(0, .22) + .06
            kx, ky = kx + 7 * math.cos(a), ky + 7 * math.sin(a)
        cv2.polylines(cie, [np.array(pk, 'int32')], False, 200, 2, cv2.LINE_AA)
    c = cv2.GaussianBlur(cie, (0, 0), .9).astype('float32') / 255
    j = cv2.GaussianBlur(jas, (0, 0), .9).astype('float32') / 255
    oy, ox = r.integers(0, 128, 2)
    zi = ZF[oy:oy + H, ox:ox + W]
    mig = 1 + .035 * math.sin(f * 1.7) + .025 * math.sin(f * .61 + 1)
    return (1 - .85 * sila * c) * (1 + .105 * sila * zi) * (1 + (mig - 1) * sila), j * .30 * sila


def bramka(r_, otw):
    """Nierówne, zaokrąglone okno projektora; otw 0..1 odsuwa je poza kadr."""
    m = 30 - 170 * otw
    dx, dy = np.abs(xx - W / 2) - (W / 2 - m - 70), np.abs(yy - H / 2) - (H / 2 - m - 70)
    d = np.hypot(np.clip(dx, 0, None), np.clip(dy, 0, None)) + np.minimum(np.maximum(dx, dy), 0) - 70
    wi = 1 - .55 * (1 - otw) * prog(.45, 1.15, np.hypot((xx - W / 2) / (W * .72), (yy - H / 2) / (H * .60)))
    return prog(3, -9, d + 5 * (SZ - .5)) * wi


def mgla(t):
    j = int(200 + 46 * t) % W
    return np.roll(MG, -j, 1)[:, :W]


r_ = np.random.default_rng(12)
NP = 130
PY = np.c_[r_.random(NP) * 700 + 300, r_.random(NP) * 1200 + 240, r_.normal(0, 9, NP), r_.normal(-7, 6, NP), r_.random(NP) * 6.3, 1.1 + r_.random(NP) * 2.2]


def pylki(t):
    b = np.zeros((H, W, 3), 'float32')
    X = PY[:, 0] + PY[:, 2] * t + 14 * np.sin(t * .8 + PY[:, 4])
    Y = PY[:, 1] + PY[:, 3] * t
    ix, iy = np.clip(X.astype(int), 0, W - 1), np.clip(Y.astype(int), 0, H - 1)
    c = SNOP[iy, ix] * (.35 + .3 * np.sin(t * 1.7 + PY[:, 4] * 3)) * .55
    punkty(b, X, Y, (c[:, None] * np.array([1., .82, .55])).astype('float64'), PY[:, 5])
    return b


def scena(t, z_logo, lampa=1.):
    """Czarno-biały kadr kroniki."""
    a = STARE * (1 + .5 * (mgla(t) - .5) * np.clip(SNOP * 2 + .3, 0, 1)) + SNOP * .075 * mgla(t * 1.6 + 5) * lampa
    a = a * (.30 + .70 * lampa)
    if z_logo > 0:
        a = a * (1 - .62 * CIEN * z_logo)
        a = a * (1 - KRS * z_logo) + LS * z_logo * (.93 + .14 * SZ)
        a = a + rozmyj(LS * z_logo, 14) * .16
    return a


def klatka(t, i):
    kol = float(prog(4.35, 6.05, t))
    f = int(t * 15 + 1e-6)
    tq = f / 15 if t < 4.35 else t
    r = np.random.default_rng(900 + f)
    sila = 1 - float(prog(4.7, 6.1, t))
    if t < 3 * TC:
        a = odlicz(t)
    else:
        zb = 1.10 - .05 * (tq - 1.5) / 1.0
        lam = float(prog(1.5, 1.85, t))
        A = kamera(scena(tq, 0, .25 + .75 * lam), zb, 0, 0, 0, 640, 700) if t < 2.95 else None
        if t < 2.55:
            a = A
        else:
            B = scena(tq, 1.)
            u = wyjscie(t, 2.55, 2.95)
            if u < 1:                                                              # przeskok klatki w projektorze
                h = round((H + 46) * u)
                pas = np.zeros((46, W), 'float32') + .002
                a = np.concatenate([A, pas, B], 0)[h:h + H]
            else:
                a = B
    mn, dod = tasma(f, sila * (1. if t >= 1.5 else .8))
    st = ((a * mn + dod * (a + .06)))[..., None] * SEP
    if kol > 0:
        fr = 40 + 1650 * float(prog(4.35, 6.05, t)) ** 1.35
        d = np.hypot(xx - W / 2, (yy - CY) * .86) + 150 * (SZ - .5)
        mk = prog(60, -60, d - fr)[..., None]
        ob = KOL * (1 + .6 * (mgla(t) - .5) * np.clip(SNOP * 2 + .2, 0, 1))[..., None] + (SNOP * .11 * mgla(t * 1.6 + 5))[..., None] * np.array([1., .72, .38], 'float32')
        ob = ob * (1 - .60 * CIEN)[..., None]
        ob = ob * (1 - KRL) + LOGO
        ob = ob + rozmyj(LOGO, 24) * .06
        ob += pylki(t) * float(prog(5, 6, t))
        st = st * (1 - mk) + ob * mk + (np.exp(-((d - fr) / 46) ** 2) * (1 - float(prog(5.5, 6.05, t))) * (.05 + 1.1 * RT))[..., None] * np.array([1., .62, .28], 'float32')
    ot = float(prog(4.6, 6.0, t))
    st = st * bramka(r, ot)[..., None]
    dx, dy = r.normal(0, 1.6) * sila, r.normal(0, 2.6) * sila
    zo = 1 + .03 * float(prog(4.4, 8, t)) + .012 * sila
    return ton(kamera(st, zo, dx, dy), 1.4, i)


def samo(t, i):
    """Pętla: pusty ring z kroniki, bez logo."""
    f = int((t % 6) * 15 + 1e-6)
    r = np.random.default_rng(900 + f)
    mn, dod = tasma(f, 1.)
    a = scena(f / 15 if t < 6 else 6 + f / 15, 0)
    st = (a * mn + dod * (a + .06))[..., None] * SEP * bramka(r, 0)[..., None]
    return ton(kamera(st, 1.012, r.normal(0, 1.4), r.normal(0, 2.2)), 1.4, i)


if __name__ == '__main__':
    start('36-stary-film', klatka, SEK, 7.6, samo, 'stary-film')
