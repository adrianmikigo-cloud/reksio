"""55 Neon outline (szablon uniwersalny): kontur znaku zapala się sektorami od góry jak rurki neonowe, potem ciało znaku."""
from silnik import *

import konfig as K

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_cegla-neon_9x16.jpg') * .8
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
kr0 = kr[..., 0]
EDGE = np.clip(cv2.dilate(kr0, np.ones((9, 9), 'uint8'), iterations=2) - cv2.erode(kr0, np.ones((9, 9), 'uint8'), iterations=2), 0, 1)
ANG = np.mod(np.arctan2(yy - 850, xx - 540) + math.pi / 2, 2 * math.pi) / (2 * math.pi)


def klatka(t, i):
    ob = BG * 1.05
    s = float(prog(.6, 3.4, t)) * 1.06
    on = prog(-.015, .015, s - ANG) * EDGE
    fl = 1.0
    if t < 3.6:
        fl = .78 + .22 * math.sin(37 * t) * math.sin(13.7 * t)
        fl *= float(prog(.6, .75, t)) * .3 + .7
    neon = on[..., None] * K.K_CZERWONY * 2.3 * fl
    ob += neon + (rozmyj(on, 7) * .9)[..., None] * K.K_CZERWONY * fl
    # czoło zapłonu: jasny punkt biegnący po konturze
    if .6 < t < 3.5:
        a = (s % 1.06) * 2 * math.pi - math.pi / 2
        gx, gy = 540 + 470 * math.cos(a), 850 + 470 * math.sin(a)
        ob += (np.exp(-((xx - gx) ** 2 + (yy - gy) ** 2) / 60 ** 2) * 1.6)[..., None] * K.K_BIALY
    pbody = float(prog(3.6, 5.2, t))
    if pbody > 0:
        ob = ob * (1 - kr * pbody * .55) + kol * pbody * .55
    pfin = float(prog(5.4, 6.4, t))
    if pfin > 0:
        ob = ob * (1 - kr * pfin * .6) + kol * pfin * .6
    ob = ob * WIN
    return ton(kamera(ob, 1.01 + .035 * float(prog(5.4, 7, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG * (0.92 + .08 * math.sin(2 * math.pi * t / 6)), 1.04, 10 * math.sin(2 * math.pi * t / 6), cy=900)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('55-neon-outline', klatka, SEK, 6.4, samo, 'neon-outline')
