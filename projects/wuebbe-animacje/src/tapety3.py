"""Tapety 4K WÜBBE, seria trzecia — plakaty drukarskie, nie „efekty”.

Jeden język, dwanaście układów: płaska plama koloru, jedno wielkie zdjęcie
przycięte twardym kształtem, duża litera i drobne znaki drukarskie (ramka,
krzyżyki pasowania, pasek kolorów). Wszystko na papierze z ziarnem.

Shape'y: łuk (arch), koło z niedopasowaniem, pas skośny, wykrój liter,
monogram, cztery kadry, tryptyk, sylwetka z twardym cieniem, okładka,
duotone z rastrem, taśma klejąca, podział na pół.

Użycie:  python tapety3.py            # wszystkie
         python tapety3.py 1 4 7      # wybrane numery
"""
import math
import sys

import cv2
import numpy as np

import tapeta as T
from foto import kolorki, litery
from tapeta import ATRAM, GLEB, H4, KREM, SAND, TRAN, W4, ZIEL

TAPETY = []

CYJAN = np.array([.03, .26, .38], 'float32')
ZOLTY = np.array([.93, .66, .07], 'float32')
GRANAT = np.array([.030, .070, .120], 'float32')


def tapeta(f):
    TAPETY.append(f)
    return f


# ------------------------------------------------------------------ podstawy
def fot(naz, sk=1.55, cx=None, cy=None, obr=0.):
    return T.kadr(naz, sk=sk, cx=cx, cy=cy, obr=obr, ton_=kolorki)


def papier(kolor=KREM, seed=1, plamy=.45):
    return T.papier_tlo(kolor, seed=seed, plamy=plamy)


def pudelko(m):
    ys, xs = np.nonzero(m > .5)
    return xs.min(), ys.min(), xs.max(), ys.max()


def alfa_maszyny(naz, min_frac=.12, niebo=False):
    rgb, m = T.wycieta(naz, kolorki, min_frac, niebo)
    x0, y0, x1, y1 = pudelko(m)
    return rgb, m, ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0)


def maszyna(ob, naz, szer, x, y, cien=.42, min_frac=.12, niebo=False, obr=0.):
    rgb, m, (cx, cy, szer_src) = alfa_maszyny(naz, min_frac, niebo)
    sk = szer / max(1., szer_src)
    return T.wklej(ob, rgb, m, sk, x, y, cx, cy, obr=obr, cien=cien,
                   cien_dy=26 * sk, cien_roz=max(18, 26 * sk))


# ------------------------------------------------------------------ kształty
def prost(x0, y0, x1, y1, miekkie=1.2, w=W4, h=H4):
    m = np.zeros((h, w), 'float32')
    cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1., -1)
    return cv2.GaussianBlur(m, (0, 0), miekkie) if miekkie else m


def arch(cx, cy, w_, h_, miekkie=1.4, w=W4, h=H4):
    """Prostokąt z pełnym łukiem u góry — brama/okno."""
    m = np.zeros((h, w), 'float32')
    r = int(w_ / 2)
    y0 = int(cy - h_ / 2)
    cv2.rectangle(m, (int(cx - w_ / 2), y0 + r), (int(cx + w_ / 2), int(cy + h_ / 2)), 1., -1)
    cv2.circle(m, (int(cx), y0 + r), r, 1., -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), miekkie)


def kolo(cx, cy, r, miekkie=1.4, w=W4, h=H4):
    m = np.zeros((h, w), 'float32')
    cv2.circle(m, (int(cx), int(cy)), int(r), 1., -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), miekkie)


def pas_skosny(p0, p1, grubosc, miekkie=1.2, w=W4, h=H4):
    m = np.zeros((h, w), 'float32')
    cv2.line(m, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 1., int(grubosc))
    return cv2.GaussianBlur(m, (0, 0), miekkie) if miekkie else m


def plama(ob, m, kolor, moc=1.):
    A = (m * moc)[..., None]
    return ob * (1 - A) + np.asarray(kolor, 'float32') * A


def wpisz(ob, foto_, m, moc=1., cien=0., cien_roz=26, przes=(-14, 24)):
    """Zdjęcie widoczne przez kształt m, opcjonalnie z cieniem pod kształtem."""
    if cien > 0:
        ob = T.sylwetka(ob, m, (1., 1., 1.), cien=cien, cien_roz=cien_roz, cien_przes=przes)
    A = (m * moc)[..., None]
    return ob * (1 - A) + foto_ * A


# ------------------------------------------------------------------ typografia
def maska_liter(txt, px, odstep=0):
    return litery(txt, px, odstep)


def maska_na_kadrze(txt, px, cx, cy, odstep=0, kotwica='srodek'):
    m = maska_liter(txt, px, odstep)
    q = np.zeros((H4, W4), 'float32')
    x0, y0 = (int(cx - m.shape[1] / 2), int(cy - m.shape[0] / 2)) if kotwica == 'srodek' \
        else (int(cx), int(cy))
    ax0, ay0 = max(0, x0), max(0, y0)
    ax1, ay1 = min(W4, x0 + m.shape[1]), min(H4, y0 + m.shape[0])
    if ax1 > ax0 and ay1 > ay0:
        q[ay0:ay1, ax0:ax1] = m[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
    return q


def tekst(ob, txt, px, x, y, kolor, odstep=0, kotwica='lewo', kat=0., moc=1., w=W4, h=H4):
    """Napis na kadrze: (x, y) to lewy górny róg albo środek, opcjonalnie obrót."""
    m = maska_liter(txt, px, odstep)
    q = np.zeros((h, w), 'float32')
    if abs(kat) > .01:
        mh, mw = m.shape
        d = int(math.hypot(mh, mw)) + 4
        duza = np.zeros((d, d), 'float32')
        duza[(d - mh) // 2:(d - mh) // 2 + mh, (d - mw) // 2:(d - mw) // 2 + mw] = m
        M = cv2.getRotationMatrix2D((d / 2, d / 2), kat, 1.)
        m = cv2.warpAffine(duza, M, (d, d), flags=cv2.INTER_LINEAR)
    mh, mw = m.shape
    if kotwica == 'srodek':
        x0, y0 = int(x - mw / 2), int(y - mh / 2)
    else:
        x0, y0 = int(x), int(y)
    x1, y1 = x0 + mw, y0 + mh
    ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if ax1 > ax0 and ay1 > ay0:
        q[ay0:ay1, ax0:ax1] = m[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
    A = (q * moc)[..., None]
    return ob * (1 - A) + np.asarray(kolor, 'float32') * A


def podpis(ob, txt, px, x, y, kolor, odstep=14, moc=.92):
    return tekst(ob, txt, px, x, y, kolor, odstep, 'lewo', 0., moc)


def prawy(ob, txt, px, x, y, kolor, odstep=14, moc=.92):
    m = maska_liter(txt, px, odstep)
    return tekst(ob, txt, px, x - m.shape[1], y, kolor, odstep, 'lewo', 0., moc)


# ------------------------------------------------------------------ znaki drukarskie
def stopka(ob, kolor=ATRAM, margen=104, moc=.26, moc_win=.24, znacznik=True, pasek=None):
    linia = np.zeros((H4, W4), 'float32')
    cv2.rectangle(linia, (margen, margen), (W4 - margen, H4 - margen), 1., 3, cv2.LINE_AA)
    if znacznik:
        d = 64
        for x in (margen, W4 - margen):
            for y in (margen, H4 - margen):
                cv2.line(linia, (x - d, y), (x + d, y), 1., 3, cv2.LINE_AA)
                cv2.line(linia, (x, y - d), (x, y + d), 1., 3, cv2.LINE_AA)
    ob = ob * (1 - linia[..., None] * moc) + np.asarray(kolor, 'float32') * (linia[..., None] * moc)
    if pasek:
        for i, k in enumerate(pasek):
            x0 = margen + 30 + i * 74
            cv2.rectangle(ob, (x0, H4 - margen - 76), (x0 + 62, H4 - margen - 18),
                          tuple(float(v) for v in k), -1, cv2.LINE_AA)
    return np.clip(ob, 0, 1) * T.winieta4k(moc_win)


def linie_techniczne(ob, x, y0, y1, kolor=ATRAM, n=5, dl=120, gruba=3, moc=.35):
    for i in range(n):
        y = int(y0 + i * (y1 - y0) / max(1, n - 1))
        cv2.line(ob, (int(x), y), (int(x + dl), y), tuple(float(v) for v in kolor), gruba, cv2.LINE_AA)
    return ob


# ------------------------------------------------------------------ 1. łuk
@tapeta
def w01_arch_sennebogen():
    """Zielona płaszczyzna, kremowy łuk z maszyną, „WALD” przycięte krawędzią."""
    ob = papier(ZIEL * .92, seed=1, plamy=.5)
    f = fot('sennebogen', sk=1.62, cx=1620, cy=1330)
    f = T.duotone(f, (.06, .13, .05), (1., .98, .88), 1.05)
    ob = wpisz(ob, f, arch(1560, 1210, 1500, 1880), cien=0.)
    ob = tekst(ob, 'WALD', 760, -60, 980, KREM, odstep=0, kotwica='lewo', moc=1.)
    ob = tekst(ob, 'FORST', 108, 2500, 320, KREM, odstep=26)
    ob = prawy(ob, 'UND LANDSCHAFTSPFLEGE', 52, 3720, 470, KREM, 16, .9)
    ob = T.naloz(ob, T.logocz('wszystko', 500, 3080, 1800, kolor=KREM), 1.)
    return stopka(ob, KREM, moc=.16, moc_win=.26, pasek=[ZIEL, KREM, ATRAM])


# ------------------------------------------------------------------ 2. koło / niedopasowanie
@tapeta
def w02_kolo_harwester():
    """Dwa koła: płaska plama i zdjęcie przesunięte o 60 px — risografia."""
    ob = papier(KREM, seed=2, plamy=.4)
    ob = plama(ob, kolo(1300, 1100, 800), GRANAT)
    f = fot('volvo', sk=1.75, cx=1000, cy=1240)
    f = T.duotone(f, (.010, .030, .010), (.86, .92, .70), 1.25)
    ob = wpisz(ob, f, kolo(1372, 1038, 800))
    ob = T.okrag(ob, 1372, 1038, 800, kolor=GRANAT, moc=.55, gruba=4)
    ob = tekst(ob, 'HOLZ', 420, 3340, 1000, ATRAM, odstep=0, kat=90., kotwica='srodek')
    ob = podpis(ob, 'ERNTE', 70, 2950, 1720, ATRAM, 18, .9)
    ob = T.naloz(ob, T.logocz('wszystko', 460, 900, 1860, kolor=ATRAM), 1.)
    return stopka(ob, ATRAM, moc=.22, moc_win=.22, pasek=[GRANAT, ZIEL, ZOLTY])


# ------------------------------------------------------------------ 3. pas skośny
@tapeta
def w03_pas_jcb():
    """Skośny pas ze zdjęciem JCB między piaskiem a ciemną zielenią."""
    ob = papier(SAND, seed=3, plamy=.5)
    ob = plama(ob, 1 - np.clip(pas_skosny((-200, 2100), (4040, 1200), 1500, 2.), 0, 1), GLEB)
    f = fot('jcb-pole', sk=1.55, cx=1800, cy=800)
    m = pas_skosny((-200, 2100), (4040, 1200), 1500, 2.)
    ob = wpisz(ob, f, m)
    ob = T.naloz(ob, T.logocz('wszystko', 440, 3300, 400, kolor=KREM), 1.)
    ob = tekst(ob, 'ERNTE', 300, 180, 300, KREM, odstep=10)
    ob = prawy(ob, 'JCB · FORST', 62, 3660, 800, KREM, 20, .9)
    return stopka(ob, ATRAM, moc=.18, moc_win=.26)


# ------------------------------------------------------------------ 4. wykrój
@tapeta
def w04_wykroj_forst():
    """„FORST” wypełnione lasem z drona na płaskiej zieleni."""
    f = fot('droga', sk=1.55, cx=1300, cy=1180)
    f = T.duotone(f, (.02, .05, .03), (.88, .94, .74), 1.30)
    ob = papier(ZIEL * .78, seed=4, plamy=.4)
    lit = maska_na_kadrze('FORST', 900, W4 / 2, 1120)[..., None]
    ob = ob * (1 - lit) + f * lit
    ob = podpis(ob, 'FORSTWIRTSCHAFT', 60, 180, 300, KREM, 22, .9)
    ob = prawy(ob, 'HOLZ · PFLEGE', 60, 3660, 300, KREM, 22, .9)
    ob = T.naloz(ob, T.logocz('wszystko', 470, 3170, 1840, kolor=KREM), 1.)
    return stopka(ob, KREM, moc=.14, moc_win=.28)


# ------------------------------------------------------------------ 5. monogram
@tapeta
def w05_monogram_w():
    """Wielkie „W” z kłód na grafitowym tle — znak bez podpisu."""
    f = fot('sennebogen', sk=1.7, cx=1300, cy=1050)
    f = T.duotone(f, (.02, .04, .02), (.86, .90, .70), 1.35)
    ob = papier(ATRAM, seed=5, plamy=.35)
    lit = maska_na_kadrze('W', 1750, 1880, 1150)[..., None]
    ob = ob * (1 - lit) + f * lit
    ob = podpis(ob, 'HOLZ · WALD · PFLEGE', 58, 300, 1830, KREM, 20, .85)
    ob = T.naloz(ob, T.logocz('wszystko', 430, 3230, 1850, kolor=KREM), 1.)
    return stopka(ob, KREM, moc=.12, moc_win=.32)


# ------------------------------------------------------------------ 6. cztery kadry
@tapeta
def w06_cztery_kadry():
    """Ta sama maszyna cztery razy, na czterech płaskich kolorach — studium koloru."""
    tla = [(KREM, 0, 0), (ZIEL, 1, 0), (SAND, 0, 1), (ATRAM, 1, 1)]
    ob = papier(KREM, seed=6, plamy=.25)
    for kolor, kol, rzad in tla:
        m = prost(kol * 1920 + 10, rzad * 1080 + 10, kol * 1920 + 1910, rzad * 1080 + 1070, 1.)
        ob = plama(ob, m, kolor)
    rgb, mc, (cx, cy, szer_src) = alfa_maszyny('sennebogen')
    sk = 1180 / szer_src
    for kolor, kol, rzad in tla:
        ob = T.wklej(ob, np.clip(rgb, 0, 1), mc, sk, kol * 1920 + 960, rzad * 1080 + 620,
                     cx, cy, cien=.0)
    ob = T.naloz(ob, T.logocz('wszystko', 300, 300, 250, kolor=ATRAM), .85)
    ob = podpis(ob, 'VIER DRUCKE', 46, 1560, 940, KREM, 14, .85)
    return stopka(ob, ATRAM, margen=70, moc=.20, moc_win=.20)


# ------------------------------------------------------------------ 7. tryptyk
@tapeta
def w07_tryptyk():
    """Trzy pionowe pasy zdjęcia lasu na kremie, z zieloną stopką."""
    ob = papier(KREM, seed=7, plamy=.4)
    zdjecia = [('pnie', 1.75, 1400, 800), ('droga', 1.55, 1400, 1150), ('sennebogen', 1.75, 1250, 1050)]
    for i, (x0, szer) in enumerate([(500, 640), (1240, 640), (1980, 640)]):
        naz, sk, cx, cy = zdjecia[i]
        f = fot(naz, sk=sk, cx=cx, cy=cy)
        f = np.clip(f * 1.05, 0, 1)
        ob = wpisz(ob, f, prost(x0, 240, x0 + szer, 1920, 1.), cien=.22, cien_roz=22)
    ob = plama(ob, prost(0, 1920, W4, H4, 1.), ZIEL * .85)
    ob = tekst(ob, 'PFLEGE', 120, 150, 1930, KREM, odstep=18)
    ob = T.naloz(ob, T.logocz('wszystko', 430, 3200, 1830, kolor=KREM), 1.)
    return stopka(ob, ATRAM, moc=.18, moc_win=.22)


# ------------------------------------------------------------------ 8. sylwetka + cień
@tapeta
def w08_sylwetka_cien():
    """Maszyna przycięta kadrem, twardy cień o 70 px — sitodruk bez rastra."""
    ob = papier(ZIEL * .92, seed=8, plamy=.45)
    rgb, m, (cx, cy, szer_src) = alfa_maszyny('sennebogen')
    sk = 3000 / szer_src
    A = T.alfa_na_kadrze(m, sk, 1980, 1240, cx, cy)
    ob = T.sylwetka(ob, np.roll(np.roll(A, 26, 0), 34, 1), ZIEL * .45, cien=.0)
    ob = T.wklej(ob, np.clip(rgb, 0, 1), m, sk, 1980, 1240, cx, cy, cien=.0)
    ob = tekst(ob, 'ERNTE', 230, 300, 330, ATRAM, odstep=8)
    ob = podpis(ob, 'SENNEBOGEN · HOLZERNTE', 58, 300, 720, ATRAM, 18, .85)
    ob = T.naloz(ob, T.logocz('wszystko', 470, 3180, 1840, kolor=KREM), 1.)
    return stopka(ob, ATRAM, moc=.16, moc_win=.24)


# ------------------------------------------------------------------ 9. okładka
@tapeta
def w09_okladka_zniwa():
    """Zdjęcie żniw w górze, kremowy blok z tytułem w dole — okładka."""
    f = fot('zniwa', sk=1.62, cx=1250, cy=1000)
    ob = papier(KREM, seed=9, plamy=.3)
    ob = wpisz(ob, f, prost(0, 0, W4, 1350, 1.))
    ob = tekst(ob, 'ERNTE', 620, 210, 1400, ATRAM, odstep=0)
    ob = podpis(ob, 'BIOMASSE · HOLZ · LANDSCHAFT', 64, 300, 1940, ATRAM, 20, .9)
    ob = T.naloz(ob, T.logocz('wszystko', 520, 3080, 1720, kolor=ATRAM), 1.)
    ob = T.tasma(ob, 1360, 160, 3680, ZIEL * .9, 6, .9)
    return stopka(ob, ATRAM, moc=.18, moc_win=.20)


# ------------------------------------------------------------------ 10. duotone + raster
@tapeta
def w10_duotone_raster():
    """Nocna maszyna w dwubarwie z rastrem — plakat z nocnej zmiany."""
    f = fot('noc', sk=1.62, cx=1300, cy=1150)
    f = T.duotone(f, (.010, .020, .035), (.92, .86, .60), 1.35, .95)
    ob = T.rastr(f, cell=26, moc=.16, kolor=(.03, .05, .07), kat=32.)
    ob = ob * .96 + papier(KREM, seed=10) * .04
    ob = tekst(ob, 'NACHT', 300, 200, 1560, KREM, odstep=0)
    ob = T.naloz(ob, T.logocz('wszystko', 470, 3160, 340, kolor=KREM), 1.)
    return stopka(ob, KREM, moc=.14, moc_win=.34, pasek=[ZOLTY, GRANAT, KREM])


# ------------------------------------------------------------------ 11. taśma
@tapeta
def w11_tasma():
    """Zdjęcie przyklejone taśmą do papieru — trzy pasy, lekkie cienie."""
    ob = papier(SAND * .92, seed=11, plamy=.4)
    f = fot('plac', sk=1.55, cx=1000, cy=1080)
    f = np.clip(f * 1.06, 0, 1)
    ob = wpisz(ob, f, prost(420, 300, 3420, 1800, 1.), cien=.26, cien_roz=26)
    ob = pap(ob, (600, 300), (1180, 300), 108, -7.)
    ob = pap(ob, (2750, 1790), (3330, 1790), 108, 5.)
    ob = pap(ob, (1900, 290), (2480, 290), 96, 3.)
    ob = T.naloz(ob, T.logocz('wszystko', 460, 900, 1880, kolor=ATRAM), 1.)
    ob = prawy(ob, 'PLAC · ZREBOWY', 60, 3400, 1880, ATRAM, 18, .85)
    return stopka(ob, ATRAM, moc=.18, moc_win=.22)


def pap(ob, p0, p1, gr, kat):
    """Kawałek taśmy klejącej: kremowy, lekko przeświecający pas z brzegiem."""
    m = np.zeros((H4, W4), 'float32')
    cx, cy = (p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2
    dl = int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    M = cv2.getRotationMatrix2D((cx, cy), kat, 1.)
    r = np.zeros((H4, W4), 'float32')
    cv2.rectangle(r, (cx - dl // 2, cy - gr // 2), (cx + dl // 2, cy + gr // 2), 1., -1)
    r = cv2.warpAffine(r, M, (W4, H4), flags=cv2.INTER_LINEAR)
    r = cv2.GaussianBlur(r, (0, 0), 1.2)
    ob = T.sylwetka(ob, r, KREM, cien=.20, cien_roz=14, cien_przes=(4, 8))
    ob = ob * (1 - r[..., None] * .78) + (KREM * 1.06) * r[..., None] * .78
    # ząbki na końcach
    for s in (-1, 1):
        for i in range(7):
            yy = cy - gr // 2 + i * gr // 7
            xx = cx + s * dl // 2
            cv2.line(ob, (xx, yy), (xx, yy + gr // 12), (0.75, 0.72, 0.62), 2, cv2.LINE_AA)
    return ob


# ------------------------------------------------------------------ 12. podział
@tapeta
def w12_podzial():
    """Kadr na pół: atrament z literą, obok forwarder w duotonie."""
    f = fot('forwarder', sk=1.68, cx=1250, cy=1000)
    f = T.duotone(f, (.015, .045, .02), (.80, .88, .60), 1.25)
    ob = papier(ATRAM, seed=12, plamy=.25)
    ob = wpisz(ob, f, prost(1830, 0, W4, H4, 1.))
    ob = tekst(ob, 'F', 1500, 640, 1080, ZIEL * 1.1, odstep=0, kotwica='srodek')
    ob = podpis(ob, 'FORST', 130, 300, 300, KREM, 26)
    ob = podpis(ob, 'HOLZBRINGUNG', 56, 300, 1620, KREM, 18, .8)
    ob = T.naloz(ob, T.logocz('wszystko', 460, 300, 1820, kolor=KREM), 1.)
    ob = plama(ob, prost(1820, 0, 1844, H4, 1.), ZIEL * .95)
    return stopka(ob, KREM, moc=.12, moc_win=.26)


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
