"""Rolki WÜBBE 83-92 na prawdziwych zdjęciach firmy: warstwy ze zdjęć, głębia, światło, białe logo.

Obraz to światło liniowe 0..1 (kolory zdjęć i logo bez zmian), zapis przez silnik.film.
Współrzędne na zdjęciu podaje się w pikselach oryginału ze strony firmy (np. 1030 x 773).
"""
from silnik import *  # noqa: F401,F403
from PIL import ImageDraw, ImageFont

ZD = TU.parent / 'zdjecia'
FZ = 2.5                                             # powiększenie zdjęć w ../zdjecia
ZIEL = np.array([.302, .542, .0137], 'float32')      # #94C11F
CIEM = np.array([.012, .020, .010], 'float32')       # ciemna zieleń tła
_cache = {}


def foto(naz):
    """Zdjęcie jako światło liniowe (float32 RGB)."""
    if naz not in _cache:
        _cache[naz] = lin(cv2.imread(str(ZD / f'{naz}.jpg'))[..., ::-1].astype('float32') / 255)
    return _cache[naz]


def maskaz(naz):
    return cv2.imread(str(ZD / 'maski' / f'{naz}.png'), 0).astype('float32') / 255


def kolorki(a, kontrast=1.08, nasyc=.94, cieplo=.0, jasn=1.):
    """Wspólny ton całej serii: lekko mocniejszy kontrast, mniej nasycenia, zielony cień."""
    g = a @ np.array([.21, .72, .07], 'float32')
    a = g[..., None] + (a - g[..., None]) * nasyc
    a = np.maximum(a, 0) ** kontrast * (.18 ** (1 - kontrast)) * jasn
    c = np.array([1 + cieplo, 1, 1 - cieplo], 'float32')
    return (a * c + np.array([.0005, .0016, .0008], 'float32')).astype('float32')


class Warstwa:
    """Wycięta maszyna (albo dowolny obraz) jako premultiplied RGBA z pomniejszeniami."""

    def __init__(s, rgb, al, f=FZ, x0=0, y0=0, brzeg=True):
        s.f, s.x0, s.y0 = f, x0, y0
        a = np.dstack([rgb * al[..., None], al]).astype('float32')
        if brzeg:
            a[[0, -1]] = 0
            a[:, [0, -1]] = 0
        s.p = [a]
        while min(s.p[-1].shape[:2]) > 200 and len(s.p) < 4:
            q = s.p[-1]
            s.p.append(cv2.resize(q, (q.shape[1] // 2, q.shape[0] // 2), interpolation=cv2.INTER_AREA))

    def macierz(s, sk, x, y, sx, sy, obr=0., poz=0, skx=1.):
        """Punkt (sx, sy) zdjęcia ląduje w (x, y) kadru; sk to piksele kadru na piksel oryginału."""
        q = s.p[poz]
        fx = s.f * q.shape[1] / s.p[0].shape[1]
        c, n = math.cos(math.radians(obr)) * sk / fx, math.sin(math.radians(obr)) * sk / fx
        px, py = (sx - s.x0) * fx, (sy - s.y0) * fx
        return np.array([[c * skx, -n, x - c * skx * px + n * py], [n * skx, c, y - n * skx * px - c * py]], 'float32')

    def rys(s, sk, x, y, sx, sy, obr=0., skx=1., w=W, h=H, odbij=False):
        poz = 0
        while poz < len(s.p) - 1 and sk / s.f * 2 ** (poz + 1) < 1.02:
            poz += 1
        return cv2.warpAffine(s.p[poz], s.macierz(sk, x, y, sx, sy, obr, poz, skx), (w, h), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REFLECT if odbij else cv2.BORDER_CONSTANT)


def naloz(ob, q, moc=1., jasn=1.):
    """Kładzie premultiplied RGBA na obraz."""
    a = q[..., 3:] * moc
    return ob * (1 - a) + q[..., :3] * (moc * jasn)


def wytnij(naz, x0=0, y0=0, x1=None, y1=None, ton_=None, m=None):
    """Maszyna z maską; brzegi dostają kolor z wnętrza maszyny, żeby nie świeciły tłem."""
    a = foto(naz) if ton_ is None else ton_(foto(naz))
    m = maskaz(naz) if m is None else m
    h, w = m.shape
    X0, Y0, X1, Y1 = round(x0 * FZ), round(y0 * FZ), round((x1 or w / FZ) * FZ), round((y1 or h / FZ) * FZ)
    a, m = a[Y0:Y1, X0:X1], m[Y0:Y1, X0:X1]
    p = np.where(m > .93, 1, 0).astype('float32')[..., None]
    b = cv2.GaussianBlur(a * p, (0, 0), 5) / (cv2.GaussianBlur(p, (0, 0), 5)[..., None] + 1e-3)
    ok = np.clip(cv2.GaussianBlur(p, (0, 0), 5) * 6, 0, 1)[..., None]
    f = np.clip((m - .75) / .2, 0, 1)[..., None]
    a = a * f + (b * ok + a * (1 - ok)) * (1 - f)
    return Warstwa(a, m, FZ, X0 / FZ, Y0 / FZ)


def zalataj(a, m, roz=9):
    """Tło bez maszyny: dziura wypełniona kolorem z brzegów, od drobnych do dużych rozmyć."""
    d = cv2.dilate((m > .03).astype('uint8'), np.ones((roz * 2 + 1, roz * 2 + 1), 'uint8')).astype('float32')
    w = 1 - d
    out, mam = a * w[..., None], w.copy()
    for s in (6, 14, 32, 70, 150, 300):
        k = rozmyj(w, s) if s > 4 else w
        c = rozmyj(a * w[..., None], s) / (k[..., None] + 1e-4)
        u = np.clip(k * 5, 0, 1) * (1 - mam)
        out += c * u[..., None]
        mam += u
    out += c * (1 - mam)[..., None]
    q = cv2.GaussianBlur(d, (0, 0), 4)[..., None]
    return a * (1 - q) + out * q


def plansza(a, sk, sx, x, y_a, y_b, Y_a, w=W, h=H, x_na=None):
    """Kadr z poziomego zdjęcia bez pustych pasów: rzędy y_a..y_b w naturalnej skali sk (y_a ląduje w Y_a),
    niebo powyżej i ziemia poniżej rozciągają się coraz mocniej ku brzegom kadru. sx ląduje w kolumnie x."""
    hs = a.shape[0] / FZ
    Y = np.arange(h, dtype='float64')
    s = y_a + (Y - Y_a) / sk
    gora = Y < Y_a
    if Y_a > 0:
        u = np.clip((Y_a - Y[gora]) / Y_a, 0, 1)
        r = max(Y_a / (sk * y_a), 1.)
        s[gora] = y_a - y_a * (1 - (1 - u) ** r) if r > 1 else y_a - u * Y_a / sk
    Y_b = Y_a + (y_b - y_a) * sk
    dol = Y > Y_b
    if Y_b < h:
        u = np.clip((Y[dol] - Y_b) / (h - Y_b), 0, 1)
        r = max((h - Y_b) / (sk * (hs - y_b)), 1.)
        s[dol] = y_b + (hs - y_b) * (1 - (1 - u) ** r) if r > 1 else y_b + u * (h - Y_b) / sk
    X = sx + (np.arange(w) - x) / sk
    mx = np.tile((X * FZ).astype('float32'), (h, 1))
    my = np.tile((np.clip(s, 0, hs - 1) * FZ).astype('float32')[:, None], (1, w))
    src, z = a, sk / FZ
    if z < .7:
        src = cv2.GaussianBlur(a, (0, 0), .5 / z)
    return cv2.remap(src, mx, my, cv2.INTER_LINEAR if z > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).clip(0, None)


# ---------------------------------------------------------------- logo
_LG = (TU.parent / 'logo' / 'Logo_Wuebbe_weiss.svg').read_text()
_PS = re.findall(r'<path[^>]*?/>', _LG, re.S)
GRUPY = {'pila': [0], 'zebatka': [1], 'kolo': [2, 26, 36, *range(41, 49)], 'W': [3], 'U': [7, 8, 9], 'B1': [5], 'B2': [4], 'E': [6],
         'gmbh': [30, 33, 34, 35]}
GRUPY['ring'] = [0, 1]
GRUPY['znak'] = GRUPY['ring'] + GRUPY['kolo']
GRUPY['slowo'] = [3, 4, 5, 6, 7, 8, 9]
GRUPY['podpis'] = [i for i in range(49) if i not in GRUPY['znak'] + GRUPY['slowo'] + GRUPY['gmbh']]
GRUPY['napis'] = GRUPY['slowo'] + GRUPY['gmbh']
GRUPY['wszystko'] = list(range(49))
OS_X, OS_Y, PR = 1142, 621, 540                      # środek i promień piły z zębatką w układzie pliku


class Logo:
    """Białe logo firmy (plik właściciela) w częściach. cx, cy to środek całości, szer szerokość w pikselach."""

    def __init__(s, szer=800, cx=W / 2, cy=560):
        s.s, s.cx, s.cy = szer / 2290, cx, cy
        s.ox, s.oy, s.r = s.x(OS_X), s.y(OS_Y), PR * szer / 2290

    def x(s, X):
        return s.cx + (X - 1145) * s.s

    def y(s, Y):
        return s.cy + (Y - 970) * s.s

    def cz(s, grupa, w=W, h=H, kolor=None):
        """Premultiplied RGBA części logo na całym kadrze."""
        p = ''.join(_PS[i] for i in GRUPY[grupa])
        t = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><g transform="translate({s.x(0):.3f} {s.y(0):.3f}) scale({s.s:.6f})">{p}</g></svg>'
        a = render(t, w).astype('float32') / 255
        c = lin(a[..., :3]) if kolor is None else np.broadcast_to(np.asarray(kolor, 'float32'), a[..., :3].shape)
        return np.dstack([c * a[..., 3:], a[..., 3]]).astype('float32')

    def duze(s, grupa, sk, ram=(-20, 60, 2320, 1880)):
        """Część logo w dużej skali jako Warstwa we współrzędnych pliku (do ruchu i najazdów); ram: wycinek pliku."""
        p = GRUPY[grupa]
        x0, y0, x1, y1 = ram
        t = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">{"".join(_PS[i] for i in p)}</svg>'
        a = render(t, round((x1 - x0) * sk)).astype('float32') / 255
        return Warstwa(lin(a[..., :3]), a[..., 3], sk, x0, y0)


def obroc(q, kat, cx, cy, sk=1.):
    M = cv2.getRotationMatrix2D((cx, cy), kat, sk)
    return cv2.warpAffine(q, M, (q.shape[1], q.shape[0]), flags=cv2.INTER_CUBIC if abs(kat % 360) > .01 else cv2.INTER_LINEAR).clip(0, None)


def podklad(L, moc=.5, s=70):
    """Miękki cień pod logo, żeby biel i zieleń były czytelne na każdym zdjęciu."""
    a = L.cz('wszystko')[..., 3]
    a = cv2.dilate(a, np.ones((25, 25)))
    b = rozmyj(a, s)
    b = moc * np.clip(b / b.max() * 1.25, 0, 1)
    if moc > 0:                                      # cienki zielony podpis potrzebuje więcej
        p = rozmyj(cv2.dilate(L.cz('podpis')[..., 3], np.ones((21, 21))), 24)
        b = 1 - (1 - b) * (1 - .5 * np.clip(p / p.max() * 1.3, 0, 1))
    return b[..., None].astype('float32')


def litery(tekst, px, odstep=0, font='Montserrat-ExtraBold.ttf'):
    """Napis jako maska 0..1 przycięta do liter."""
    f = ImageFont.truetype(str(TU / font), px)
    w = sum(f.getlength(z) + odstep for z in tekst)
    im = Image.new('L', (int(w + px), int(px * 1.6)), 0)
    d = ImageDraw.Draw(im)
    x = px * .2
    for z in tekst:
        d.text((x, px * .2), z, 255, font=f)
        x += f.getlength(z) + odstep
    a = np.asarray(im).astype('float32') / 255
    return a[np.ix_(a.max(1) > .02, a.max(0) > .02)]


def wstaw(maska_, cx, cy, kolor=(1, 1, 1), w=W, h=H):
    """Maska liter wyśrodkowana w (cx, cy) jako premultiplied RGBA kadru."""
    q = np.zeros((h, w), 'float32')
    x, y = round(cx - maska_.shape[1] / 2), round(cy - maska_.shape[0] / 2)
    a, b = max(0, -x), max(0, -y)
    z = maska_[b:b + h - max(y, 0), a:a + w - max(x, 0)]
    q[max(y, 0):max(y, 0) + z.shape[0], max(x, 0):max(x, 0) + z.shape[1]] = z
    return np.dstack([q[..., None] * np.asarray(kolor, 'float32'), q])


# ---------------------------------------------------------------- ruch i światło
def wych(t, a, b, s=1.55):
    """Wejście z lekkim przestrzeleniem: 0..1."""
    u = min(max((t - a) / (b - a), 0), 1) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def plynnie(t, a, b):
    """Miękki start i koniec (quint)."""
    u = min(max((t - a) / (b - a), 0), 1)
    return u ** 3 * (u * (6 * u - 15) + 10)


class Pyl:
    """Drobiny w powietrzu w trzech planach: powoli płyną, bliższe są większe i bardziej rozmyte."""

    def __init__(s, n=130, ziarno=1, kolor=(1., .92, .75), moc=.10, vx=26, vy=-14):
        r = np.random.default_rng(ziarno)
        s.x, s.y, s.z = r.uniform(-60, W + 60, n), r.uniform(-60, H + 60, n), r.uniform(.25, 1, n) ** 1.6
        s.f, s.k, s.moc, s.vx, s.vy = r.uniform(0, 6.28, n), np.asarray(kolor, 'float32'), moc, vx, vy

    def rys(s, ob, t, moc=1.):
        x = (s.x + t * s.vx * (1 + 3 * s.z) + 14 * np.sin(t * .9 + s.f) + 60) % (W + 120) - 60
        y = (s.y + t * s.vy * (1 + 3 * s.z) + 10 * np.cos(t * .7 + s.f) + 60) % (H + 120) - 60
        r = 1.2 + 7.5 * s.z ** 2
        c = (s.moc * moc * (.55 + .45 * np.sin(t * 1.1 + s.f * 3)) / (1 + r * .22))[:, None] * s.k
        punkty(ob, x.astype('float64'), y.astype('float64'), c.astype('float64'), r.astype('float64'))
        return ob


def blask(cx, cy, r, w=W, h=H):
    """Poświata lampy: jasny środek i długi ogon."""
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot(x - cx, y - cy) / r
    return (np.exp(-d * d * 3) + .22 / (1 + (d * 2.2) ** 2.4)).astype('float32')


def wyj(ob, i=0, ziarno=1.1):
    """Światło 0..1 -> 8 bitów. Kolory do 1 zostają wierne, nadmiar światła bieleje."""
    m = ob.max(2, keepdims=True) - 1
    ob = ob + np.clip(m, 0, None) * .35
    v = cv2.pow(np.clip(ob, 0, 1).astype('float32'), 1 / 2.2) * 255
    oy, ox = (i * 37) % 64, (i * 23) % 64
    v += (ZIARNO[i % 2][oy:oy + H, ox:ox + W] * ziarno)[..., None]
    return np.clip(v + .5, 0, 255).astype('uint8')


def winietaf(moc=.42, cy=.5):
    y, x = np.mgrid[0:H, 0:W].astype('float32')
    d = np.hypot((x - W / 2) / (W * .78), (y - H * cy) / (H * .62))
    return (1 - moc * prog(.45, 1.25, d))[..., None].astype('float32')


def rozszerz(a, gora=0, dol=0, y_a=None, y_b=None, f=FZ):
    """Dokłada niebo nad zdjęciem i ziemię pod nim przez coraz mocniejsze rozciąganie skrajnych rzędów.
    gora/dol/y_a/y_b w pikselach oryginału. Punkt y oryginału jest potem w y + gora."""
    hs = a.shape[0] / f
    y_a = y_a if y_a is not None else hs * .3
    y_b = y_b if y_b is not None else hs * .85
    n = round((hs + gora + dol) * f)
    Y = np.arange(n) / f - gora
    s = Y.copy()
    if gora:
        g = Y < y_a
        s[g] = y_a - y_a * (1 - (1 - (y_a - Y[g]) / (y_a + gora)) ** ((y_a + gora) / y_a))
    if dol:
        d, z = Y > y_b, hs - y_b
        s[d] = y_b + z * (1 - (1 - np.minimum((Y[d] - y_b) / (z + dol), 1)) ** ((z + dol) / z))
    my = np.tile((np.clip(s, 0, hs - 1 / f) * f).astype('float32')[:, None], (1, a.shape[1]))
    mx = np.tile(np.arange(a.shape[1], dtype='float32'), (n, 1))
    return cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ---------------------------------------------------------------- sceny ze zdjęć
class Scena:
    """Zdjęcie w pionowym kadrze: tło (z dołożonym niebem i ziemią) i maszyna jako osobny, bliższy plan.
    sk: piksele kadru na piksel oryginału; punkt (sx, sy) oryginału ląduje w (X, Y)."""

    def __init__(s, naz, sk, sx, sy, X=W / 2, Y=1300, gora=0, dol=0, y_a=None, y_b=None, ton_=kolorki, plan=True, lat=False, roz=9, x0=0, x1=None):
        a = ton_(foto(naz))
        s.sk, s.sx, s.sy, s.X, s.Y = sk, sx, sy, X, Y
        s.f = None
        if plan:
            m = maskaz(naz)
            s.f = wytnij(naz, x0=x0, x1=x1, ton_=lambda _: a)
            if lat:                              # tylko gdy maszyna wyraźnie się przesuwa względem tła
                a = zalataj(a, m, roz)
        a = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        a = rozszerz(a, gora, dol, y_a, y_b, FZ / 2)
        s.b = Warstwa(a, np.ones(a.shape[:2], 'float32'), FZ / 2, 0, -gora, False)
        del _cache[naz]

    def rys(s, z=1., dx=0., dy=0., par=0., obr=0., masz=True, zt=None, w=W, h=H):
        """z: zbliżenie, par: o ile bliżej jest maszyna, zt: osobne zbliżenie tła."""
        ob = s.b.rys(s.sk * (zt or z), s.X + dx, s.Y + dy, s.sx, s.sy, obr, w=w, h=h, odbij=True)[..., :3]
        if masz and s.f is not None:
            ob = naloz(ob, s.f.rys(s.sk * z * (1 + par), s.X + dx * (1 + par * 3), s.Y + dy, s.sx, s.sy, obr, w=w, h=h))
        return ob

    def pkt(s, x, y, z=1., dx=0., dy=0.):
        return s.X + dx + (x - s.sx) * s.sk * z, s.Y + dy + (y - s.sy) * s.sk * z


@njit(fastmath=True, cache=True)
def wiory_rys(buf, X, Y, K, DL, SZ, C, A):
    """Drobne obrócone prostokąciki (zrębki, trociny) nakładane po kolei z wygładzonym brzegiem."""
    h, w = buf.shape[:2]
    for i in range(X.size):
        if A[i] <= .004:
            continue
        l, s = DL[i] * .5, SZ[i] * .5
        r = math.sqrt(l * l + s * s) + 1.5
        x0, x1 = max(0, int(X[i] - r)), min(w - 1, int(X[i] + r) + 1)
        y0, y1 = max(0, int(Y[i] - r)), min(h - 1, int(Y[i] + r) + 1)
        c, n = math.cos(K[i]), math.sin(K[i])
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u, v = (x - X[i]) * c + (y - Y[i]) * n, -(x - X[i]) * n + (y - Y[i]) * c
                k = min(max(l - abs(u) + .6, 0), 1) * min(max(s - abs(v) + .6, 0), 1) * A[i]
                if k > 0:
                    j = 1 + .22 * v / max(s, .5)
                    for q in range(3):
                        buf[y, x, q] = buf[y, x, q] * (1 - k) + C[i, q] * j * k


DREWNO = lin(np.array([[226, 186, 128], [205, 158, 98], [240, 208, 155], [178, 128, 76], [232, 196, 140], [150, 104, 62]], 'float32') / 255)


class Wiory:
    """Zrębki w locie: każda ma chwilę startu, punkt, prędkość, opór i własny obrót."""

    def __init__(s, t0, x, y, vx, vy, ziarno=1, graw=2300., opor=.9, rozm=(5, 17), zycie=1.6):
        r = np.random.default_rng(ziarno)
        n = len(t0)
        s.t0, s.x, s.y, s.vx, s.vy, s.g, s.o, s.z = t0, x, y, vx, vy, graw, opor, zycie
        s.dl = r.uniform(*rozm, n)
        s.sz = s.dl * r.uniform(.3, .62, n)
        s.k0, s.vk, s.f, s.vf = r.uniform(0, 6.28, n), r.uniform(-14, 14, n), r.uniform(0, 6.28, n), r.uniform(4, 16, n)
        s.c = DREWNO[r.integers(0, len(DREWNO), n)] * r.uniform(.6, 1.1, (n, 1)).astype('float32')

    def poz(s, t):
        d = np.maximum(t - s.t0, 0)
        e = (1 - np.exp(-s.o * d)) / s.o
        return s.x + s.vx * e, s.y + s.vy * e + s.g / s.o * (d - e), d

    def rys(s, ob, t, jasn=1.):
        x, y, d = s.poz(t)
        w = (d > 0) & (d < s.z) & (x > -30) & (x < W + 30) & (y > -30) & (y < H + 30)
        if w.any():
            f = np.abs(np.cos(s.f + s.vf * d))
            a = np.clip((s.z - d) / .3, 0, 1)
            wiory_rys(ob, x[w], y[w], (s.k0 + s.vk * d)[w], s.dl[w], (s.sz * (.25 + .75 * f))[w], (s.c * (.6 + .5 * f[:, None]) * jasn)[w].astype('float64'), a[w])
        return ob


def smuga(ob, dx=0, dy=0):
    """Rozmycie ruchu w poziomie i w pionie (w pikselach)."""
    if abs(dx) > 2:
        k = int(abs(dx)) | 1
        ob = cv2.blur(cv2.blur(ob, (k, 1)), (k // 2 | 1, 1))
    if abs(dy) > 2:
        k = int(abs(dy)) | 1
        ob = cv2.blur(cv2.blur(ob, (1, k)), (1, k // 2 | 1))
    return ob


def wiruj(q, kat, cx, cy, sk=1., rozm=0., n=5):
    """Część logo obrócona w miejscu, z rozmyciem obrotu (rozm: stopnie na klatkę)."""
    if rozm < 1.2:
        return obroc(q, kat, cx, cy, sk)
    s = 0
    for j in range(n):
        s = s + obroc(q, kat + rozm * ((j + .5) / n - .5), cx, cy, sk)
    return s / n


class Znak:
    """Finał wspólny dla serii: piła z zębatką dokręca się na miejsce, wchodzi drzewo, litery i podpis."""

    def __init__(s, L, cien=.5, roz=80):
        s.L = L
        s.ring, s.kolo, s.pod, s.gm = L.cz('ring'), L.cz('kolo'), L.cz('podpis'), L.cz('gmbh')
        s.lit = [L.cz(n) for n in ('W', 'U', 'B1', 'B2', 'E')]
        s.lx = [L.x(x) for x in (300, 790, 1230, 1620, 1990)]
        s.ly = L.y(1510)
        s.cien = podklad(L, cien, roz)
        yy = np.arange(H, dtype='float32')[:, None, None]
        s.dol = np.clip((L.y(1700) - yy) / 3 + 1, 0, 1)

    def przyciemnij(s, ob, moc=1.):
        return ob * (1 - s.cien * moc)

    def rys(s, ob, t, t0, ring=True, kolo=True, litery=True, kat=-200, cien=True):
        """t0: chwila, w której piła zaczyna się dokręcać. Całość trwa 1,9 s."""
        L = s.L
        if cien:
            ob = s.przyciemnij(ob, plynnie(t, t0 - .4, t0 + .7))
        p = wych(t, t0, t0 + .8, 1.4)
        if ring and p > 0:
            ob = naloz(ob, wiruj(s.ring, kat * (1 - wyjscie(t, t0, t0 + 1.4)), L.ox, L.oy, max(p, .02), 9 * (1 - wyjscie(t, t0, t0 + .6))), min(p * 1.6, 1))
        k = wych(t, t0 + .35, t0 + .95, 2.)
        if kolo and k > 0:
            ob = naloz(ob, obroc(s.kolo, 0, L.ox, L.oy, max(k, .02)), min(k * 1.6, 1))
        if litery:
            for j, q in enumerate(s.lit):
                u = wych(t, t0 + .45 + j * .08, t0 + 1.05 + j * .08, 1.3)
                if u > 0:
                    dy = L.s * 560 * (1 - u)
                    r = cv2.warpAffine(q, np.array([[1, 0, 0], [0, 1, dy]], 'float32'), (W, H)) if abs(dy) > .05 else q
                    ob = naloz(ob, r * (s.dol if dy > 0 else 1))
            ob = naloz(ob, s.gm, plynnie(t, t0 + 1.1, t0 + 1.6))
            ob = naloz(ob, s.pod, plynnie(t, t0 + 1.25, t0 + 1.8))
        return ob


def przy(q, s, dx, dy, cx=W / 2, cy=H / 2, obr=0.):
    """Gotowa warstwa kadru przeskalowana wokół (cx, cy) i przesunięta."""
    M = cv2.getRotationMatrix2D((cx, cy), obr, s)
    M[:, 2] += (dx, dy)
    return cv2.warpAffine(q, M, (q.shape[1], q.shape[0]), flags=cv2.INTER_LINEAR)


# ---------------------------------------------------------------- gotowe pionowe kadry ze zdjęć
KADRY = {                                            # sk, sx, sy, X, Y, gora, dol, y_a, y_b
    'jcb-pnie': (3.05, 1165, 315, 540, 960, 14, 14, 10, 600), 'forwarder': (2.10, 440, 520, 540, 1400, 190, 60, 150, 640),
    'sennebogen': (2.45, 640, 480, 540, 1300, 120, 60, 60, 600), 'drzewo': (3.05, 845, 315, 540, 960, 14, 14, 10, 600),
    'rebak': (1.95, 590, 560, 540, 1400, 210, 90, 170, 700), 'zniwa': (1.95, 385, 470, 540, 1420, 300, 60, 200, 600),
    'ciezarowka': (2.5, 706, 400, 540, 1010, 40, 40, 100, 720), 'jcb-pole': (2.45, 372, 520, 540, 1600, 230, 110, 60, 560),
    'pnie': (3.05, 1185, 315, 540, 960, 14, 14, 10, 600), 'grabie': (3.05, 715, 315, 540, 960, 14, 14, 10, 600),
    'zniwa-dron': (3.05, 880, 315, 540, 960, 14, 14, 10, 600), 'korzenie': (2.5, 330, 386, 540, 960, 14, 14, 20, 740),
    'albach': (2.5, 760, 420, 540, 1080, 60, 20, 100, 700), 'noc': (2.0, 445, 590, 540, 1540, 200, 20, 190, 740),
    'deere': (3.0, 560, 330, 540, 990, 40, 20, 60, 600)}
ZAP = 90                                             # zapas kadru z każdej strony


def plakat(naz, ton_=kolorki, zap=ZAP, **k):
    """Zdjęcie w pionowym kadrze z zapasem na ruch kamery, jako jeden obraz (mało pamięci)."""
    sk, sx, sy, X, Y, go, do, ya, yb = {**dict(enumerate(KADRY[naz]))}.values() if not k else [k.get(n, v) for n, v in zip(('sk', 'sx', 'sy', 'X', 'Y', 'gora', 'dol', 'y_a', 'y_b'), KADRY[naz])]
    a = rozszerz(ton_(foto(naz)), go, do, ya, yb)
    del _cache[naz]
    z = sk / FZ
    if z < .75:
        a = cv2.GaussianBlur(a, (0, 0), .45 / z)
    M = np.float32([[z, 0, X + zap - sx * sk], [0, z, Y + zap - (sy + go) * sk]])
    return cv2.warpAffine(a, M, (W + 2 * zap, H + 2 * zap), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).clip(0, None)


def ruch(a, z=1., dx=0., dy=0., cx=W / 2, cy=H / 2, obr=0., zap=ZAP):
    """Kadr z plakatu: zbliżenie wokół (cx, cy) i przesunięcie."""
    M = cv2.getRotationMatrix2D((cx + zap, cy + zap), obr, z)
    M[:, 2] += (dx - zap, dy - zap)
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def zmiekcz(a, s=22, moc=.3, kol=None):
    """Rozmyta i przyciemniona wersja kadru jako tło dla ostrego środka."""
    b = rozmyj(a, s) * moc
    return b * (np.asarray(kol, 'float32') if kol is not None else 1)

# ----93-102 (dopisane) ----
KADRY.update({
    # sk, sx, sy, X, Y, gora, dol, y_a, y_b   (sx,sy -> centroid maski maszyny)
    'transport': (1.6, 700, 350, 540, 1120, 260, 190, 240, 560),
    'naczepa':   (2.9, 460, 310, 540, 1150, 120, 90, 120, 470),
    'volvo':     (2.05, 560, 470, 540, 1150, 0, 0, 120, 870),
    'droga':     (2.5, 680, 400, 540, 1150, 70, 40, 200, 600),
    'galezie':   (2.6, 400, 420, 540, 1200, 65, 50, 150, 620),
    'lot':       (2.2, 1180, 450, 560, 1130, 200, 140, 140, 500),
    'plac':      (2.0, 800, 450, 540, 1240, 70, 40, 150, 560),
    'truk':      (2.5, 415, 460, 540, 1200, 70, 40, 140, 560),
    'pole':      (2.5, 537, 490, 540, 1150, 80, 50, 130, 560),
    'tory':      (2.5, 515, 390, 540, 1240, 70, 40, 150, 530),
    'crambo':    (2.6, 430, 400, 540, 1250, 60, 50, 150, 620),
})
