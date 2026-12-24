"""47 Śnieg/zaspa: płatki sypią się nocą, zaspa rośnie od dołu wyżej tam, gdzie znak, na końcu wraca kolor logo."""
from silnik import *

SEK = 7.5
k, x, y = polozenie()
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
WIN = winieta(.5)
BG = rozmyj(tlo('tlo_miasto-noca_9x16.jpg'), 16) * np.array([.5, .62, .92], 'float32') * .8
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
N1 = szum(47, W, H, 240, 4)
N2 = szum(48, W, H, 36, 3)
SNOW = ((.48 + .18 * N2) * (.82 + .28 * N1))[..., None] * np.array([.82, .90, 1.12], 'float32')
r = np.random.default_rng(47)
NF = 1100
FX0 = r.uniform(-20, W + 20, NF)
FY0 = r.uniform(0, H, NF)
SPD = r.uniform(85, 260, NF)
PH = r.uniform(0, 6.28, NF)
FR = r.uniform(1.5, 3.4, NF)
FC = (np.array([.42, .48, .60], 'float32') * r.uniform(.6, 1.1, NF)[:, None]).astype('float64')


def platki(t):
    X = np.mod(FX0 + 20 * np.sin(t * 1.3 + PH) + 10 * t, W + 40) - 20
    Y = np.mod(FY0 + SPD * t, H + 30) - 15
    b = np.zeros((H, W, 3), 'float32')
    punkty(b, X.astype('float64'), Y.astype('float64'), FC, FR.astype('float64'))
    return b


def klatka(t, i):
    p = float(wyjscie(t, .6, 4.8))
    front = H - p * 1080 + (N1 - .5) * 280 - 240 * kr[..., 0] + 16 * math.sin(.9 * t) * p
    snow = prog(-25, 35, yy - front)
    ob = BG * (1 - snow[..., None]) + SNOW * snow[..., None]
    ob += platki(t)
    pfin = float(prog(5.2, 6.5, t))
    if pfin > 0:
        ob = ob * (1 - kr * pfin) + kol * pfin * (1 + .18 * gasnie(t, 5.2, .5, .08))
    ob = ob * WIN
    return ton(kamera(ob, 1.05 - .04 * float(prog(5.2, 7.5, t)), cy=900), 1.35, i)


def samo(t, i):
    ob = kamera(BG + platki(t), 1.04, 10 * math.sin(2 * math.pi * t / 6), cy=900)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('47-snieg', klatka, SEK, 6.9, samo, 'snieg')
