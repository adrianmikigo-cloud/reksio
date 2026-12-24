"""49 Broadcast: pasek transmisji sportowej wjeżdża od lewej, logo przecina sweep, na dole leci ticker dyscyplin z FAKTY."""
from PIL import ImageDraw, ImageFont

from silnik import *

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
BG = tlo('tlo_sala-ciemna_9x16.jpg') * .72
WIN = winieta(.45)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
FONTP = str(TU.parents[4] / 'site/assets/fonts/Oswald-Bold.ttf')
FB = ImageFont.truetype(FONTP, 96)
FM = ImageFont.truetype(FONTP, 46)
FS = ImageFont.truetype(FONTP, 58)
FT = ImageFont.truetype(FONTP, 44)
CZC = np.array([.64, .018, .027], 'float32')
BIC = np.array([.85, .85, .87], 'float32')
CZA = np.array([.012, .012, .014], 'float32')


def maska_pil(fn):
    im = Image.new('L', (W, H), 0)
    fn(ImageDraw.Draw(im))
    return np.asarray(im).astype('float32') / 255


def rys_bar(d):
    d.rectangle([58, 1318, 1022, 1498], 255)


BARM = maska_pil(rys_bar)
BARIMG = BARM[..., None] * CZC + (np.exp(-((yy - 1318) / 9) ** 2))[..., None] * BIC * .8 * BARM[..., None]


def rys_bar_tekst(d):
    d.text((540, 1384), 'REKSIO FIGHT TEAM', 255, FB, anchor='mm')
    d.text((540, 1462), 'KICKBOXING • BOKS • FITNESS', 255, FM, anchor='mm')


BART = maska_pil(rys_bar_tekst)


def rys_bug(d):
    d.rectangle([64, 296, 462, 390], 255)


BUGM = maska_pil(rys_bug)
BUGIMG = BUGM[..., None] * CZA


def rys_bug_tekst(d):
    d.text((263, 333), 'REKSIO', 255, FS, anchor='mm')
    d.rectangle([64, 296, 76, 390], 255)


BUGT = maska_pil(rys_bug_tekst)
# ticker: pasek 1800 px tekstu powtarzany w poziomie
TSEG = 'KICKBOXING • BOKS • FITNESS & KETTLEBELL • GRUPY DZIECIĘCE • '
tim = Image.new('L', (1800, 96), 0)
ImageDraw.Draw(tim).text((0, 48), TSEG, 255, FT, anchor='lm')
TILE = np.tile(np.asarray(tim).astype('float32') / 255, (1, 2))
TY = 1572


def przesun(img, dx=0., dy=0., kolor=None):
    Mv = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, Mv, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)


def klatka(t, i):
    ob = BG.copy()
    wipe = prog(0, 1, (-120 + 1340 * float(prog(.8, 3.4, t)) - xx) / 150)
    ob = ob * (1 - kr * wipe[..., None]) + kol * wipe[..., None] * (1 + .22 * gasnie(t, 3.4, .4, .08))
    # bug wjeżdża z góry
    dy = -170 * (1 - float(wyjscie(t, 1.35, 2.0)))
    if t > 1.35:
        ob = ob * (1 - przesun(BUGM, dy=dy)[..., None]) + przesun(BUGIMG, dy=dy)
        ob += przesun(BUGT, dy=dy)[..., None] * (BIC * .9 + CZC * .35) * 1.3
    # dolny pasek wjeżdża z lewej
    dx = -1080 * (1 - float(wyjscie(t, .7, 1.55)))
    if t > .7:
        bm = przesun(BARM, dx=dx)
        ob = ob * (1 - bm[..., None]) + przesun(BARIMG, dx=dx) * (bm[..., None] > .01)
        ob += przesun(BART, dx=dx)[..., None] * BIC * 1.35
    # ticker
    ain = float(prog(2.0, 2.7, t))
    if ain > 0:
        off = int(t * 230) % 1800
        strip = TILE[:, off:off + W] * ain
        sub = ob[TY:TY + 96]
        ob[TY:TY + 96] = sub * (1 - strip[..., None]) + BIC * strip[..., None] * 1.2
        ob[TY - 8:TY] = ob[TY - 8:TY] * (1 - ain) + CZC * ain
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .035 * float(prog(3.4, 7, t)), cy=880), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .03 * math.sin(2 * math.pi * t / 6), cy=880)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('49-broadcast', klatka, SEK, 6.4, samo, 'broadcast')
