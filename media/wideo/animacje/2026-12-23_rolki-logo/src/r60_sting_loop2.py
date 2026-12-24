"""60 Sting-loop v2 (szablon uniwersalny): puls logo na beat co 1 s + kwadratowe pierścienie i narożniki ramki. Okres 1 s x3."""
from silnik import *

import konfig as K

SEK = 3.0
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_sala-ciemna_9x16.jpg')
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
DISTQ = np.maximum(np.abs(xx - 540), np.abs(yy - 850))
# narożniki ramki (L-kształty) rysowane raz
corn = np.zeros((H, W), 'uint8')
for (cxr, cyr, sx, sy) in ((150, 420, 1, 1), (930, 420, -1, 1), (150, 1280, 1, -1), (930, 1280, -1, -1)):
    cv2.line(corn, (cxr, cyr), (cxr + sx * 150, cyr), 255, 10, cv2.LINE_AA)
    cv2.line(corn, (cxr, cyr), (cxr, cyr + sy * 150), 255, 10, cv2.LINE_AA)
CORN = cv2.GaussianBlur(corn.astype('float32') / 255, (0, 0), 1.2)


def klatka(t, i):
    ph = t % 1.0
    pulse = math.exp(-ph / .22)
    ob = BG * (1.05 + .22 * pulse)
    ob = ob * (1 - kr) + kol * (1 + .5 * pulse)
    q = 230 + ph * 560
    ring = np.exp(-((DISTQ - q) / 11) ** 2) * (1 - ph) ** 1.5 * 1.05
    ob += ring[..., None] * K.K_CZERWONY
    ob += (CORN * (.22 + .6 * pulse))[..., None] * K.K_CZERWONY
    ob = ob * WIN
    return ton(kamera(ob, 1 + .022 * pulse + .008 * math.sin(2 * math.pi * ph), cy=850), 1.35, i)


if __name__ == '__main__':
    film('60-sting-loop2', klatka, SEK, 2.2)
