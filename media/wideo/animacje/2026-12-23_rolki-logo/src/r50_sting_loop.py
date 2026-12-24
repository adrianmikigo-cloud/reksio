"""50 Sting/pętla: trzymiesięczny (3 s) znak-puls na beat co sekundę, pierścień wraca dokładnie w punkt startu."""
from silnik import *

SEK = 3.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
BG = tlo('tlo_ring-ciemny_9x16.jpg')
WIN = winieta(.5)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
RAD = np.hypot(xx - 540, yy - 850)
CZC = np.array([.90, .012, .012], 'float32')
GLOW = rozmyj(kr[..., 0], 26)


def klatka(t, i):
    ph = t % 1.0
    pulse = math.exp(-ph / .22)
    ob = BG * (1.05 + .25 * pulse)
    ob = ob * (1 - kr) + kol * (1 + .5 * pulse)
    r = 360 + ph * 560
    ring = np.exp(-((RAD - r) / 13) ** 2) * (1 - ph) ** 1.5 * 1.05
    ob += ring[..., None] * CZC
    ob += (GLOW * .10 * (1 + pulse))[..., None] * CZC * (1 - kr)
    ob = ob * WIN
    return ton(kamera(ob, 1 + .022 * pulse + .008 * math.sin(2 * math.pi * ph), cy=850), 1.35, i)


if __name__ == '__main__':
    film('50-sting-loop', klatka, SEK, 2.2)
