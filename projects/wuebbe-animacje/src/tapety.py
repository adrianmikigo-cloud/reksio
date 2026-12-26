"""Tapety 4K WÜBBE, wersja druga — mocniejsza grafika:

* **papier** — maszyna jako wycinanka z kilku warstw papieru, każda z własnym cieniem,
* **okno** — zdjęcie widoczne tylko w kształcie zębatki albo piły, reszta to papier,
* **druk** — zdjęcie w dwóch kolorach z rastrem, znacznikami cięcia i paskiem kolorów,
* **rysunek** — kontur z fotografii jak rysunek techniczny i „naklejka” z maszyny,
* **splot** — dwa zdjęcia zszyte szwem w kształcie zębów piły.

Użycie:  python tapety.py            # wszystkie
         python tapety.py 1 4 7      # wybrane numery
"""
import math
import sys

import cv2
import numpy as np

import tapeta as T
from foto import kolorki, litery
from tapeta import ATRAM, GLEB, H4, KREM, SAND, TRAN, W4, ZIEL

TAPETY = []


def tapeta(f):
    TAPETY.append(f)
    return f


def pudelko(m):
    ys, xs = np.nonzero(m > .5)
    return xs.min(), ys.min(), xs.max(), ys.max()


def alfa_maszyny(naz, min_frac=.12, niebo=False):
    rgb, m = T.wycieta(naz, kolorki, min_frac, niebo)
    x0, y0, x1, y1 = pudelko(m)
    return rgb, m, ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0)


def kolo_alfa(cx, cy, r, w=W4, h=H4, miekkie=1.6):
    """Maska koła (do słońca/tarczy z papieru)."""
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot(x - cx, y - cy)
    return np.clip((r - d) / miekkie, 0, 1)


def tarcza_pily(cx, cy, r, zebow=22, wys=.15, miekkie=1.4, w=W4, h=H4):
    """Tarcza w kształcie brzeszczotu — słońce/tarcza wycięta z papieru."""
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot(x - cx, y - cy)
    a = np.arctan2(y - cy, x - cx) / math.tau
    rr = r * (1 + wys * (((a * zebow) % 1) * 2 - 1))
    return np.clip((rr - d) / miekkie, 0, 1)


def oprawa(ob, kolor=KREM, podpis=None, prawy=None, margen=112, moc_win=.32,
           moc_linii=.26, ziarno=.014):
    """Ziarno, cienka linia ramy i podpisy — plansza gotowa do druku."""
    r = np.random.default_rng(19)
    sz = r.normal(0, 1, (H4, W4)).astype('float32')
    ob = ob * (1 + sz[..., None] * ziarno)
    linia = np.zeros((H4, W4), 'float32')
    cv2.rectangle(linia, (margen, margen), (W4 - margen, H4 - margen), 1., 3, cv2.LINE_AA)
    ob = ob * (1 - linia[..., None] * moc_linii) + np.asarray(kolor, 'float32') * (linia[..., None] * moc_linii)
    q = margen + 64
    for txt, x in ((podpis, q), (prawy, W4 - q)):
        if not txt:
            continue
        m = litery(txt, 54, 13)
        cx = x + m.shape[1] / 2 if txt is podpis else x - m.shape[1] / 2
        ob = T.naloz(ob, T.wstaw(m, cx, H4 - q - m.shape[0] / 2, kolor, W4, H4), .88)
    return np.clip(ob, 0, 1) * T.winieta4k(moc_win)


def zakoncz(ob, moc_win=.34):
    return ob * T.winieta4k(moc_win)


def maszyna(ob, naz, szer, x, y, cien=.40, min_frac=.12, niebo=False, obr=0.):
    """Wstawia wyciętą maszynę (bez warstw papieru)."""
    rgb, m, (cx, cy, szer_src) = alfa_maszyny(naz, min_frac, niebo)
    sk = szer / max(1., szer_src)
    return T.wklej(ob, rgb, m, sk, x, y, cx, cy, obr=obr, cien=cien,
                   cien_dy=24 * sk, cien_roz=max(16, 24 * sk))


def wycinanka(ob, naz, szer, x, y, warstwy, min_frac=.12, niebo=False, obr=0.):
    """Maszyna jako wycinanka: pod nią kolejne warstwy papieru z cieniami.

    warstwy: lista (kolor, dx, dy, skala, moc_cenia)
    """
    rgb, m, (cx, cy, szer_src) = alfa_maszyny(naz, min_frac, niebo)
    sk = szer / max(1., szer_src)
    for kolor, dx, dy, skala, cien in warstwy:
        Ak = T.alfa_na_kadrze(m, sk, x, y, cx, cy, skala=skala, dx=dx, dy=dy, obr=obr)
        ob = T.sylwetka(ob, Ak, kolor, cien=cien, cien_roz=34,
                        cien_przes=(dx * .5 + 10, dy * .5 + 30))
    return T.wklej(ob, rgb, m, sk, x, y, cx, cy, obr=obr, cien=0.)


def fotografia(naz, sk=1.6, cx=None, cy=None, obr=0., ton_=kolorki, duot=None, ostrosc=True):
    a = T.kadr(naz, sk=sk, cx=cx, cy=cy, obr=obr, ton_=ton_, ostrosc=ostrosc)
    if duot:
        a = T.duotone(a, duot[0], duot[1], duot[2] if len(duot) > 2 else 1.15)
    return a


def logo(ob, szer, x, y, kolor=(1, 1, 1), moc=1.):
    return T.naloz(ob, T.logocz('wszystko', szer, x, y, kolor=kolor), moc)


# ------------------------------------------------------------------ papier
def krajobraz(ob, poziom, warstwy, seed=3):
    """Papierowy pejzaż: od tyłu las, wzgórza, pas gruntu — każda warstwa z cieniem.

    warstwy: lista (maska, kolor, cien)
    """
    for maska, kolor, cien in warstwy:
        ob = T.sylwetka(ob, maska, kolor, cien=cien, cien_roz=30, cien_przes=(6, 26))
    return ob


def grunt(ob, naz, maska, sk=1.5, duot=None, moc=.92):
    """Pas terenu wycięty z papieru, ale wypełniony zdjęciem (duotone)."""
    ph = fotografia(naz, sk=sk, duot=duot)
    M = (maska * moc)[..., None]
    return ob * (1 - M) + ph * M


@tapeta
def w01_papier_sennebogen():
    """Kremowy papier: las, dwa wzgórza, słońce za drzewami, maszyna jako wycinanka."""
    ob = T.papier_tlo(KREM, seed=1, plamy=.55)
    ob = T.sylwetka(ob, tarcza_pily(3020, 500, 330, 24, .13), ZIEL * .78, cien=.22,
                    cien_roz=40, cien_przes=(14, 30))
    ob = T.sylwetka(ob, T.niebo_las(1010, 150, 330, 150, seed=31), ZIEL * .38, cien=0.)
    ob = T.sylwetka(ob, T.niebo_las(1150, 110, 250, 108, seed=32), ZIEL * .55, cien=.14)
    ob = T.sylwetka(ob, T.wzgorze(1330, 130, 2600, 1.2), ZIEL * .72, cien=.16)
    ob = T.sylwetka(ob, T.wzgorze(1470, 80, 3200, 3.4), ZIEL * .48, cien=0.)
    ob = wycinanka(ob, 'sennebogen', 2000, 1600, 1270,
                   [(ZIEL * .62, 54, 74, 1., .22), (ZIEL * .82, 26, 38, 1., .24)])
    ob = logo(ob, 860, 3080, 1840, KREM)
    return oprawa(ob, ATRAM, moc_win=.26, moc_linii=.20)


@tapeta
def w02_papier_harwester():
    """Głęboka zieleń: kremowy las w tle, maszyna z kremową i zieloną warstwą pod spodem."""
    ob = T.papier_tlo(GLEB, seed=2, plamy=.45)
    ob = T.sylwetka(ob, tarcza_pily(800, 480, 300, 22, .13), KREM * .30, cien=.24,
                    cien_roz=46, cien_przes=(14, 30))
    ob = T.sylwetka(ob, T.niebo_las(1040, 150, 320, 165, seed=37), KREM * .20, cien=0.)
    ob = T.sylwetka(ob, T.niebo_las(1180, 110, 240, 120, seed=38), KREM * .13, cien=.12)
    ob = T.sylwetka(ob, T.wzgorze(1360, 120, 2400, 2.1), KREM * .09, cien=.14)
    ob = T.sylwetka(ob, T.wzgorze(1520, 70, 2900, .6), GLEB * 2.0, cien=0.)
    ob = wycinanka(ob, 'volvo', 1320, 2160, 1100,
                   [(KREM * .85, 52, 70, 1., .20), (ZIEL * .60, 24, 36, 1., .22)])
    ob = logo(ob, 840, 820, 1810, KREM)
    return oprawa(ob, KREM, moc_win=.38, moc_linii=.20)


@tapeta
def w03_papier_jcb():
    """Piaskowy papier, ciemnozielony las, traktor z przyczepą i ładowarka."""
    ob = T.papier_tlo(SAND, seed=3, plamy=.5)
    ob = T.sylwetka(ob, tarcza_pily(900, 470, 300, 22, .13), GLEB * 1.5, cien=.18,
                    cien_roz=38, cien_przes=(12, 26))
    ob = T.sylwetka(ob, T.niebo_las(1000, 140, 300, 145, seed=13), GLEB * 2.2, cien=0.)
    ob = T.sylwetka(ob, T.niebo_las(1140, 100, 230, 105, seed=14), ZIEL * .40, cien=.12)
    ob = T.sylwetka(ob, T.wzgorze(1320, 120, 2200, 2.6), ZIEL * .55, cien=.14)
    ob = T.sylwetka(ob, T.wzgorze(1460, 70, 3000, 5.0), ZIEL * .34, cien=0.)
    ob = wycinanka(ob, 'jcb-pole', 2320, 1900, 1300,
                   [(ZIEL * .55, 52, 70, 1., .20), (ZIEL * .75, 24, 34, 1., .22)])
    ob = logo(ob, 820, 3080, 1860, KREM)
    return oprawa(ob, ATRAM, moc_win=.26, moc_linii=.20)


# ------------------------------------------------------------------ okno
@tapeta
def w04_okno_zebatka_plac():
    """Plac zrębkowy widoczny w kształcie zębatki z logo, na zielonym papierze."""
    ob = T.papier_tlo(ZIEL * .62, seed=4, plamy=.6)
    foto = fotografia('plac', sk=1.62, cx=1020, cy=1120)
    ob = T.okno(ob, foto, 'znak', 3700, 2720, 1120, obr=-7, cien_wew=.40, roz=24,
                kolor_ramy=(1., 1., .92), pelne=True)
    ob = logo(ob, 900, 900, 1080, KREM)
    return oprawa(ob, KREM, moc_win=.34)


@tapeta
def w05_okno_znak_klody():
    """Kłody po zmierzchu w kształcie znaku firmy, na kremowym papierze."""
    ob = T.papier_tlo(KREM, seed=5, plamy=.5)
    foto = fotografia('tory', sk=1.72, cx=1290, cy=1120)
    ob = T.okno(ob, foto, 'znak', 3700, 1120, 1110, obr=9, cien_wew=.32, roz=22,
                kolor_ramy=ZIEL * .85, pelne=True)
    ob = logo(ob, 900, 2960, 1090, ATRAM)
    return oprawa(ob, ATRAM, moc_win=.30)


@tapeta
def w06_okno_znak_noc():
    """Nocna ładowarka w znaku firmy, tonacja atramentu, na grafitowym papierze."""
    ob = T.papier_tlo(ATRAM, seed=6, plamy=.55)
    foto = fotografia('noc', sk=1.60, cx=1120, cy=1200)
    ob = T.okno(ob, foto, 'znak', 3450, 1920, 1180, obr=5, cien_wew=.45, roz=26,
                kolor_ramy=(.55, .85, .80), pelne=True)
    ob = ob + T.blask4k(1920, 1180, 1500, (.5, .9, .85), .05)
    ob = logo(ob, 780, 640, 420, KREM)
    return oprawa(ob, KREM, moc_win=.42)


# ------------------------------------------------------------------ druk
@tapeta
def w07_druk_las():
    """Las w dwóch kolorach, raster, znaczniki cięcia — jak arkusz z drukarni."""
    foto = fotografia('lot', sk=1.62, cx=2300, cy=900, duot=((.008, .030, .016), (.93, .91, .80), 1.30))
    ob = T.rastr(foto, cell=20, moc=.30, kolor=(.02, .06, .03), kat=34.)
    ob = ob * .96 + T.papier_tlo(KREM * .9, seed=7, plamy=.4) * .04
    ob = T.znaczniki(ob, kolor=ATRAM, margen=110, dl=120, gruba=5)
    ob = logo(ob, 700, 3060, 1900, KREM)
    return oprawa(ob, KREM, moc_win=.24, moc_linii=.16)


@tapeta
def w08_druk_harwester():
    """Harwester jak odbitka dwubarwna: atrament i krem, raster w skosie."""
    foto = fotografia('volvo', sk=1.7, cx=1050, cy=1250, duot=((.02, .05, .10), (.90, .90, .84), 1.35))
    ob = T.rastr(foto, cell=18, moc=.28, kolor=(.03, .06, .12), kat=52.)
    ob = T.znaczniki(ob, kolor=(.06, .08, .12), margen=110, dl=120, gruba=5)
    ob = logo(ob, 720, 3080, 1900, KREM)
    return oprawa(ob, KREM, moc_win=.24, moc_linii=.16)


@tapeta
def w09_druk_zniwa():
    """Żniwa w ciepłej dwubarwnej odbitce, raster drobniejszy, pasek kolorów."""
    foto = fotografia('zniwa', sk=1.62, cx=1250, cy=1080, duot=((.03, .05, .02), (.96, .90, .74), 1.28))
    ob = T.rastr(foto, cell=16, moc=.26, kolor=(.05, .07, .02), kat=28.)
    ob = T.znaczniki(ob, kolor=ATRAM, margen=110, dl=120, gruba=5)
    ob = logo(ob, 660, 900, 1890, KREM)
    return oprawa(ob, KREM, moc_win=.24, moc_linii=.16)


# ------------------------------------------------------------------ rysunek
@tapeta
def w10_rysunek_blueprint():
    """Forwarder jako rysunek: kontur z fotografii + okno z prawdziwym zdjęciem."""
    foto = fotografia('forwarder', sk=1.62, cx=1290, cy=1000)
    ob = T.papier_tlo(TRAN, seed=10, plamy=.5)
    kontur = T.krawedzie(foto, (0.55, 0.95, 1.), .75, (30, 90))
    ob = ob + kontur * .55
    ob = T.siatka(ob, 192, (.55, .80, 1.), .12)
    ob = T.okno(ob, foto, 'znak', 1560, 2780, 1010, obr=-4, cien_wew=.35, roz=22,
                kolor_ramy=(.62, .88, 1.), pelne=True)
    ob = T.siatka(ob, 192, (.70, .88, 1.), .40, ramka=(120, 120, W4 - 120, H4 - 120), gruba=3)
    ob = logo(ob, 620, 760, 1860, (1, 1, 1))
    return zakoncz(ob, .40)


@tapeta
def w11_naklejka():
    """Maszyna jak naklejka: biała obwódka, płaski kolor, krawędzie z fotografii."""
    ob = T.papier_tlo(KREM, seed=11, plamy=.45)
    rgb, m, (cx, cy, szer_src) = alfa_maszyny('sennebogen')
    sk = 2000 / szer_src
    x, y = 1900, 1200
    A = T.alfa_na_kadrze(m, sk, x, y, cx, cy)
    Ab = cv2.dilate(A, np.ones((26, 26), 'uint8'))
    ob = T.sylwetka(ob, Ab, (1., 1., 1.), cien=.34, cien_roz=34, cien_przes=(16, 34))
    ob = T.sylwetka(ob, A, ZIEL * .70, cien=0.)
    # wnętrze: zdjęcie przyciemnione do płaskich plam + kontur
    wew = T.wklej(ob, rgb * .55 + ZIEL * .18 * .45, m, sk, x, y, cx, cy, cien=0.)
    ob = ob * (1 - (A * .55)[..., None]) + wew * (A * .55)[..., None]
    ob = logo(ob, 660, 3080, 1880, ATRAM)
    return oprawa(ob, ATRAM, moc_win=.26, moc_linii=.18)


# ------------------------------------------------------------------ splot
@tapeta
def w12_splot_pila():
    """Dwa zdjęcia zszyte szwem w kształcie zębów piły; po jednej stronie kolor."""
    a = fotografia('lot', sk=1.62, cx=2300, cy=900)
    b = fotografia('droga', sk=1.55, cx=1400, cy=1200)
    b = T.duotone(b, (.02, .04, .02), (.92, .90, .80), 1.25)
    m = T.maska_pila(W4, H4, 2380, amp=95, okres=210)
    ob = b * m[..., None] + a * (1 - m[..., None])
    szew = np.clip(1 - np.abs(cv2.GaussianBlur(m, (0, 0), 1.2) - .5) * 8, 0, 1)
    ob = ob * (1 - szew[..., None] * .35) + ZIEL * szew[..., None] * .35
    ob = T.zebatka(ob, 1900, 3060, 1650, kolor=(1, 1, 1), moc=.05, obr=8)
    ob = logo(ob, 700, 800, 1860, (1, 1, 1))
    return oprawa(ob, (1, 1, 1), moc_win=.32, moc_linii=.14)


# ------------------------------------------------------------------ main
def main():
    from pathlib import Path
    out = Path(__file__).resolve().parent.parent / 'tapety-4k'
    out.mkdir(exist_ok=True)
    T.OUT = out
    wyb = [int(a) for a in sys.argv[1:]] or list(range(1, len(TAPETY) + 1))
    for i in wyb:
        f = TAPETY[i - 1]
        p = T.zapisz(np.clip(f(), 0, None), f'tapeta-wuebbe-{i:02d}.jpg')
        print(f'{i:02d} {f.__name__:24s} {p.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
