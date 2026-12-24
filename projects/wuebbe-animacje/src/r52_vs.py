"""52 VS/Face-off (szablon uniwersalny): panele wjeżdżają z boków, logo A w kolorze vs logo B w szarości (placeholder slotu B), stamp VS."""
from PIL import ImageDraw, ImageFont

from silnik import *

import konfig as K

SEK = 7.0
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
BG = ((.004 + .008 * (1 - yy / H))[..., None] * np.array([.8, .95, 1.3], 'float32'))
# ukośna granica paneli
GRAN = 540 + (yy - 960) * .16
PAN_L = prog(-14, 14, GRAN - xx)
PAN_R = 1 - PAN_L
ka, xa, ya = polozenie(.42, cy=770, cx=262)
kolA, krA = logo(K.LOGO_PELNE, ka, xa, ya)
kolB0, krB = logo(K.LOGO_PELNE, ka, xa + 556, ya)
kolB = kolB0.mean(-1, keepdims=True) * np.array([.62, .78, 1.05], 'float32') * .8
LEFT = PAN_L[..., None] * np.array([.028, .068, .008], 'float32') + PAN_L[..., None] * kolA * 1.15  # WUEBBE: ciemna zieleń marki zamiast czerwieni
RIGHT = PAN_R[..., None] * np.array([.008, .012, .010], 'float32') + PAN_R[..., None] * kolB * 1.15
LMASK = np.clip(PAN_L + krA[..., 0], 0, 1)
RMASK = np.clip(PAN_R + krB[..., 0], 0, 1)
RAD = np.hypot(xx - 540, yy - 790)
DISC = (RAD < 138).astype('float32')
RING = np.exp(-((RAD - 138) / 10) ** 2)
FONT = ImageFont.truetype(K.FONT_BOLD, 152)
im = Image.new('L', (W, H), 0)
ImageDraw.Draw(im).text((540, 790), K.TEKST_VS, 255, FONT, anchor='mm')
VST = np.asarray(im).astype('float32') / 255


def przesun(img, dx=0., dy=0.):
    return cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=0)


def klatka(t, i):
    ob = BG.copy()
    dxL = -620 * (1 - float(wyjscie(t, .6, 1.8)))
    dxR = 620 * (1 - float(wyjscie(t, .85, 2.05)))
    lm = przesun(LMASK, dx=dxL)
    rm = przesun(RMASK, dx=dxR)
    ob = ob * (1 - lm[..., None]) + przesun(LEFT, dx=dxL)
    ob = ob * (1 - rm[..., None]) + przesun(RIGHT, dx=dxR)
    # ukośna linia podziału błyska przy zderzeniu paneli
    podzial = np.exp(-((xx - GRAN) / 7) ** 2) * float(prog(1.8, 2.1, t)) * (1 - float(prog(3.4, 4.6, t)) * .7)
    ob += (podzial * 1.2)[..., None] * K.K_BIALY
    # stamp VS
    pv = float(prog(2.05, 2.3, t))
    if pv > 0:
        fl = 1 + 1.3 * gasnie(t, 2.05, .5, .05)
        ob = ob * (1 - DISC[..., None] * pv) + DISC[..., None] * K.K_CZERWONY * .9 * pv * fl
        ob += RING[..., None] * K.K_BIALY * pv * (0.7 + gasnie(t, 2.05, .4, .04))
        ob += VST[..., None] * K.K_BIALY * pv * fl * 1.4
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .03 * float(prog(3.6, 7, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = BG.copy()
    gra = 540 + (yy - 960) * .16 + 26 * math.sin(2 * math.pi * t / 6)
    ob += (np.exp(-((xx - gra) / 9) ** 2) * .18)[..., None] * K.K_BIALY
    return ton(kamera(ob, 1.04, cy=900) * WIN, 1.35, i)


if __name__ == '__main__':
    start('52-vs', klatka, SEK, 6.4, samo, 'vs')
