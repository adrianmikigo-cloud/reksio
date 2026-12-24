"""54 Kinetic hasło (szablon uniwersalny): trzy słowa z konfigu wchodzą kolejno, finał: logo + stos małych słów."""
from PIL import ImageDraw, ImageFont

from silnik import *

import konfig as K

SEK = 7.5
k, x, y = polozenie(cy=880)
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_sala-ciemna_9x16.jpg') * .95  # WUEBBE: neutralna sala zamiast ringu (zmiana tylko w kopii WUEBBE)
WIN = winieta(.5)
SLOWA = [w for w in K.TEKST_HASLO if w][:3]


def dopasuj(s, maxw, start):
    for px in range(start, 40, -6):
        f = ImageFont.truetype(K.FONT_BOLD, px)
        im = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(im)
        if d.textlength(s, font=f) <= maxw:
            return f
    return ImageFont.truetype(K.FONT_BOLD, 48)


def tekst_maska(s, font, cx, cy):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((cx, cy), s, 255, font, anchor='mm')
    return np.asarray(im).astype('float32') / 255


BIG = [tekst_maska(s, dopasuj(s, 900, 210), 540, 430) for s in SLOWA]
F72 = ImageFont.truetype(K.FONT_BOLD, 72)
SMALL = [tekst_maska(s, F72, 540, 1390 + 108 * j) for j, s in enumerate(SLOWA)]
KOLO = [K.K_BIALY, K.K_CZERWONY, K.K_BIALY]
T0 = [.7, 1.9, 3.1]


def przesun(img, dx):
    return cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=0)


def klatka(t, i):
    ob = BG.copy()
    for j, m in enumerate(BIG):
        kier = -1 if j % 2 == 0 else 1
        dx = kier * 980 * (1 - float(wyjscie(t, T0[j], T0[j] + .34)))
        a = float(prog(T0[j], T0[j] + .2, t))
        if j < len(BIG) - 1:
            a *= 1 - float(prog(T0[j + 1] - .18, T0[j + 1] + .1, t))
        if a > 0:
            fl = 1 + 1.1 * gasnie(t, T0[j] + .3, .3, .04)
            ob += przesun(m, dx)[..., None] * KOLO[j] * a * fl * 1.5
    pl = float(prog(4.35, 5.4, t))
    if pl > 0:
        ob = ob * (1 - kr * pl) + kol * pl * (1 + .25 * gasnie(t, 4.35, .45, .06))
    for j, m in enumerate(SMALL):
        a = float(prog(5.1 + .35 * j, 5.5 + .35 * j, t))
        if a > 0:
            ob += m[..., None] * (K.K_BIALY if j != 1 else K.K_CZERWONY) * a * 1.25
    ob = ob * WIN
    return ton(kamera(ob, 1.03 + .03 * float(prog(4.35, 7.5, t)), cy=880), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .04 * math.sin(2 * math.pi * t / 6), cy=880)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('54-kinetic', klatka, SEK, 6.9, samo, 'kinetic')
