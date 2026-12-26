"""Tapety 4K WÜBBE: dwanaście kolaży 3840×2160 ze zdjęć firmy, masek i wektorowego logo.

Rodziny: wycinanka (maszyna na czystym tle), przenikanie (dwa zdjęcia w jednym kadrze),
blueprint (rysunek techniczny na zdjęciu) i wektor (efekt rysowany w kodzie + zdjęcie).

Użycie:  python tapety.py            # wszystkie
         python tapety.py 1 4 7      # wybrane numery
"""
import math
import sys

import cv2
import numpy as np

import tapeta as T
from foto import kolorki
from tapeta import H4, W4, ZIEL

TAPETY = []


def tapeta(f):
    TAPETY.append(f)
    return f


def pudelko(m):
    """Obrys maski: x0, y0, x1, y1."""
    ys, xs = np.nonzero(m > .5)
    return xs.min(), ys.min(), xs.max(), ys.max()


def maszyna(ob, naz, szer, x, y, obr=0., cien=.45, ton_=None, cien_dy=None, min_frac=.12, niebo=False):
    """Wstawia wyciętą maszynę tak, by miała 'szer' pikseli i środek w (x, y)."""
    rgb, m = T.wycieta(naz, kolorki if ton_ is None else ton_, min_frac, niebo)
    x0, y0, x1, y1 = pudelko(m)
    sk = szer / max(1, x1 - x0)
    dy = 26 * sk if cien_dy is None else cien_dy
    return T.wklej(ob, rgb, m, sk, x, y, (x0 + x1) / 2, (y0 + y1) / 2, obr=obr, cien=cien,
                   cien_dy=dy, cien_roz=max(18, 26 * sk)), sk, (x0, y0, x1, y1)


def zakoncz(ob, moc_win=.40, ziarno=.7):
    return ob * T.winieta4k(moc_win)


# ------------------------------------------------------------------ wycinanki
@tapeta
def w01_sennebogen():
    """Sennebogen wycięty z tła, za nim wielka zębatka jak słońce nad horyzontem."""
    ob = T.gradient((.006, .020, .012), (.024, .062, .028), 1.15)
    ob = ob + T.blask4k(2850, 700, 2100, (.75, 1., .62), .10)
    ob = T.zebatka(ob, 1850, 2850, 700, kolor=(1, 1, 1), moc=.16, obr=12)
    ob = ob + T.blask4k(2850, 700, 900, (1., .98, .90), .10)
    ob = T.tasma(ob, 1655, 0, W4, (1., 1., 1.), 3, .18)
    ob = T.gradient((0, 0, 0), (.012, .026, .014), 2.6) * .55 + ob * .45
    ob = T.cien_elipsa(ob, 1660, 1730, 1230, 95, .60)
    ob, sk, bb = maszyna(ob, 'sennebogen', 2020, 1620, 1320, cien=.28)
    ob = T.tasma(ob, 1655, 0, W4, ZIEL, 4, .45)
    q = T.logocz('wszystko', 760, 3120, 1836, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .42)


@tapeta
def w02_volvo():
    """Harwester wycięty na głębokiej zieleni, za nim zębatka i pył leśny."""
    ob = T.gradient((.007, .022, .013), (.020, .050, .024), 1.15)
    ob = ob + T.blask4k(3050, 600, 1750, (.85, 1., .72), .11)
    ob = T.zebatka(ob, 2150, 3020, 620, kolor=(1, 1, 1), moc=.14, obr=9)
    ob = T.cien_elipsa(ob, 1880, 1790, 1080, 90, .55)
    ob = T.tasma(ob, 1660, 0, W4, (1., 1., 1.), 3, .14)
    ob, sk, bb = maszyna(ob, 'volvo', 1450, 1850, 1180, cien=.30, min_frac=.30)
    ob = T.drobiny(ob, n=520, seed=23, kolor=(.86, .80, .62), moc=.16, zasieg=(.15, 1.))
    ob = T.tasma(ob, 1660, 0, W4, ZIEL, 4, .40)
    q = T.logocz('wszystko', 760, 700, 1836, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .42)


@tapeta
def w03_jcb():
    """JCB na polu: lekko rozmyte własne zdjęcie jako tło, ostra maszyna przed nim."""
    tlo = T.kadr('pole', sk=1.6, ostrosc=False)
    ob = T.rozmycie_tla(tlo, 78) * np.array([1.03, 1., .95], 'float32')
    ob = ob + T.blask4k(3150, 380, 1100, (1., .93, .72), .28)
    ob = T.cien_elipsa(ob, 1850, 1830, 1250, 90, .40)
    ob, sk, bb = maszyna(ob, 'jcb-pole', 2600, 1780, 1330, cien=.24, cien_dy=40)
    ob = T.drobiny(ob, n=300, seed=5, kolor=(1., .94, .78), moc=.13, zasieg=(.05, .55))
    ob = T.tasma(ob, 1870, 0, W4, ZIEL, 5, .30)
    q = T.logocz('wszystko', 740, 3180, 300, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .32)


# ------------------------------------------------------------------ przenikanie
def przenikanie(a, b, maska, szer=520):
    """Dwa kadry 4K zszyte miękką maską."""
    m = np.clip(maska, 0, 1)[..., None]
    return a * (1 - m) + b * m


def maska_skos(w=W4, h=H4, x0=.45, x1=.72, przech=.06, obr=.12):
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    p = (x / w) + (y / h - .5) * obr
    return T.prog(x0, x0 + przech, p)


@tapeta
def w04_lot_plac():
    """Las z góry przechodzi w plac zrębkowy; na szwie cienka zieleń."""
    a = T.kadr('lot', sk=1.62, cx=2300, cy=900)
    b = T.kadr('plac', sk=1.62, cx=900, cy=1000)
    m = maska_skos(x0=.42, przech=.14, obr=.10)
    ob = przenikanie(a, b, m)
    ob = T.zebatka(ob, 2100, 3050, 1600, kolor=(1, 1, 1), moc=.06, obr=6)
    q = T.logocz('wszystko', 780, 760, 1820, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .42)


@tapeta
def w05_tory_droga():
    """Kłody po zmierzchu u góry, leśna droga u dołu — poziomy szew."""
    a = T.kadr('tory', sk=1.62, cx=1300, cy=1150)
    b = T.kadr('droga', sk=1.62, cx=1290, cy=1200)
    y, x = np.mgrid[0:H4, 0:W4].astype('float32')
    m = T.prog(.38, .70, (y / H4) + (x / W4 - .5) * .06)
    ob = przenikanie(a, b, m)
    ob = T.tasma(ob, 1290, 0, W4, ZIEL, 5, .30)
    q = T.logocz('wszystko', 800, 2960, 1780, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .44)


@tapeta
def w06_noc_dzien():
    """Nocna ładowarka przenika w dzienne żniwa; przejście od dołu, ciepły świt."""
    a = T.kadr('noc', sk=1.68, cx=1200, cy=1200)
    b = T.kadr('zniwa', sk=1.68, cx=1200, cy=1100)
    y, x = np.mgrid[0:H4, 0:W4].astype('float32')
    m = T.prog(.30, .80, (1 - y / H4) * .8 + (x / W4) * .2)
    ob = przenikanie(a, b, m)
    ob = ob + T.gradient((.02, .03, .06), (0, 0, 0), 2.)
    ob = T.zebatka(ob, 2050, 3100, 520, kolor=(1, 1, 1), moc=.08, obr=8)
    q = T.logocz('wszystko', 760, 800, 1800, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .44)


# ------------------------------------------------------------------ blueprint
@tapeta
def w07_blueprint_forwarder():
    """Forwarder jak na rysunku technicznym: rama, wymiary, osie, stempel."""
    ob = T.kadr('forwarder', sk=1.66, cx=1290, cy=1000)
    ob = ob * np.array([.94, .97, 1.04], 'float32')
    ob = T.siatka(ob, 192, (.70, .84, 1.), .16)
    ob = T.siatka(ob, 192, (.88, .95, 1.), .80, ramka=(130, 130, W4 - 130, H4 - 130), gruba=3)
    ob = T.wymiar(ob, 620, 3220, 360, (.92, .97, 1.), .70)
    ob = T.okrag(ob, 1450, 1290, 400, (.92, .97, 1.), .55)
    ob = T.okrag(ob, 1450, 1290, 230, (.92, .97, 1.), .30)
    q = T.logocz('ring', 1150, 3180, 640, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, .09)
    q = T.logocz('wszystko', 800, 780, 1820, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .40)


@tapeta
def w08_blueprint_jcb():
    """Panorama JCB przy kłodach z siatką i łańcuchem wymiarów."""
    ob = T.kadr('jcb-pnie', sk=1.55, cx=2200, cy=760)
    ob = ob * np.array([.97, .98, 1.02], 'float32')
    ob = T.siatka(ob, 200, (.75, .86, 1.), .09)
    ob = T.siatka(ob, 200, (.88, .95, 1.), .45, ramka=(150, 150, W4 - 150, H4 - 150), gruba=3)
    for x in (900, 1700, 2500, 3300):
        ob = T.wymiar(ob, x - 380, x + 380, 300, (.9, .95, 1.), .28)
    ob = T.okrag(ob, 2450, 1250, 520, (.9, .95, 1.), .30)
    q = T.logocz('wszystko', 880, 900, 1700, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .42)


@tapeta
def w09_warsztat():
    """Jasny „warsztat": wycięty rębak na papierze rysunkowym z niebieskimi liniami."""
    ob = T.gradient((.86, .87, .84), (.62, .64, .60), 1.2)
    ob = T.siatka(ob, 120, (.10, .22, .42), .18)
    ob = T.siatka(ob, 120, (.08, .18, .38), .55, ramka=(150, 150, W4 - 150, H4 - 150), gruba=3)
    ob, sk, bb = maszyna(ob, 'rebak', 2500, 1900, 1180, cien=.20, cien_dy=18)
    ob = T.wymiar(ob, 500, 3300, 1760, (.10, .20, .40), .55, 4)
    ob = T.okrag(ob, 1500, 1180, 520, (.10, .20, .40), .30)
    q = T.logocz('wszystko', 780, 3160, 480, kolor=(.05, .071, .045))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .30)


# ------------------------------------------------------------------ wektory
@tapeta
def w10_gwiazdy():
    """Nocny plac i łuki gwiazd wokół bieguna — wektor na zdjęciu."""
    ob = T.kadr('plac', sk=1.62, cx=1250, cy=1000)
    ob = np.clip(ob, 0, 1) ** 1.5 * np.array([.70, .82, 1.06], 'float32') + (.004, .006, .010)
    ob = ob + cv2.GaussianBlur(ob, (0, 0), 60) * .10
    ob = T.gwiazdy(ob, (1500, 700), n=230, dl=1.0, moc=1., rmax=900)
    ob = ob + T.gradient((0, 0, 0), (.10, .055, .020), 2.4)
    q = T.logocz('wszystko', 900, 1920, 900, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .46)


@tapeta
def w11_sloje():
    """Słoje jak odcisk palca lasu, w nich kłody i logo."""
    ob = T.gradient((.10, .062, .034), (.19, .12, .066), 1.)
    ob = T.sloje(ob, 1500, 1080, r0=2600, sk=.0042, moc=1.)
    q = T.kadr('tory', sk=1.5, cx=1290, cy=1150)
    ob = ob * .40 + q * .60
    ob = T.zebatka(ob, 2600, 1900, 1080, kolor=(.05, .035, .02), moc=.18, obr=4)
    q = T.logocz('wszystko', 980, 1920, 960, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    ob = T.tasma(ob, 1900, 0, W4, ZIEL, 6, .45)
    return zakoncz(ob, .44)


@tapeta
def w12_bieznik():
    """Ślad bieżnika w skosie, w nim pas pola z drona i logo."""
    ob = T.kadr('zniwa-dron', sk=1.55, cx=1900, cy=760)
    ob = T.bieznik(ob, (.02, .028, .022), moc=.62, kat=34., skala=300.)
    ob = ob * np.array([.96, 1.02, .96], 'float32')
    ob = T.zebatka(ob, 2300, 2950, 700, kolor=(1, 1, 1), moc=.10, obr=-6)
    ob = T.drobiny(ob, n=700, seed=21, kolor=(.85, .80, .62), moc=.14)
    q = T.logocz('wszystko', 900, 1920, 1080, kolor=(1, 1, 1))
    ob = T.naloz(ob, q, 1.)
    return zakoncz(ob, .46)


# ------------------------------------------------------------------ main
def main():
    from pathlib import Path
    out = Path(__file__).resolve().parent.parent / 'tapety-4k'
    out.mkdir(exist_ok=True)
    T.OUT = out
    wyb = [int(a) for a in sys.argv[1:]] or list(range(1, len(TAPETY) + 1))
    for i in wyb:
        f = TAPETY[i - 1]
        ob = f()
        nazwa = f'tapeta-wuebbe-{i:02d}.jpg'
        p = T.zapisz(np.clip(ob, 0, None), nazwa)
        print(f'{i:02d} {f.__name__:22s} {p.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
