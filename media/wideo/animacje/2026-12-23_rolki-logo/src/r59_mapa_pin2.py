"""59 Mapa pin x2 (szablon uniwersalny): dwie pinezki (logo + druga lokalizacja z konfigu), trasa rysuje się między czubkami."""
from PIL import ImageDraw, ImageFont

from silnik import *

import konfig as K

SEK = 7.5
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(59)
st = np.zeros((H, W), 'float32')
for _ in range(110):
    px, py = r.uniform(0, W), r.uniform(0, H)
    ang = r.uniform(0, 2 * math.pi)
    for _ in range(r.integers(4, 14)):
        nx, ny = px + 90 * math.cos(ang) * r.uniform(.4, 1.4), py + 90 * math.sin(ang) * r.uniform(.4, 1.4)
        cv2.line(st, (int(px), int(py)), (int(nx), int(ny)), float(r.uniform(.25, .8)), int(r.integers(2, 6)))
        px, py, ang = nx, ny, ang + r.uniform(-.7, .7)
STREET = cv2.GaussianBlur(st, (0, 0), 1.1)[..., None] * np.array([.30, .48, .82], 'float32') * .30
GRID = np.zeros((H, W), 'float32')
GRID[::90, :] = .3
GRID[:, ::90] = .3
GRID = cv2.GaussianBlur(GRID, (0, 0), .7)
BG = np.array([.006, .009, .018], 'float32') + STREET + GRID[..., None] * np.array([.02, .035, .06], 'float32')


def pin(cx, cy, rad, kmini, szary=False):
    tip = cy + rad * 1.58
    mask = (((xx - cx) ** 2 + (yy - cy) ** 2 < rad ** 2)
            | ((yy >= cy) & (yy <= tip) & (np.abs(xx - cx) < rad * (1 - (yy - cy) / (tip - cy))))).astype('float32')
    edge = np.clip(cv2.dilate(mask, np.ones((7, 7), 'uint8')) - cv2.erode(mask, np.ones((11, 11), 'uint8')), 0, 1)
    disc = (np.hypot(xx - cx, yy - cy) < rad * .84).astype('float32')
    kk, xx2, yy2 = polozenie(kmini, cy=cy, cx=cx)
    kl, krr = logo(K.LOGO_PELNE, kk, xx2, yy2)
    if szary:
        kl = kl.mean(-1, keepdims=True) * np.array([.8, .9, 1.05], 'float32')
    img = (mask[..., None] * K.K_CZERWONY * .9 + edge[..., None] * K.K_BIALY * .95
           + disc[..., None] * K.K_BIALY * (1 - krr))
    img = img * (1 - krr) + kl * 1.15
    return img, np.maximum(mask, krr[..., 0]), tip


IMG1, AL1, TIP1 = pin(395., 665., 198., .29)
IMG2, AL2, TIP2 = pin(725., 700., 148., .21, szary=True)
# ruta: łuk między czubkami rysowany odcinkami z przerwami
route_u8 = np.zeros((H, W), 'uint8')
pts_r = []
for s in np.linspace(0, 1, 160):
    bx = (1 - s) ** 2 * 395 + 2 * (1 - s) * s * 560 + s ** 2 * 725
    by = (1 - s) ** 2 * TIP1 + 2 * (1 - s) * s * (TIP1 - 250) + s ** 2 * TIP2
    pts_r.append((bx, by))
for s_i in range(0, 159, 2):
    cv2.line(route_u8, tuple(int(v) for v in pts_r[s_i]), tuple(int(v) for v in pts_r[s_i + 1]), 255, 8, cv2.LINE_AA)
ROUTE = cv2.GaussianBlur(route_u8.astype('float32') / 255, (0, 0), 1.4)
FONT1 = ImageFont.truetype(K.FONT_BOLD, 54)
FONT2 = ImageFont.truetype(K.FONT_BOLD, 40)


def etykieta(s, cx, cy, font):
    im = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(im)
    dr.text((cx, cy), s, 255, font, anchor='mm')
    wdt = dr.textlength(s, font=font)
    dr.rectangle([cx - wdt / 2, cy + 40, cx + wdt / 2, cy + 48], 255)
    return np.asarray(im).astype('float32') / 255


ET1 = etykieta(K.ETYKIETA_MAPA, 395, 1165, FONT1) if K.ETYKIETA_MAPA else np.zeros((H, W), 'float32')
ET2 = etykieta(K.ETYKIETA_MAPA2, 725, 1135, FONT2) if K.ETYKIETA_MAPA2 else np.zeros((H, W), 'float32')
RAD1 = np.hypot(xx - 395, yy - TIP1)
RAD2 = np.hypot(xx - 725, yy - TIP2)


def fala(t, t0, RAD, moc=1.):
    ob = np.zeros((H, W, 3), 'float32')
    for dly in (0., .5):
        age = t - t0 - dly
        if 0 < age < 1.7:
            rr = 70 + age * 400
            ob += (np.exp(-((RAD - rr) / 14) ** 2) * (1 - age / 1.7) ** 1.4 * moc)[..., None] * K.K_CZERWONY * 1.5
    return ob


def spadek(t, t0, t1):
    e = float(wyjscie(t, t0, t1))
    dy = -1150 * (1 - e)
    if t > t1:
        dy += -24 * math.exp(-(t - t1) / .16) * math.sin(20 * (t - t1))
    return dy


def klatka(t, i):
    ob = kamera(BG, 1.05 - .04 * float(prog(.7, 2.4, t)), cy=880)
    rev = float(prog(2.6, 4.3, t))
    if rev > 0:
        ob += ROUTE[..., None] * K.K_BIALY * prog(-30, 30, (-395 + 1260 * rev) - xx)[..., None] * 1.1
    for img, al, t0, t1 in ((IMG1, AL1, .7, 1.7), (IMG2, AL2, 2.1, 3.0)):
        dy = spadek(t, t0, t1)
        Mv = np.float32([[1, 0, 0], [0, 1, dy]])
        pimg = cv2.warpAffine(img, Mv, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        pal = cv2.warpAffine(al, Mv, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        ob = ob * (1 - pal[..., None]) + pimg * (pal[..., None] > .01)
    ob += fala(t, 1.75, RAD1) + fala(t, 3.05, RAD2, .8)
    ob += ET1[..., None] * K.K_BIALY * float(prog(2.2, 3.0, t)) * 1.15
    ob += ET2[..., None] * K.K_BIALY * float(prog(3.4, 4.2, t)) * 1.1
    ob = ob * WIN
    return ton(ob, 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.04 + .02 * math.sin(2 * math.pi * t / 6), 14 * math.sin(2 * math.pi * t / 6), cy=880)
    ob += ROUTE[..., None] * K.K_BIALY * (.18 + .10 * math.sin(2 * math.pi * t / 3))
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('59-mapa-pin2', klatka, SEK, 6.9, samo, 'mapa2')
