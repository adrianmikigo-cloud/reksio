"""Wspólny silnik rolek z logo REKSIO Fight Team: kształty z wektora, światło, kamera, zapis MP4.

Uruchomienie:  pip install pillow numpy opencv-python-headless numba resvg-py imageio-ffmpeg
               python r01_neon.py                 -> ../reksio_rolka-01-neon_v1.mp4 + okładka + podgląd
               python r01_neon.py 0.5 1.2 3       -> arkusz wybranych sekund w /tmp/ark/
Obliczenia idą w świetle liniowym (0 = czerń, 1 i więcej = bardzo jasno), na końcu mapowanie tonów.
"""
import io
import math
import multiprocessing as mp
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import resvg_py
from PIL import Image

cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
TU = Path(__file__).resolve().parent
OUT = TU.parent
GRAFIKA = TU.parents[3] / 'grafika'
SVG = GRAFIKA / 'logo' / 'eksporty' / 'wektor' / 'svg'
TLA = GRAFIKA / 'tla-i-tekstury'
CZYSTE = (SVG / 'reksio_logo_czyste_ciemne-tlo.svg').read_text()
PELNE = (SVG / 'reksio_logo_primary_ciemne-tlo.svg').read_text()
KZ, CY = .80, 850                      # skala logo i wysokość środka: strefa wolna od przycisków FB/IG


# ---------------------------------------------------------------- kształty z wektora
def polozenie(k=KZ, cy=CY, cx=W / 2):
    return k, cx - 590 * k, cy - 523 * k


def render(svg, w):
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))).convert('RGBA'))


def sciezka(id_, svg=CZYSTE):
    return re.search(rf'<path id="{id_}"[^>]* d="([^"]+)"', svg)[1]


def maska(d, k, x, y, ss=1, w=W, h=H, styl=''):
    """Krycie kształtu 0..1; d to dane ścieżki, ss to nadpróbkowanie."""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><g {styl} transform="translate({x:.3f} {y:.3f}) scale({k:.6f})">'
         f'<path d="{d}"/></g></svg>')
    return render(s, w * ss)[..., 3].astype('float32') / 255


def logo(plik, k, x, y, ss=1, w=W, h=H, eksp=1.35):
    """Gotowe logo jako światło (premultiplied) i krycie. Odwraca krzywą z ton(), więc po zapisie kolory są wierne."""
    t = (SVG / f'{plik}.svg').read_text()
    s = re.search(r'<svg[^>]*>(.*)</svg>', t, re.S)[1]
    a = render(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><g transform="translate({x:.3f} {y:.3f}) scale({k:.6f})">{s}</g></svg>', w * ss)
    kr = a[..., 3:].astype('float32') / 255
    return -np.log(1 - .97 * lin(a[..., :3].astype('float32') / 255)) / eksp * kr, kr


def odl(m):
    """Odległość ze znakiem od krawędzi: dodatnia w środku kształtu."""
    b = (m > .5).astype('uint8')
    return cv2.distanceTransform(b, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) - cv2.distanceTransform(1 - b, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)


def czesci(m, os_=0):
    """Rozłączne części kształtu, od lewej do prawej (os_=0) lub od góry (os_=1)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > .5).astype('uint8'))
    nr = [i for i in range(1, n) if st[i, 4] > 60]
    nr.sort(key=lambda i: st[i, os_])
    return lab, nr


# ---------------------------------------------------------------- światło i kolor
def lin(a):
    return cv2.pow(np.clip(a, 0, 1).astype('float32'), 2.2)


def tlo(plik, w=W, h=H):
    im = Image.open(TLA / plik).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    a, b = (im.width - w) // 2, (im.height - h) // 2
    return lin(np.asarray(im.crop((a, b, a + w, b + h))).astype('float32') / 255)


def rozmyj(a, s):
    """Rozmycie Gaussa; duże promienie liczone w pomniejszeniu."""
    f = 16 if s > 90 else 8 if s > 34 else 4 if s > 10 else 2 if s > 4 else 1
    if f == 1:
        return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
    h, w = a.shape[:2]
    m = cv2.resize(a, (w // f, h // f), interpolation=cv2.INTER_AREA)
    m = cv2.GaussianBlur(m, (0, 0), s / f, borderType=cv2.BORDER_REPLICATE)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)


def prog(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def wyjscie(t, a, b):
    """Szybki start, miękkie lądowanie: 0..1 między sekundami a i b."""
    u = min(max((t - a) / (b - a), 0), 1)
    return 1 - (1 - u) ** 3


def gasnie(t, t0, tau, narost=.03):
    """Błysk: szybki narost i wykładnicze gaśnięcie."""
    if t < t0:
        return 0.
    return min((t - t0) / narost, 1) * math.exp(-max(t - t0 - narost, 0) / tau)


def szum(ziarno, w, h, skala, oktawy=4, seam=True):
    """Kafelkowany szum chmurowy 0..1."""
    r = np.random.default_rng(ziarno)
    out = np.zeros((h, w), 'float32')
    am = 1.
    for o in range(oktawy):
        nx, ny = max(2, round(w / skala * 2 ** o)), max(2, round(h / skala * 2 ** o))
        a = r.random((ny, nx), dtype='float32')
        a = np.pad(a, 3, mode='wrap')
        fx, fy = w / nx, h / ny
        M = np.array([[1 / fx, 0, 3 + .5 / fx - .5], [0, 1 / fy, 3 + .5 / fy - .5]], 'float32')
        out += am * cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        am *= .5
    out -= out.min()
    return out / out.max()


def plyn(tex, dx, dy, w=W, h=H, skala=1.):
    """Wycinek kafelkowanej tekstury przesunięty o dx, dy (płynący dym, chmury)."""
    th, tw = tex.shape[:2]
    dx, dy = dx % tw, dy % th
    M = np.array([[1 / skala, 0, dx], [0, 1 / skala, dy]], 'float32')
    big = np.pad(tex, ((0, h // 1 if th < 2 * h else h), (0, w)), mode='wrap') if tex.shape[0] < 2 * h else tex
    return cv2.warpAffine(big, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)


def kamera(a, zoom=1., dx=0., dy=0., obrot=0., cx=W / 2, cy=CY):
    M = cv2.getRotationMatrix2D((cx, cy), obrot, zoom)
    M[0, 2] += dx
    M[1, 2] += dy
    return cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


_z = np.random.default_rng(77)
ZIARNO = [_z.normal(0, 1, (H + 64, W + 64)).astype('float32') for _ in range(2)]


def ton(a, eksp=1.25, i=0, ziarno=.8):
    """Światło liniowe -> 8 bitów, z odrobiną ziarna, żeby ciemne przejścia nie miały pasów."""
    v = cv2.pow(1 - cv2.exp(np.maximum(a, 0).astype('float32') * -eksp), 1 / 2.2) * 255
    oy, ox = (i * 37) % 64, (i * 23) % 64
    v += (ZIARNO[i % 2][oy:oy + H, ox:ox + W] * ziarno)[..., None]
    return np.clip(v + .5, 0, 255).astype('uint8')


def winieta(moc=.5):
    y, x = np.mgrid[0:H, 0:W].astype('float32')
    d = np.hypot((x - W / 2) / (W * .75), (y - CY) / (H * .66))
    return (1 - moc * prog(.35, 1.15, d))[..., None].astype('float32')


# ---------------------------------------------------------------- iskry (tor lotu liczony wprost ze wzoru)
from numba import njit  # noqa: E402


@njit(fastmath=True, cache=True)
def iskry(buf, P, t, graw, opor, smuga, jasnosc):
    """P: x, y, vx, vy, start, życie, rozmiar. Dodaje świecące smugi do buf."""
    h, w = buf.shape[:2]
    for i in range(P.shape[0]):
        x0, y0, vx, vy, t0, zyc, roz = P[i]
        wiek = t - t0
        if wiek <= 0 or wiek >= zyc:
            continue
        u = 1 - wiek / zyc
        e = jasnosc * roz * u ** 1.4
        r, g, b = e * 1.6, e * (.12 + .85 * u * u), e * (.01 + .55 * u ** 5)
        n = 14
        for s in range(n):
            a = wiek - smuga * s / n
            if a <= 0:
                break
            q = (1 - math.exp(-opor * a)) / opor
            x, y = x0 + vx * q, y0 + vy * q + .5 * graw * a * a
            ix, iy = int(math.floor(x)), int(math.floor(y))
            if ix < 0 or iy < 0 or ix >= w - 1 or iy >= h - 1:
                continue
            fx, fy = x - ix, y - iy
            for dy in (0, 1):
                for dx in (0, 1):
                    k = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (1 - .6 * s / n)
                    buf[iy + dy, ix + dx, 0] += r * k
                    buf[iy + dy, ix + dx, 1] += g * k
                    buf[iy + dy, ix + dx, 2] += b * k
    return buf


# ---------------------------------------------------------------- czas dojścia wzdłuż konturu
def tor(m, t0, t1, start=None, obie=False, min_dl=40):
    """Kto biegnie po krawędzi: dla każdego piksela czas dojścia najbliższego punktu konturu.

    Zwraca mapę czasu, mapę odległości od krawędzi i listę torów (t, x, y)."""
    cc, _ = cv2.findContours((m > .5).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    zero = np.full(m.shape, 255, 'uint8')
    czas = np.full(m.shape, 1e3, 'float32')
    tory = []
    for c in cc:
        c = c[:, 0, :]
        if len(c) < min_dl:
            continue
        if start is not None:
            c = np.roll(c, -int(np.argmin(np.hypot(c[:, 0] - start[0], c[:, 1] - start[1]))), 0)
        u = np.arange(len(c)) / len(c)
        if obie:
            tt = t0 + (t1 - t0) * np.minimum(2 * u, 2 - 2 * u)
            p = len(c) // 2
            tory += [np.c_[tt[:p], c[:p]], np.c_[tt[p:], c[p:]][::-1]]
        else:
            tt = t0 + (t1 - t0) * u
            tory.append(np.c_[tt, c])
        zero[c[:, 1], c[:, 0]] = 0
        czas[c[:, 1], c[:, 0]] = np.minimum(czas[c[:, 1], c[:, 0]], tt)
    d, lab = cv2.distanceTransformWithLabels(zero, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.full(lab.max() + 1, 1e3, 'float32')
    lut[lab[zero == 0]] = czas[zero == 0]
    return lut[lab], d, tory


# ---------------------------------------------------------------- zapis
_KL = None


def _jedna(i):
    return _KL(i / FPS, i)


def film(nazwa, klatka, sek, okladka, crf=19):
    """klatka(t, i) -> obraz uint8 RGB. Z argumentami w linii poleceń robi tylko arkusz próbny."""
    global _KL
    _KL = klatka
    import imageio_ffmpeg
    if len(sys.argv) > 1:
        ts = [float(a) for a in sys.argv[1:]]
        with mp.get_context('fork').Pool(2) as p:
            kl = p.map(_jedna, [round(t * FPS) for t in ts])
        k = 420 if len(ts) > 3 else 760
        ark = np.concatenate([np.pad(cv2.resize(f, (k, round(k * H / W)), interpolation=cv2.INTER_AREA), ((0, 0), (0, 6), (0, 0)), constant_values=110) for f in kl], 1)
        Path('/tmp/ark').mkdir(exist_ok=True)
        Image.fromarray(ark).save(f'/tmp/ark/{nazwa}.png')
        return
    n = round(sek * FPS)
    plik = OUT / f'reksio_rolka-{nazwa}_v1.mp4'
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    wej = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    kol = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an']
    x = subprocess.Popen([ff, '-y', '-loglevel', 'error', *wej, '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
                          '-maxrate', '9M', '-bufsize', '14M', '-profile:v', 'high', '-level', '4.2', '-g', str(FPS), *kol, str(plik)], stdin=subprocess.PIPE)
    with mp.get_context('fork').Pool(2) as p:
        for i, f in enumerate(p.imap(_jedna, range(n), chunksize=1)):
            x.stdin.write(f.tobytes())
            if i == round(okladka * FPS):
                Image.fromarray(f).save(OUT / 'okladki' / f'reksio_rolka-{nazwa}_v1.jpg', quality=90, optimize=True)
    x.stdin.close()
    assert x.wait() == 0
    subprocess.run([ff, '-y', '-loglevel', 'error', '-i', str(plik), '-vf', 'scale=540:960:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-profile:v', 'main', *kol,
                    str(OUT / 'podglad' / f'reksio_rolka-{nazwa}_v1.mp4')], check=True)
    print(nazwa, n, 'klatek', round(plik.stat().st_size / 1e6, 1), 'MB')


# ---------------------------------------------------------------- dodatki do rolek 11-20
def napis(ktory, szer, cx, gora):
    """Napis z napisy.json (Kaushan Script i Anton, SIL OFL 1.1, zamienione na ścieżki): krycie, prostokąt."""
    import json
    n = json.loads((TU / 'napisy.json').read_text())[ktory]
    a, b, c, d = n['ramka']
    s = szer / (c - a)
    return maska(n['d'], s, cx - s * (a + c) / 2, gora - s * b), (cx - szer / 2, gora, cx + szer / 2, gora + s * (d - b))


@njit(fastmath=True, cache=True)
def punkty(buf, X, Y, C, R):
    """Miękkie świecące punkty o promieniu R."""
    h, w = buf.shape[:2]
    for a in range(X.shape[0]):
        x, y, rr = X[a], Y[a], R[a]
        if C[a, 0] + C[a, 1] + C[a, 2] < 1e-4:
            continue
        z = 2.6 * rr + 1
        for j in range(max(0, int(y - z)), min(h - 1, int(y + z) + 1) + 1):
            for i in range(max(0, int(x - z)), min(w - 1, int(x + z) + 1) + 1):
                k = math.exp(-((i - x) ** 2 + (j - y) ** 2) / (rr * rr))
                if k > .002:
                    for c in range(3):
                        buf[j, i, c] += k * C[a, c]


def obrys(m, odstep):
    """Punkty wzdłuż najdłuższego zewnętrznego konturu maski, co odstep px, od najwyższego punktu."""
    cc, _ = cv2.findContours((m > .5).astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cc, key=len)[:, 0, :].astype('float64')
    c = np.roll(c, -int(c[:, 1].argmin()), 0)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[c, c[:1]], axis=0).T))]
    n = max(3, int(round(s[-1] / odstep)))
    u = np.arange(n) / n * s[-1]
    z = np.r_[c, c[:1]]
    return np.interp(u, s, z[:, 0]), np.interp(u, s, z[:, 1])


# ---------------------------------------------------------------- dodatki do rolek 21-30
def maski(k, x, y):
    """Maski części logo oraz trzy warstwy kolorów: białe, czerwone i czarne wnętrze tarczy."""
    M = {i: maska(sciezka(i), k, x, y) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
    lit = M['reksio']
    M['rama'] = np.clip(M['obwodka'] - M['tarcza'], 0, 1) * (1 - lit)
    M['BIA'] = np.maximum(np.maximum(M['rama'], M['fight-team']), M['piesci-biale'] * (1 - lit))
    M['CZE'] = np.maximum(np.maximum(M['ring'] * (1 - M['obwodka']), lit), M['piesci-czerwone'] * (1 - lit))
    M['CZA'] = np.clip(M['tarcza'] * (1 - lit) - M['piesci-biale'] - M['piesci-czerwone'], 0, 1)
    M['ALL'] = np.maximum.reduce([M[i] for i in ('obwodka', 'ring', 'reksio', 'fight-team')])
    return M


def punkty_w(m, n, r, kraw=5., kr=1.6):
    """n losowych punktów w środku kształtu, gęściej przy krawędzi."""
    d = odl(m)
    w = np.where(d > 0, .35 + kr * np.exp(-np.clip(d, 0, None) / kraw), 0).ravel()
    i = r.choice(len(w), n, p=w / w.sum())
    return np.c_[i % m.shape[1] + r.random(n), i // m.shape[1] + r.random(n)]


@njit(fastmath=True, cache=True)
def pyl_gw(buf, X, Y, C):
    """Drobne punkty światła rozłożone na cztery sąsiednie piksele."""
    h, w = buf.shape[:2]
    for a in range(X.shape[0]):
        ix, iy = int(math.floor(X[a])), int(math.floor(Y[a]))
        if ix < 0 or iy < 0 or ix >= w - 1 or iy >= h - 1:
            continue
        fx, fy = X[a] - ix, Y[a] - iy
        for dy in (0, 1):
            for dx in (0, 1):
                k = (fx if dx else 1 - fx) * (fy if dy else 1 - fy)
                for c in range(3):
                    buf[iy + dy, ix + dx, c] += C[a, c] * k


_TK = _TS = None


def _tlo_jedna(i):
    """Klatka pętli: ostatnia sekunda przechodzi płynnie w pierwszą."""
    n = round(_TS * FPS)
    a = _TK((i + FPS) / FPS, i)
    j = i - (n - FPS)
    if j < 0:
        return a
    q = (j + .5) / FPS
    q = q * q * (3 - 2 * q)
    return np.clip(a * (1 - q) + _TK(j / FPS, i) * q + .5, 0, 255).astype('uint8')


def tlo_film(slug, klatka, sek=6.):
    """Samo tło bez logo jako zapętlony film: tla-i-tekstury/ruchome/tlo_<slug>_9x16.mp4 + okładka + podgląd."""
    global _TK, _TS
    import imageio_ffmpeg
    _TK, _TS = klatka, sek
    kat = TLA / 'ruchome'
    (kat / 'podglad').mkdir(parents=True, exist_ok=True)
    plik = kat / f'tlo_{slug}_9x16.mp4'
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    kol = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an']
    x = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '6M', '-bufsize', '9M', '-profile:v', 'high', '-level', '4.2', '-g', str(FPS), *kol, str(plik)], stdin=subprocess.PIPE)
    with mp.get_context('fork').Pool(2) as p:
        for i, f in enumerate(p.imap(_tlo_jedna, range(round(sek * FPS)), chunksize=1)):
            x.stdin.write(f.tobytes())
            if i == round(sek * FPS / 3):
                Image.fromarray(f).save(kat / f'tlo_{slug}_9x16.jpg', quality=90, optimize=True)
    x.stdin.close()
    assert x.wait() == 0
    subprocess.run([ff, '-y', '-loglevel', 'error', '-i', str(plik), '-vf', 'scale=540:960:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '26', '-profile:v', 'main', *kol,
                    str(kat / 'podglad' / plik.name)], check=True)
    print('tło', slug, round(plik.stat().st_size / 1e6, 1), 'MB')


def start(nazwa, klatka, sek, okladka, tlo_=None, slug=None):
    """Bez argumentów: rolka i ruchome tło. „tlo”: samo tło. Liczby: arkusz próbny; „t” przed liczbami: arkusz tła."""
    a = sys.argv[1:]
    if a and a[0] == 't':
        sys.argv = sys.argv[:1] + a[1:]
        return film(nazwa + '-tlo', tlo_, sek, okladka)
    if not a or a[0] != 'tlo':
        film(nazwa, klatka, sek, okladka)
    if tlo_ is not None and (not a or a[0] == 'tlo'):
        tlo_film(slug, tlo_)


# ---------------------------------------------------------------- dodatki do rolek 61-70
def mapy_ruchu(kroki, ziarno, moc=9., rozszerz=.0022, skale=((520, 1.), (230, .55), (110, .22)), siatka=4, brzeg=None, zapas=64):
    """Pole wirów rozprowadza farbę po kadrze. Zwraca przesunięcia [krok, y, x, 2] w float16: skąd pochodzi dany punkt.

    Krok 0 to brak ruchu, więc puszczone od końca mapy składają rozlany obraz z powrotem w całość.
    skale: wielkość wirów w pikselach i ich prędkość."""
    z = zapas if brzeg is None else 0
    w, h = W // siatka + 2 * z, H // siatka + 2 * z
    yy, xx = np.mgrid[0:h, 0:w].astype('float32')
    baza = (np.dstack([xx, yy]) - z) * siatka + siatka / 2
    Q = baza.copy()
    out = np.empty((kroki + 1, h - 2 * z, w - 2 * z, 2), 'float16')
    out[0] = 0
    tex = [(szum(ziarno * 10 + i, w * 2, h * 2, s / siatka, 1), a * s / siatka) for i, (s, a) in enumerate(skale)]
    r = np.random.default_rng(ziarno)
    dr = r.uniform(-1.3, 1.3, (len(tex), 2))
    for n in range(1, kroki + 1):
        psi = sum(plyn(q, dr[i, 0] * n * .5, dr[i, 1] * n * .5, w, h) * a for i, (q, a) in enumerate(tex))
        if brzeg is not None:
            psi = psi * brzeg
        u = cv2.Sobel(psi, cv2.CV_32F, 0, 1, ksize=5, scale=1 / 128)
        v = -cv2.Sobel(psi, cv2.CV_32F, 1, 0, ksize=5, scale=1 / 128)
        g = moc * min(1, .12 + n / kroki * 1.5) / siatka
        mx = xx - u * g - (xx - w / 2) * rozszerz
        my = yy - v * g - (yy - z - CY / siatka) * rozszerz
        Q = cv2.remap(Q, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        out[n] = (Q - baza)[z:h - z, z:w - z]
    return out


def mapa_w(mapy, n):
    """Mapa dla ułamkowego kroku w pełnej rozdzielczości (x i y osobno, gotowe do cv2.remap)."""
    n = min(max(n, 0), len(mapy) - 1.001)
    a = int(n)
    m = mapy[a].astype('float32') * (1 - n + a) + mapy[a + 1].astype('float32') * (n - a)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)
    return m[..., 0] + _XX, m[..., 1] + _YY


_YY, _XX = np.mgrid[0:H, 0:W].astype('float32')


def otoczenie(baza, lampy, w=1024, h=512, ostrosc=3.):
    """Mapa otoczenia do odbić (długość × szerokość geograficzna). lampy: u, v, szer, wys, kolor."""
    e = np.zeros((h, w, 3), 'float32') + np.array(baza[0], 'float32')
    v = np.linspace(0, 1, h, dtype='float32')[:, None, None]
    e = e * (1 - v) + np.array(baza[1], 'float32') * v
    for u, vv, sz, wy, kol in lampy:
        m = np.zeros((h, w), 'float32')
        a, b = round((u - sz / 2) * w), round((u + sz / 2) * w)
        m[max(0, round((vv - wy / 2) * h)):round((vv + wy / 2) * h), np.arange(a, b) % w] = 1
        e += cv2.GaussianBlur(np.pad(m, ((0, 0), (40, 40)), mode='wrap'), (0, 0), ostrosc)[:, 40:-40, None] * np.array(kol, 'float32')
    return e


@njit(fastmath=True, cache=True)
def odbicia(N, E, kier):
    """Światło odbite od powierzchni o normalnych N (x w prawo, y w dół, z do widza); kier: pochylenie wzroku na brzegu kadru."""
    h, w = N.shape[:2]
    eh, ew = E.shape[:2]
    out = np.empty((h, w, 3), np.float32)
    for j in range(h):
        for i in range(w):
            nx, ny, nz = N[j, i, 0], N[j, i, 1], N[j, i, 2]
            vx, vy, vz = (i / w - .5) * kier, (j / h - .5) * kier * h / w, -1.
            q = 2 * (vx * nx + vy * ny + vz * nz)
            rx, ry, rz = vx - q * nx, vy - q * ny, vz - q * nz
            d = math.sqrt(rx * rx + ry * ry + rz * rz)
            u = (math.atan2(rx, rz) / (2 * math.pi) + .5) * ew
            v = math.acos(max(-1., min(1., -ry / d))) / math.pi * (eh - 1.001)
            a, b = int(u), int(v)
            fu, fv = u - a, v - b
            a0, a1 = a % ew, (a + 1) % ew
            for c in range(3):
                out[j, i, c] = (E[b, a0, c] * (1 - fu) + E[b, a1, c] * fu) * (1 - fv) + (E[b + 1, a0, c] * (1 - fu) + E[b + 1, a1, c] * fu) * fv
    return out
