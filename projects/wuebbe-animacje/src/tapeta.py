"""Narzędzia do tapet 4K (3840×2160) WÜBBE: kadry ze zdjęć firmy, wycinanki z masek,
wektorowe logo w częściach, efekty rysowane w kodzie i wspólny ton serii.

Obraz roboczy to światło liniowe 0..1 (jak w rolkach), zapis przez zapisz().
"""
import math

import cv2
import numpy as np

from foto import (GRUPY, Logo, _LG, _PS, foto, kolorki, lin, litery, maskaz, naloz,
                  prog, render, rozmyj, wstaw)

W4, H4 = 3840, 2160
OUT = None                                   # ustawiane przez tapety.py

ZIEL = np.array([.302, .542, .014], 'float32')      # zieleń firmy #94C11F
ZIEL_C = np.array([.028, .075, .030], 'float32')    # ciemna zieleń tła
GRAF = np.array([.030, .036, .034], 'float32')


# ------------------------------------------------------------------ podstawy
def zdj(naz):
    """Zdjęcie w natywnej rozdzielczości, światło liniowe, RGB."""
    return foto(naz)


def kadr(naz, sk=None, cx=None, cy=None, obr=0., ton_=kolorki, w=W4, h=H4,
         ostrosc=True, tryb=cv2.BORDER_REFLECT):
    """Zdjęcie wypełniające cały kadr: sk = piksele kadru na piksel zdjęcia."""
    a = ton_(zdj(naz))
    hs, ws = a.shape[:2]
    if sk is None:
        sk = max(w / ws, h / hs)
    if cx is None:
        cx = ws / 2
    if cy is None:
        cy = hs / 2
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), obr, sk)
    M[0, 2] += w / 2 - cx
    M[1, 2] += h / 2 - cy
    out = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LANCZOS4 if sk > 1 else cv2.INTER_CUBIC,
                         borderMode=tryb)
    if ostrosc and sk > 1.02:
        out = wyostrz(out, min(1.35, (sk - 1) * 1.5))
    return np.clip(out, 0, None)


def wyostrz(a, moc=.5):
    """Delikatne wyostrzenie po powiększeniu (unsharp mask)."""
    b = cv2.GaussianBlur(a, (0, 0), 1.6)
    return np.clip(a + (a - b) * moc, 0, None)


def rozmycie_tla(a, s=90):
    """Mocno rozmyte, lekko przyciemnione tło z tego samego zdjęcia."""
    return rozmyj(a, s) * .82


def wycieta(naz, ton_=kolorki, min_frac=.12, niebo=False):
    """Maszyna i jej maska w natywnej rozdzielczości (brzeg maski zerowany,
    żeby przy wycinaniu nie wchodził pas tła ze zdjęcia)."""
    m = maskaz(naz).copy()
    # tylko główne obiekty: drobne wyspy maski (gałęzie, plamy) odpadają
    n, lab, stat, _ = cv2.connectedComponentsWithStats((m > .5).astype('uint8'), 8)
    if n > 1:
        pola = stat[1:, cv2.CC_STAT_AREA]
        prog_ = pola.max() * min_frac
        duze = [i + 1 for i, a in enumerate(pola) if a >= prog_]
        m = np.where(np.isin(lab, duze), m, 0.).astype('float32')
    m[:2] = 0
    m[-2:] = 0
    m[:, :2] = 0
    m[:, -2:] = 0
    a = ton_(zdj(naz))
    # brzeg: alfa lekko schodzi do środka, kolor krawędzi bierzemy z wnętrza maszyny
    mi = cv2.erode((m > .5).astype('uint8'), np.ones((5, 5), 'uint8')).astype('float32')
    al = cv2.GaussianBlur(mi, (0, 0), 1.4)
    pin = mi[..., None]
    wew = cv2.GaussianBlur(a * pin, (0, 0), 5) / (cv2.GaussianBlur(pin, (0, 0), 5)[..., None] + 1e-3)
    ok = np.clip(cv2.GaussianBlur(mi, (0, 0), 7) * 4, 0, 1)[..., None]
    a = np.asarray(a, 'float32')
    a = a * ok + wew * (1 - ok)
    m = al
    if niebo:
        # jasne, mało nasycone plamy w masce to niebo prześwitujące przez korzenie — precz
        sr = a.mean(2)
        ns = (a.max(2) - a.min(2)) / (a.mean(2) + 1e-4)
        nie = (np.clip((sr - .55) / .30, 0, 1) * np.clip((.30 - ns) / .22, 0, 1))
        m = np.clip(m - nie * 1.2, 0, 1)
    return a, m


def wklej(ob, rgb, al, sk, x, y, sx, sy, obr=0., cien=.45, cien_dy=26, cien_roz=26):
    """Kładzie wyciętą maszynę: punkt (sx, sy) zdjęcia ląduje w (x, y) kadru."""
    h, w = ob.shape[:2]
    if cien > 0:                                  # cień pod maszyną
        ms = np.zeros((h, w), 'float32')
        M = cv2.getRotationMatrix2D((float(sx), float(sy)), obr, sk)
        M[0, 2] += x - sx
        M[1, 2] += y - sy + cien_dy
        ms = cv2.warpAffine(al, M, (w, h), flags=cv2.INTER_LINEAR)
        ms = cv2.GaussianBlur(ms, (0, 0), cien_roz)
        ob = ob * (1 - (ms * cien)[..., None] * .8)
    M = cv2.getRotationMatrix2D((float(sx), float(sy)), obr, sk)
    M[0, 2] += x - sx
    M[1, 2] += y - sy
    q = cv2.warpAffine(np.dstack([rgb * al[..., None], al]), M, (w, h), flags=cv2.INTER_CUBIC,
                       borderValue=(0, 0, 0, 0))
    return ob * (1 - q[..., 3:]) + q[..., :3]


def logocz(grupa, szer, cx, cy, kolor=None, w=W4, h=H4):
    """Część logo (GRUPY: 'wszystko', 'znak', 'ring', 'pila', 'zebatka', 'kolo',
    'slowо', 'napis', 'podpis', 'gmbh'...) jako premultiplied RGBA w 4K."""
    return Logo(szer, cx, cy).cz(grupa, w=w, h=h, kolor=kolor)


def tekst(txt, px, cx, cy, kolor=(1, 1, 1), odstep=0, w=W4, h=H4):
    m = litery(txt, px, odstep)
    return wstaw(m, cx, cy, kolor, w=w, h=h)


# ------------------------------------------------------------------ światło
def winieta4k(moc=.40, cy=.5, w=W4, h=H4):
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot((x - w / 2) / (w * .80), (y - h * cy) / (h * .64))
    return (1 - moc * prog(.40, 1.30, d))[..., None]


def blask4k(cx, cy, r, kolor=(1., .95, .85), moc=.5, w=W4, h=H4):
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot(x - cx, y - cy) / r
    return ((np.exp(-d * d * 3) + .18 / (1 + (d * 2.4) ** 2.4)) * moc)[..., None] * np.asarray(kolor, 'float32')


def gradient(gora=(0, 0, 0), dol=(0, 0, 0), krzywa=1., w=W4, h=H4):
    t = (np.linspace(0, 1, h, dtype='float32') ** krzywa)[:, None, None]
    return (np.asarray(gora, 'float32') * (1 - t) + np.asarray(dol, 'float32') * t).repeat(w, 1)


# ------------------------------------------------------------------ wektory
def siatka(ob, krok=160, kolor=(.75, .82, .88), moc=.16, ramka=None, gruba=3):
    h, w = ob.shape[:2]
    b = np.zeros((h, w), 'float32')
    for x in range(krok, w, krok):
        cv2.line(b, (x, 0), (x, h), 1., 1)
    for y in range(krok, h, krok):
        cv2.line(b, (0, y), (w, y), 1., 1)
    if ramka:
        x0, y0, x1, y1 = ramka
        b[:] = 0
        cv2.rectangle(b, (x0, y0), (x1, y1), 1., gruba, cv2.LINE_AA)
        d = 90
        for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            ax, ay = x0 + sx * (x1 - x0), y0 + sy * (y1 - y0)
            cv2.line(b, (ax, ay), (ax - (1 - 2 * sx) * d, ay), 1., gruba + 3, cv2.LINE_AA)
            cv2.line(b, (ax, ay), (ax, ay - (1 - 2 * sy) * d), 1., gruba + 3, cv2.LINE_AA)
    return ob + cv2.GaussianBlur(b, (0, 0), .8)[..., None] * np.asarray(kolor, 'float32') * moc


def wymiar(ob, x0, x1, y, kolor=(.9, .95, 1.), moc=.5, gruba=3):
    b = np.zeros(ob.shape[:2], 'float32')
    cv2.line(b, (x0, y), (x1, y), 1., gruba, cv2.LINE_AA)
    for x, k in ((x0, 1), (x1, -1)):
        cv2.line(b, (x, y), (x + k * 34, y - 14), 1., gruba, cv2.LINE_AA)
        cv2.line(b, (x, y), (x + k * 34, y + 14), 1., gruba, cv2.LINE_AA)
    for x in (x0, x1):
        cv2.line(b, (x, y - 46), (x, y + 46), 1., gruba, cv2.LINE_AA)
    return ob + b[..., None] * np.asarray(kolor, 'float32') * moc


def okrag(ob, cx, cy, r, kolor=(.9, .95, 1.), moc=.5, gruba=3):
    b = np.zeros(ob.shape[:2], 'float32')
    cv2.circle(b, (int(cx), int(cy)), int(r), 1., gruba, cv2.LINE_AA)
    cv2.line(b, (int(cx - r), int(cy)), (int(cx + r), int(cy)), 1., max(1, gruba - 1), cv2.LINE_AA)
    cv2.line(b, (int(cx), int(cy - r)), (int(cx), int(cy + r)), 1., max(1, gruba - 1), cv2.LINE_AA)
    return ob + b[..., None] * np.asarray(kolor, 'float32') * moc


def zebatka(ob, szer, cx, cy, kolor=(1, 1, 1), moc=.14, obr=0.):
    """Duża zębatka z wektora jako tło (delikatna, półprzezroczysta)."""
    q = logocz('ring', szer, cx, cy, kolor=kolor)
    if abs(obr) > .01:
        q = cv2.warpAffine(q, cv2.getRotationMatrix2D((cx, cy), obr, 1.), (W4, H4),
                           flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    return ob * (1 - q[..., 3:] * moc) + q[..., :3] * moc


def gwiazdy(ob, pole, n=210, dl=.95, seed=7, kolor=(.86, .92, 1.), moc=1., rmax=760):
    """Łuki gwiazd wokół bieguna (jak w rolce 121) — rysowane w kodzie."""
    r = np.random.default_rng(seed)
    b = np.zeros(ob.shape[:2], 'float32')
    for i in range(n):
        rr = r.uniform(.28, 1.) * rmax
        a0 = r.uniform(0, math.tau)
        jas = r.uniform(.12, .40)
        x0 = pole[0] + rr * math.cos(a0)
        y0 = pole[1] + rr * math.sin(a0)
        cv2.ellipse(b, (int(pole[0]), int(pole[1])), (int(rr), int(rr)), 0,
                    math.degrees(a0), math.degrees(a0 + dl), jas, 3, cv2.LINE_AA)
    b = cv2.GaussianBlur(b, (0, 0), 1.6)
    return ob + b[..., None] * np.asarray(kolor, 'float32') * moc


def sloje(ob, cx, cy, r0=1., sk=1., kolor=(.55, .38, .20), tlo=(.16, .10, .055), moc=1.):
    """Słoje drewna: pierścienie z szumem, rysowane w kodzie."""
    h, w = ob.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype('float32')
    d = np.hypot(x - cx, y - cy) * sk
    f = np.sin(d * 6.5 + 2.6 * np.sin(np.arctan2(y - cy, x - cx) * 2.2)) * .5 + .5
    v = (f ** 2.6 * .40 + .30) * np.clip(1 - d / (r0 * 1.8), .08, 1)
    out = np.asarray(tlo, 'float32') + v[..., None] * np.asarray(kolor, 'float32')
    return ob * (1 - moc) + out * moc


def bieznik(ob, kolor=(.04, .05, .045), moc=.55, kat=32., skala=260.):
    """Ślad bieżnika: skośne klocki rysowane w kodzie."""
    h, w = ob.shape[:2]
    b = np.zeros((h, w), 'float32')
    a = math.radians(kat)
    for i in range(-12, 40):
        x = i * skala * .5
        p = np.array([[x, -200], [x + skala * .28, -200], [x + skala * .28 + h * math.tan(a), h + 200],
                      [x + h * math.tan(a), h + 200]], 'float32')
        cv2.fillPoly(b, [p.astype('int32')], 1.)
    b = cv2.GaussianBlur(b, (0, 0), 3)
    return ob * (1 - b[..., None] * moc) + np.asarray(kolor, 'float32') * b[..., None] * moc


def drobiny(ob, n=900, seed=3, kolor=(.9, .84, .70), moc=.35, cx=W4 / 2, cy=H4 / 2, roz=(2, 11), zasieg=(.0, 1.)):
    """Drobiny/zrębki rozsypane w kadrze (statycznie)."""
    r = np.random.default_rng(seed)
    b = np.zeros(ob.shape[:2], 'float32')
    a0, a1 = zasieg
    for _ in range(n):
        x = r.uniform(0, W4)
        y = r.uniform(a0 * H4, a1 * H4)
        cv2.circle(b, (int(x), int(y)), int(r.uniform(*roz)), 1., -1, cv2.LINE_AA)
    b = cv2.GaussianBlur(b, (0, 0), 1.2)
    return ob + b[..., None] * np.asarray(kolor, 'float32') * moc


def cien_elipsa(ob, cx, cy, rx, ry, moc=.55):
    """Miękki cień kontaktowy pod maszyną (elipsa rozmyta mocniej w pionie)."""
    h, w = ob.shape[:2]
    b = np.zeros((h, w), 'float32')
    cv2.ellipse(b, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1., -1, cv2.LINE_AA)
    b = cv2.GaussianBlur(b, (0, 0), max(6., ry * .6))
    return ob * (1 - (b * moc)[..., None])


def tasma(ob, y, x0, x1, kolor=ZIEL, gruba=10, moc=.9):
    b = np.zeros(ob.shape[:2], 'float32')
    cv2.line(b, (int(x0), int(y)), (int(x1), int(y)), 1., gruba, cv2.LINE_AA)
    return ob * (1 - b[..., None] * moc) + np.asarray(kolor, 'float32') * b[..., None] * moc


# ------------------------------------------------------------------ zapis
def zapisz(ob, nazwa, jakosc=95, ziarno=.7):
    """Światło liniowe -> JPEG 8 bitów z ditheringiem (bez pasów na niebie)."""
    v = cv2.pow(np.clip(ob, 0, 1), 1 / 2.2) * 255
    r = np.random.default_rng(abs(hash(nazwa)) % 9999)
    v = v + r.normal(0, ziarno, v.shape).astype('float32')
    v = np.clip(v, 0, 255).astype('uint8')
    cv2.imwrite(str(OUT / nazwa), v[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, jakosc,
                                                 cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    return OUT / nazwa
