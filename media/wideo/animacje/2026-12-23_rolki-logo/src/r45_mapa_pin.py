"""45 Mapa/pin: schemat mapy zapada się w ciemność, pinezka z logo spada i pulsuje falami.
    Mapa jest schematyczna (żadne prawdziwe ulice/adresy), etykieta to tylko nazwa siedziby klubu z FAKTY."""
from PIL import ImageDraw, ImageFont

from silnik import *

SEK = 7.5
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
r = np.random.default_rng(45)
# ---- schematyczne ulice i siatka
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
GRID[::90, :] = .30
GRID[:, ::90] = .30
GRID = cv2.GaussianBlur(GRID, (0, 0), .7)
BG = np.array([.006, .009, .018], 'float32') + STREET + GRID[..., None] * np.array([.02, .035, .06], 'float32')
# ---- pinezka: głowa + czubek, biała tarcza i mini-logo w środku
CX, CYH, TIP = 540., 690., 1015.
PIN = (((xx - CX) ** 2 + (yy - CYH) ** 2 < 205 ** 2)
       | ((yy >= CYH) & (yy <= TIP) & (np.abs(xx - CX) < 205 * (1 - (yy - CYH) / (TIP - CYH))))).astype('float32')
PINEDGE = np.clip(PIN - cv2.erode(PIN, np.ones((11, 11), 'uint8')) + cv2.dilate(PIN, np.ones((7, 7), 'uint8')) - PIN, 0, 1)
DISC = (np.hypot(xx - CX, yy - CYH) < 172).astype('float32')
k2, x2, y2 = polozenie(.30, cy=CYH)
kol2, kr2 = logo('reksio_logo_primary_ciemne-tlo', k2, x2, y2)
CZC = np.array([.72, .008, .008], 'float32')
PINIMG = (PIN[..., None] * CZC * .9 + PINEDGE[..., None] * np.array([.85, .85, .87], 'float32')
          + DISC[..., None] * np.array([.80, .80, .82], 'float32') * (1 - kr2))
PINIMG = PINIMG * (1 - kr2) + kol2 * 1.15
PINAL = np.maximum(PIN, kr2[..., 0])
RADP = np.hypot(xx - CX, yy - TIP)
FONT = ImageFont.truetype(str(TU.parents[4] / 'site/assets/fonts/Oswald-Bold.ttf'), 58)
im = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(im)
dr.text((CX, 1180), 'SKARSZEWY', 255, FONT, anchor='mm')
dr.rectangle([CX - 190, 1222, CX + 190, 1234], 255)
LAB = np.asarray(im).astype('float32') / 255
BIC = np.array([.85, .86, .88], 'float32')


def fale(t, moc):
    ob = np.zeros((H, W, 3), 'float32')
    for dly in (0., .5):
        age = t - 1.75 - dly
        if 0 < age < 1.7:
            rr = 80 + age * 460
            ring = np.exp(-((RADP - rr) / 15) ** 2) * (1 - age / 1.7) ** 1.4 * moc
            ob += ring[..., None] * CZC * 1.5
    return ob


def scena(t, i, pin=True):
    e = float(wyjscie(t, .7, 1.7))
    dy = -1180 * (1 - e)
    if t > 1.7:
        dy += -26 * math.exp(-(t - 1.7) / .16) * math.sin(20 * (t - 1.7))
    ob = kamera(BG, 1.06 - .05 * float(prog(.7, 2.2, t)), cy=880)
    ob += fale(t, 1.)
    if pin:
        Mv = np.float32([[1, 0, 0], [0, 1, dy]])
        pimg = cv2.warpAffine(PINIMG, Mv, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        pal = cv2.warpAffine(PINAL, Mv, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        ob = ob * (1 - pal[..., None]) + pimg * (pal[..., None] > .01)
        ob += LAB[..., None] * BIC * float(prog(2.3, 3.1, t)) * 1.2
    ob = ob * WIN
    return ton(ob, 1.35, i)


def klatka(t, i):
    return scena(t, i, True)


def samo(t, i):
    ob = kamera(BG, 1.04 + .03 * math.sin(2 * math.pi * t / 6), 18 * math.sin(2 * math.pi * t / 6 + 1), cy=880)
    ob += fale(t % 2 + .4, .7) * (.6 + .4 * math.sin(2 * math.pi * t / 2))
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('45-mapa-pin', klatka, SEK, 6.9, samo, 'mapa')
