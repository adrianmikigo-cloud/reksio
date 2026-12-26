"""Tapety 4K WÜBBE, seria czwarta — kolejne mechaniki plakatu.

Dwanaście pomysłów, każdy inny od poprzednich serii:

* **joiner** — dziewięć kadrów jednej maszyny w różnych powiększeniach,
* **cień** — maszyna jako cień, z literami wyciętymi w środku,
* **odbitka** — duże zdjęcie i jego mała kopia w ramce, jak odbitka stykowa,
* **panorama** — cztery pasy sklejone w panoramę z widocznymi szwami,
* **kolaż** — tylko plamy papieru i wycięta maszyna,
* **negatyw** — pół kadru w zielonym negatywie, pół w pozytywie,
* **numer** — wielka cyfra serii i małe zdjęcie w ramce,
* **linia** — maszyna rysowana jedną grubą kreską z konturu,
* **fotogram** — biała sylwetka na ciemnym papierze,
* **klatki** — pięć klatek jednej maszyny, każda bledsza,
* **margines** — małe zdjęcie w morzu kremu,
* **paleta** — kolory wyciągnięte ze zdjęcia jako paski.

Użycie:  python tapety4.py            # wszystkie
         python tapety4.py 1 4 7      # wybrane numery
"""
import math
import sys

import cv2
import numpy as np

import tapeta as T
import tapety3 as P
from foto import kolorki
from tapeta import ATRAM, GLEB, H4, KREM, SAND, TRAN, W4, ZIEL

TAPETY = []
ZOLTY = np.array([.93, .66, .07], 'float32')
GRANAT = np.array([.030, .070, .120], 'float32')


def tapeta(f):
    TAPETY.append(f)
    return f



def maska_tekstu(txt, px, odstep=0, przerwa=None):
    """Maska napisu ze spacjami: `foto.litery` gubi znak spacji, więc składamy słowa."""
    przerwa = px * .30 if przerwa is None else przerwa
    slowa = [w for w in txt.split(' ') if w]
    if len(slowa) == 1:
        return P.maska_liter(slowa[0], px, odstep)
    maski = [P.maska_liter(w, px, odstep) for w in slowa]
    h = max(m.shape[0] for m in maski)
    w = sum(m.shape[1] for m in maski) + int(przerwa * (len(maski) - 1))
    out = np.zeros((h, w), 'float32')
    x = 0
    for m in maski:
        out[h - m.shape[0]:, x:x + m.shape[1]] = m
        x += m.shape[1] + int(przerwa)
    return out


def maska_na_kadrze(txt, px, cx=W4 / 2, cy=H4 / 2, odstep=0, kotwica='srodek'):
    m = maska_tekstu(txt, px, odstep)
    q = np.zeros((H4, W4), 'float32')
    x0, y0 = (int(cx - m.shape[1] / 2), int(cy - m.shape[0] / 2)) if kotwica == 'srodek' \
        else (int(cx), int(cy))
    ax0, ay0 = max(0, x0), max(0, y0)
    ax1, ay1 = min(W4, x0 + m.shape[1]), min(H4, y0 + m.shape[0])
    if ax1 > ax0 and ay1 > ay0:
        q[ay0:ay1, ax0:ax1] = m[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
    return q


def tekst(ob, txt, px, x, y, kolor, odstep=0, kotwica='lewo', moc=1.):
    m = maska_tekstu(txt, px, odstep)
    cx = x if kotwica == 'lewo' else x - m.shape[1] / 2
    q = maska_na_kadrze(txt, px, cx + m.shape[1] / 2, y + m.shape[0] / 2, odstep)
    A = (q * moc)[..., None]
    return ob * (1 - A) + np.asarray(kolor, 'float32') * A


def podpis(ob, txt, px, x, y, kolor, odstep=14, moc=.92):
    return tekst(ob, txt, px, x, y, kolor, odstep, 'lewo', moc)


def kadr_t(naz, sk, cx, cy, w, h, obr=0.):
    return T.kadr(naz, sk=sk, cx=cx, cy=cy, obr=obr, ton_=kolorki, w=w, h=h)


def wklej_plytko(ob, frag, x, y):
    """Prostokątny fragment wklejony 1:1 (bez skalowania)."""
    h, w = frag.shape[:2]
    ob[y:y + h, x:x + w] = frag
    return ob


def odbitka(ob, frag, cx, cy, kat=0., ramka=KREM, gr=16, cien=.34):
    """Zdjęcie w kremowej ramce, obrócone, z cieniem — jak odbitka na stole."""
    h, w = frag.shape[:2]
    ph, pw = h + 2 * gr, w + 2 * gr
    patch = np.ones((ph, pw, 3), 'float32') * np.asarray(ramka, 'float32')
    patch[gr:gr + h, gr:gr + w] = frag
    d = int(math.hypot(ph, pw)) + 8
    duzy = np.ones((d, d, 3), 'float32') * np.asarray(KREM, 'float32')
    y0, x0 = (d - ph) // 2, (d - pw) // 2
    duzy[y0:y0 + ph, x0:x0 + pw] = patch
    M = cv2.getRotationMatrix2D((d / 2, d / 2), kat, 1.)
    obr_ = cv2.warpAffine(duzy, M, (d, d), flags=cv2.INTER_LANCZOS4)
    alfa = cv2.warpAffine(np.pad(np.ones((ph, pw), 'float32'), ((y0, d - y0 - ph), (x0, d - x0 - pw))),
                          M, (d, d), flags=cv2.INTER_LINEAR)
    alfa = cv2.GaussianBlur(alfa, (0, 0), 1.2)
    xs, ys = int(cx - d / 2), int(cy - d / 2)
    ob = T.wklej(ob, obr_, alfa, 1., cx, cy, d / 2, d / 2, cien=cien,
                 cien_dy=18, cien_roz=24)
    return ob


# ------------------------------------------------------------------ 1. joiner
@tapeta
def w01_joiner():
    """Dziewięć kadrów jednej maszyny w różnych powiększeniach — kolaż fotograficzny."""
    ob = P.papier(KREM, seed=1, plamy=.25)
    r = np.random.default_rng(1)
    gw, gh, g = 1262, 636, 14
    for rzad in range(3):
        for kol in range(3):
            i = rzad * 3 + kol
            sk = [.34, 2.60, .55, 1.95, .42, .75, 1.30, 3.10, .60][i]
            cx = 1250 + int(r.uniform(-300, 300))
            cy = 1050 + int(r.uniform(-280, 280))
            frag = kadr_t('sennebogen', sk, cx, cy, gw, gh)
            if i % 3 == 1:
                frag = T.duotone(frag, (.02, .05, .03), ZIEL * 1.05, 1.2)
            ob = wklej_plytko(ob, frag, g + kol * (gw + g), g + rzad * (gh + g))
    ob = tekst(ob, 'NEUN BLICKE', 54, 160, 2035, ATRAM, 20, moc=.85)
    ob = T.naloz(ob, T.logocz('wszystko', 280, 3480, 2065, kolor=ATRAM), .9)
    return P.stopka(ob, ATRAM, margen=64, moc=.18, moc_win=.18, znacznik=True)


# ------------------------------------------------------------------ 2. cień
@tapeta
def w02_cien_litery():
    """Litery rzucają długi cień na papier — światło przechodzi przez wykrój."""
    ob = P.papier(KREM, seed=2, plamy=.4)
    lit = maska_na_kadrze('HOLZ', 620, 1620, 820)
    cien = np.zeros_like(lit)
    n = 44
    for i in range(1, n + 1):
        waga = (1 - i / n) ** 1.6
        cien = np.maximum(cien, np.roll(np.roll(lit, i * 4, 0), i * 7, 1) * waga)
    cien = cv2.GaussianBlur(cien, (0, 0), 9)
    ob = P.plama(ob, cien, ATRAM, moc=.52)
    ob = P.plama(ob, lit, KREM, moc=1.)
    ob = P.maszyna(ob, 'sennebogen', 1150, 3040, 1650, cien=.30)
    ob = podpis(ob, 'SCHATTEN · FORST', 56, 300, 300, ATRAM, 18, .8)
    ob = T.naloz(ob, T.logocz('wszystko', 380, 2900, 330, kolor=ATRAM), 1.)
    return P.stopka(ob, ATRAM, moc=.20, moc_win=.26)


# ------------------------------------------------------------------ 3. odbitka
@tapeta
def w03_odbitka():
    """Duże zdjęcie drogi i jego mała odbitka w kremowej ramce na wierzchu."""
    f = P.fot('droga', sk=1.55, cx=1400, cy=1150)
    ob = T.duotone(f, (.05, .11, .04), (.95, .95, .80), 1.10)
    ob = ob * .97 + P.papier(KREM, seed=3) * .03
    frag = kadr_t('droga', .85, 1450, 1200, 1160, 650)
    ob = odbitka(ob, frag, 2700, 1360, kat=-2.4, ramka=KREM, gr=18, cien=.40)
    ob = podpis(ob, 'KONTAKT 1:1', 52, 300, 330, KREM, 18, .9)
    ob = T.naloz(ob, T.logocz('wszystko', 380, 3300, 330, kolor=KREM), 1.)
    return P.stopka(ob, KREM, moc=.16, moc_win=.28)


# ------------------------------------------------------------------ 4. panorama
@tapeta
def w04_panorama():
    """Cztery pionowe pasy z jednego zdjęcia, sklejone w szeroką panoramę."""
    ob = P.papier(KREM, seed=4, plamy=.3)
    g = 10
    szer = (W4 - 5 * g) // 4
    y0, y1 = 120, 1980
    for i in range(4):
        cx = 520 + i * 797
        frag = kadr_t('lot', 1.18, cx, 830, szer, y1 - y0)
        frag = np.clip(frag * 1.04, 0, 1)
        ob = wklej_plytko(ob, frag, g + i * (szer + g), y0)
        if i:
            x = g + i * (szer + g)
            cv2.line(ob, (x - 5, y0), (x - 5, y1), (0.10, 0.11, 0.10), 3)
            for y in range(y0 + 12, y1, 44):
                cv2.line(ob, (x - 16, y), (x + 10, y), (0.96, 0.94, 0.84), 4, cv2.LINE_AA)
    ob = podpis(ob, 'PANORAMA · 4 BAHNEN', 54, 150, 2010, ATRAM, 18, .9)
    ob = T.naloz(ob, T.logocz('wszystko', 300, 3260, 2020, kolor=ATRAM), 1.)
    return P.stopka(ob, ATRAM, moc=.18, moc_win=.22)


# ------------------------------------------------------------------ 5. kolaż
@tapeta
def w05_kolaz_papier():
    """Same plamy papieru: koło, trójkąt, pas — a na nich wycięta maszyna."""
    ob = P.papier(KREM, seed=5, plamy=.35)
    ob = P.plama(ob, P.kolo(1180, 900, 760), ZIEL * .95)
    troj = np.zeros((H4, W4), 'float32')
    cv2.fillPoly(troj, [np.array([[2380, 2160], [3840, 1500], [3840, 2160]], 'int32')], 1.)
    ob = P.plama(ob, troj, ZOLTY * .95)
    ob = P.plama(ob, P.prost(0, 1520, W4, 1580, 1.), ATRAM)
    ob = P.maszyna(ob, 'jcb-pole', 2350, 2250, 1130, cien=.38)
    ob = podpis(ob, 'PAPIER · FARBE · HOLZ', 54, 300, 300, ATRAM, 18, .85)
    ob = T.naloz(ob, T.logocz('wszystko', 430, 3300, 330, kolor=ATRAM), 1.)
    return P.stopka(ob, ATRAM, moc=.18, moc_win=.24)


# ------------------------------------------------------------------ 6. negatyw
@tapeta
def w06_negatyw():
    """Pół kadru w zielonym negatywie, pół w pozytywie; cięcie po fali."""
    f = P.fot('sennebogen', sk=1.62, cx=1350, cy=1050)
    poz = T.duotone(f, (.015, .04, .02), (.90, .93, .74), 1.25)
    neg = T.duotone(1 - f, (.015, .045, .02), (ZIEL * .95).clip(0, 1), 1.45)
    y = np.arange(H4, dtype='float32')[:, None]
    x = np.arange(W4, dtype='float32')[None, :]
    granica = 1860 + 130 * np.sin(y / 260.)
    m = np.clip((granica - x) / 3., 0, 1)[..., None]
    ob = neg * m + poz * (1 - m)
    ob = ob + T.blask4k(1900, 700, 900, (.95, 1., .85), .10)
    ob = tekst(ob, 'NEGATIV', 92, 220, 1930, ATRAM, 18)
    ob = T.naloz(ob, T.logocz('wszystko', 400, 3280, 1830, kolor=KREM), 1.)
    return P.stopka(ob, KREM, moc=.16, moc_win=.28)


# ------------------------------------------------------------------ 7. numer
@tapeta
def w07_numer():
    """Wielka cyfra serii na zieleni, obok małe zdjęcie w ramce."""
    ob = P.papier(ZIEL * .90, seed=7, plamy=.4)
    ob = tekst(ob, '04', 1180, 240, 640, KREM, 0)
    frag = kadr_t('zniwa', 1.05, 1300, 1000, 1420, 800)
    ob = odbitka(ob, frag, 2760, 1180, kat=1.6, ramka=KREM, gr=16, cien=.42)
    ob = podpis(ob, 'TAPETA 04 · ERNTE', 56, 300, 1520, KREM, 18, .95)
    ob = podpis(ob, 'WUEBBE GMBH · 3840 × 2160', 44, 300, 1620, KREM, 16, .8)
    ob = T.naloz(ob, T.logocz('wszystko', 400, 3300, 330, kolor=KREM), 1.)
    return P.stopka(ob, KREM, moc=.16, moc_win=.24)


# ------------------------------------------------------------------ 8. linia
@tapeta
def w08_jedna_linia():
    """Maszyna rysowana jedną grubą kreską z konturu — bez zdjęcia."""
    rgb, m, (cx, cy, sw) = P.alfa_maszyny('sennebogen')
    sk = 2850 / sw
    A = T.alfa_na_kadrze(m, sk, 1900, 1180, cx, cy)
    A = cv2.GaussianBlur(A, (0, 0), 6.)
    cs, _ = cv2.findContours((A > .5).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    czysta = np.zeros_like(A)
    for c in cs:
        if cv2.contourArea(c) > 4000:
            cv2.drawContours(czysta, [c], -1, 1., -1)
    czysta = cv2.GaussianBlur(czysta, (0, 0), 2.5)
    A = czysta
    e = cv2.Canny((np.clip(A, 0, 1) * 255).astype('uint8'), 40, 120).astype('float32') / 255
    e = cv2.dilate(e, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    e = cv2.GaussianBlur(e, (0, 0), 1.4)
    ob = P.papier(KREM, seed=8, plamy=.35)
    ob = P.plama(ob, P.kolo(2380, 1000, 760), ZIEL * .62, moc=.9)
    ob = ob * (1 - (e * .95)[..., None]) + ATRAM * (e * .95)[..., None]
    ob = podpis(ob, 'EINE LINIE · EIN BLICK', 56, 300, 330, ATRAM, 18, .85)
    ob = T.naloz(ob, T.logocz('wszystko', 400, 3300, 1840, kolor=ATRAM), 1.)
    return P.stopka(ob, ATRAM, moc=.20, moc_win=.22)


# ------------------------------------------------------------------ 9. fotogram
@tapeta
def w09_fotogram():
    """Biała sylwetka maszyny na ciemnym papierze — odbitka z ciemni."""
    ob = P.papier(ATRAM * 1.15, seed=9, plamy=.55)
    rgb, m, (cx, cy, sw) = P.alfa_maszyny('sennebogen')
    sk = 2300 / sw
    A = T.alfa_na_kadrze(m, sk, 2000, 1180, cx, cy)
    A = cv2.GaussianBlur(A, (0, 0), 3.5)
    ob = P.plama(ob, A, KREM, moc=.96)
    ob = ob + T.blask4k(1200, 600, 1400, (.85, .95, 1.), .10)
    ob = podpis(ob, 'FOTOGRAMM', 58, 300, 1900, KREM, 18, .8)
    ob = T.naloz(ob, T.logocz('wszystko', 420, 3300, 300, kolor=KREM), 1.)
    return P.stopka(ob, KREM, moc=.10, moc_win=.36)


# ------------------------------------------------------------------ 10. klatki
@tapeta
def w10_klatki():
    """Pięć klatek tej samej maszyny, każda o stopień bledsza — sekwencja."""
    ob = P.papier(KREM, seed=10, plamy=.25)
    h = H4 // 5
    for i in range(5):
        frag = kadr_t('volvo', 2.1 + .18 * i, 1000, 1200, W4, h)
        frag = np.clip(frag * (1.0 - .16 * i) + KREM * (.10 * i), 0, 1)
        ob[i * h:(i + 1) * h] = frag
        cv2.line(ob, (0, i * h), (W4, i * h), (0.85, 0.83, 0.74), 5)
        ob = tekst(ob, f'0{i + 1}', 44, 56, i * h + 22, (0.96, 0.94, 0.86), 10, 'lewo', .9)
    ob = podpis(ob, 'BELICHTUNG', 54, 200, 2000, ATRAM, 18, .8)
    ob = T.naloz(ob, T.logocz('wszystko', 360, 3320, 2050, kolor=ATRAM), 1.)
    return P.stopka(ob, ATRAM, moc=.16, moc_win=.24)


# ------------------------------------------------------------------ 11. margines
@tapeta
def w11_margines():
    """Małe zdjęcie w dużym marginesie kremu — spokojna kompozycja."""
    ob = P.papier(KREM, seed=11, plamy=.3)
    frag = kadr_t('plac', .95, 1100, 1080, 1500, 844)
    ob = odbitka(ob, frag, 2500, 1080, kat=0., ramka=KREM, gr=12, cien=.30)
    ob = P.plama(ob, P.prost(700, 900, 704, 1260, 1.), ATRAM, moc=.5)
    ob = podpis(ob, 'PLAC ZREBOWY', 64, 700, 640, ATRAM, 22, .9)
    ob = podpis(ob, 'FOTO: WUEBBE GMBH', 44, 700, 760, ATRAM, 16, .6)
    ob = podpis(ob, '3840 × 2160 · 4K', 40, 700, 1330, ATRAM, 14, .55)
    ob = T.naloz(ob, T.logocz('wszystko', 360, 380, 1750, kolor=ATRAM), .9)
    return P.stopka(ob, ATRAM, moc=.14, moc_win=.18, znacznik=False)


# ------------------------------------------------------------------ 12. paleta
@tapeta
def w12_paleta():
    """Pięć kolorów wyciągniętych ze zdjęcia jako paski — paleta firmy w terenie."""
    f = P.fot('zniwa', sk=1.62, cx=1250, cy=1000)
    ob = P.papier(KREM, seed=12, plamy=.25)
    ob[0:1280] = f[0:1280]
    mini = cv2.resize(f, (240, 135), interpolation=cv2.INTER_AREA).reshape(-1, 3)
    dane = np.clip(mini, 0, 1).astype('float32')
    kryt = (np.ones((len(dane), 1), 'float32'))
    cv2.setRNGSeed(12)
    _, etykiety, srodki = cv2.kmeans(dane, 5, kryt,
                                     (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 24, .5),
                                     4, cv2.KMEANS_PP_CENTERS)
    kolory = sorted(srodki, key=lambda c: float(c @ np.array([.2126, .7152, .0722])))
    for i, k in enumerate(kolory):
        x0 = 300 + i * 660
        cv2.rectangle(ob, (x0, 1420), (x0 + 600, 1900), tuple(float(v) for v in k), -1, cv2.LINE_AA)
        hex_ = '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in k)
        ob = tekst(ob, hex_, 44, x0, 1940, ATRAM, 10, moc=.85)
    ob = podpis(ob, 'FARBE AUS DEM FELD', 56, 300, 1350, ATRAM, 18, .85)
    ob = T.naloz(ob, T.logocz('wszystko', 320, 3380, 320, kolor=KREM), 1.)
    return P.stopka(ob, ATRAM, moc=.16, moc_win=.20)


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
