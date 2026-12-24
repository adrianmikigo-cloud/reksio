"""53 Stamp/wynik (szablon uniwersalny): pieczęć z tekstem z konfigu wbija się w logo z falą uderzeniową i wstrząsem."""
from PIL import ImageDraw, ImageFont

from silnik import *

import konfig as K

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_sala-ciemna_9x16.jpg') * .9
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.hypot(xx - 540, yy - 850)
FONT = ImageFont.truetype(K.FONT_BOLD, 168)
im = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(im)
tw = dr.textlength(K.TEKST_STAMP, font=FONT)
dr.rectangle([540 - tw / 2 - 46, 850 - 138, 540 + tw / 2 + 46, 850 + 138], outline=255, width=14)
dr.text((540, 850), K.TEKST_STAMP, 255, FONT, anchor='mm')
STAMP0 = np.asarray(im).astype('float32') / 255
STAMP = cv2.warpAffine(STAMP0, cv2.getRotationMatrix2D((540, 850), -14, 1.0), (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
T_HIT = 2.6


def klatka(t, i):
    pl = float(prog(.8, 2.2, t))
    ob = BG * (1 - .3 * pl) + kol * pl * .85
    if t > 2.3:
        dy = -430 * (1 - float(wyjscie(t, 2.3, T_HIT)))
        a = float(prog(2.3, T_HIT, t))
        if T_HIT < t < T_HIT + .5:
            dy += 10 * math.sin(48 * (t - T_HIT)) * math.exp(-(t - T_HIT) / .14)
        sm = cv2.warpAffine(STAMP, np.float32([[1, 0, 0], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        col = K.K_CZERWONY * (1.5 + 1.6 * gasnie(t, T_HIT, .35, .04))
        ob += sm[..., None] * col * a * float(prog(2.3, 2.55, t))
    if t > T_HIT:
        age = t - T_HIT
        if age < .95:
            rr = 90 + age * 950
            ring = np.exp(-((RAD - rr) / 26) ** 2) * (1 - age / .95) ** 1.4
            ob += ring[..., None] * K.K_CZERWONY * 1.4
    sh = gasnie(t, T_HIT, .22, .02)
    ob = ob * WIN
    return ton(kamera(ob, 1.02 + .025 * float(prog(3.4, 7, t)), 11 * sh * math.sin(55 * t), 8 * sh * math.cos(49 * t), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .04 * math.sin(2 * math.pi * t / 6), 12 * math.sin(2 * math.pi * t / 6 + 1), cy=850)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('53-stamp', klatka, SEK, 6.4, samo, 'stamp')
