"""Trzy kreacje z wektorowego logo REKSIO Fight Team: neon, pas mistrzowski, sygnał na niebie.

Uruchomienie:  pip install pillow numpy scipy scikit-image resvg-py  &&  python niespodzianki.py [neon|pas|sygnal]
Kształt logo pochodzi wprost z ../../wektor/svg. Zmienia się tylko materiał: światło, metal, cień.
"""
import re
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, zoom

from zloz import N, SVG, TLA, render, zapisz

CZYSTE = (SVG / 'reksio_logo_czyste_ciemne-tlo.svg').read_text()


def maska(id_, k, x, y, bok, svg=CZYSTE):
    d = re.search(rf'<path id="{id_}"[^>]* d="([^"]+)"', svg)[1]
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {bok} {bok}">'
         f'<g transform="translate({x:.3f} {y:.3f}) scale({k:.6f})"><path d="{d}"/></g></svg>')
    return np.asarray(render(s, bok))[..., 3].astype('float32') / 255


def odl(m):
    """Odległość ze znakiem od krawędzi: dodatnia w środku kształtu."""
    b = m > .5
    return (distance_transform_edt(b) - distance_transform_edt(~b)).astype('float32')


def polowa(a):
    return a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, *a.shape[2:]).mean((1, 3))


def rozmyj(a, s):
    """Rozmycie Gaussa; duże promienie liczone w pomniejszeniu."""
    f = 8 if s > 40 else 4 if s > 14 else 1
    kan = a if a.ndim == 3 else a[..., None]
    out = []
    for i in range(kan.shape[2]):
        c = kan[..., i]
        if f > 1:
            h = c.shape[0] // f * f
            m = c[:h, :h].reshape(h // f, f, h // f, f).mean((1, 3))
            m = np.asarray(Image.fromarray(gaussian_filter(m, s / f, mode='nearest').astype('float32')).resize(c.shape[::-1], Image.BICUBIC))
        else:
            m = gaussian_filter(c, s, mode='nearest')
        out.append(m)
    r = np.stack(out, -1)
    return r if a.ndim == 3 else r[..., 0]


def tlo(plik):
    im = Image.open(TLA / plik).convert('RGB').resize((N, N), Image.LANCZOS)
    return np.asarray(im).astype('float32') / 255


def lin(a):
    return np.clip(a, 0, 1) ** 2.2


def srgb(a):
    return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype('uint8'))


def prog(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- neon
def neon():
    k = N * .76 / 1180
    q = 2 * k                                     # praca w podwójnej rozdzielczości
    x, y = N - 590 * q, N - 523 * q
    M = {i: maska(i, q, x, y, 2 * N) for i in ('tarcza', 'piesci-biale', 'piesci-czerwone', 'reksio', 'fight-team')}
    dR = odl(M['reksio'])

    def rura(d, r):                               # przekrój szklanej rurki: 1 w osi, 0 na krawędzi
        return np.sqrt(np.clip(1 - (d / (r * q)) ** 2, 0, 1))

    def kontur(d, w, r):
        return rura(d - w * q, r)

    tar = kontur(-odl(M['tarcza']), 15, 5.2) * (dR < -11 * q)
    czesci, _ = label(tar > 0)                    # bez okruchów rurki między literami
    tar *= (np.bincount(czesci.ravel()) > 700 * q)[czesci] & (czesci > 0)
    del czesci
    # ring: słupki, liny i skrzynia jako pojedyncze rurki prowadzone po osiach kształtów z logo
    lewy = ('M69.4 288V396 M145.2 303V377 M69.4 308.3H145.2 M69.4 341.5H145.2 M69.4 373.5H145.2'
            'M221 293L151 307L223 324.5L151 340.5L227 357L151 372'
            'M62 405L231 370 M235 393L131 410L242 434 M62 414V533L272 587L241 457Z')
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * N} {2 * N}"><g fill="none" stroke="#000" stroke-width=".9" stroke-linejoin="round" '
         f'transform="translate({x:.3f} {y:.3f}) scale({q:.6f})"><path d="{lewy}"/><path transform="translate(1180 0) scale(-1 1)" d="{lewy}"/></g></svg>')
    rin = rura(distance_transform_edt(np.asarray(render(s, 2 * N))[..., 3] < 128).astype('float32'), 3.1)
    rek = kontur(dR, 8, 3.9)
    fig = kontur(odl(M['fight-team']), 4.6, 2.5)
    bia = np.clip(odl(M['piesci-biale']) / (3.2 * q), 0, 1) ** .5
    cze = np.clip(odl(M['piesci-czerwone']) / (3.2 * q), 0, 1) ** .5
    cz = polowa(np.maximum.reduce([rin, rek, cze]))
    bi = polowa(np.maximum.reduce([tar, fig, bia]))
    del M

    czerw, zimny = np.array([1., .045, .03]), np.array([.62, .80, 1.])
    em = cz[..., None] * czerw + bi[..., None] * zimny * .8
    mur = lin(tlo('tlo_cegla-neon.jpg'))
    swiatlo = 1.5 * rozmyj(em, 26) + 3.2 * rozmyj(em, 90) + 4.2 * rozmyj(em, 260)
    obraz = mur * (.16 + 7.5 * swiatlo)
    obraz += .55 * rozmyj(em, 5) + .30 * rozmyj(em, 16) + .10 * rozmyj(em, 60)
    rdzen_c = cz[..., None] * (czerw * 1.5 + cz[..., None] ** 5 * np.array([.5, .75, .62]) * 1.2)
    rdzen_b = bi[..., None] * (zimny * 1.1 + bi[..., None] ** 3 * 1.1)
    obraz = obraz * (1 - np.clip(cz + bi, 0, 1)[..., None] * .8) + rdzen_c + rdzen_b
    return srgb(1 - np.exp(-1.25 * obraz))


# ---------------------------------------------------------------- pas mistrzowski
PAS_X, PAS_Y, PAS_R = .502, .4715, .292           # środek i promień pola na logo w tarczy pasa


def pas():
    baza = lin(tlo('tlo_pas-mistrzowski.jpg'))
    k = N * PAS_R / 582
    q = 2 * k
    W = 1500                                      # wycinek tarczy pasa, liczony w podwójnej rozdzielczości
    lewo, gora = round(N * PAS_X - W / 2), round(N * PAS_Y - W / 2)
    okno = np.s_[gora:gora + W, lewo:lewo + W]
    x, y = 2 * (N * PAS_X - lewo) - 590 * q, 2 * (N * PAS_Y - gora) - 532 * q
    D = {i: odl(maska(i, q, x, y, 2 * W)) for i in ('obwodka', 'tarcza', 'piesci-biale', 'piesci-czerwone', 'ring', 'reksio', 'fight-team')}
    blacha = zoom(rozmyj(baza, 45)[okno], (2, 2, 1), order=1)
    blacha = blacha / blacha.max() * .95
    szlif = gaussian_filter(np.random.default_rng(3).normal(size=(2 * W, 2 * W)).astype('float32'), (.8, 26))
    szlif = 1 + .05 * szlif / szlif.std()
    obraz = zoom(baza[okno], (2, 2, 1), order=1)
    L = np.array([-.55, -.66, .51], 'float32')

    def aa(d):
        return np.clip(d + .5, 0, 1)[..., None]

    def cien(d, dx, dy, s, moc):
        nonlocal obraz
        m = rozmyj(np.clip(d + .5, 0, 1), s)
        m = np.roll(m, (round(dy * q), round(dx * q)), (0, 1))
        obraz = obraz * (1 - moc * m[..., None])

    def zloto(d, faza, jasnosc=1.):
        """Złoto z zaokrągloną krawędzią szerokości faza (w jednostkach logo)."""
        nonlocal obraz
        t = np.clip(d / (faza * q), 0, 1)
        h = gaussian_filter(np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * faza * q, .35 * q)
        gy, gx = np.gradient(h)
        n = np.sqrt(gx * gx + gy * gy + 1)
        s = -gx / n * L[0] - gy / n * L[1] + L[2] / n
        rel = s - L[2]                            # 0 na płaskim, + ku światłu, - w cieniu
        kol = blacha * jasnosc * szlif[..., None]
        kol = kol * np.clip(1 + 2.0 * np.minimum(rel, 0), .10, 1)[..., None]
        kol = kol + np.clip(rel, 0, 1)[..., None] ** 1.1 * np.array([1.25, .92, .42]) * 1.5
        kol = kol + (np.clip(s, 0, 1) ** 28)[..., None] * np.array([1., .93, .75]) * .9
        a = aa(d)
        obraz = obraz * (1 - a) + kol * a

    def emalia(d, kolor):
        """Błyszcząca emalia z cieniem od złotej ramki i miękkim odblaskiem."""
        nonlocal obraz
        yy, xx = np.mgrid[0:2 * W, 0:2 * W].astype('float32') / (2 * W)
        odb = np.exp(-((xx + .55 * yy - .62) / .075) ** 2) * .55 + np.exp(-((xx + .55 * yy - .98) / .03) ** 2) * .22
        ram = np.roll(rozmyj(np.clip(.5 - d, 0, 1), 2.6 * q), (round(2.4 * q), round(2 * q)), (0, 1))
        kol = np.array(kolor) * (1 - .75 * np.clip(ram * 1.3, 0, 1))[..., None] + odb[..., None] * np.array([.10, .095, .09]) * (1 - ram)[..., None]
        a = aa(d)
        obraz = obraz * (1 - a) + kol * a

    CZERW, CZARN = (.50, .008, .012), (.006, .006, .007)
    cien(np.maximum(D['obwodka'], D['ring']), 7, 9, 7 * q, .72)
    zloto(D['ring'] + 2.2 * q, 3.2, 1.05)
    emalia(D['ring'] - 1.6 * q, CZERW)
    cien(D['obwodka'], 4, 5, 4 * q, .6)
    zloto(D['obwodka'], 9, 1.12)
    emalia(D['tarcza'] + 2 * q, CZARN)
    zloto(D['piesci-biale'] + .6 * q, 3, 1.35)
    emalia(D['piesci-czerwone'] + .8 * q, (.72, .012, .015))
    cien(D['reksio'] + 4 * q, 6, 8, 5 * q, .78)
    zloto(D['reksio'] + 4.6 * q, 5.2, 1.18)
    emalia(D['reksio'] - 1.6 * q, CZERW)
    cien(D['fight-team'] + 2.6 * q, 3, 4, 3 * q, .6)
    zloto(D['fight-team'] + 2.8 * q, 3, 1.18)
    emalia(D['fight-team'] - .2 * q, CZARN)
    baza[okno] = polowa(obraz)
    return srgb(baza)


# ---------------------------------------------------------------- sygnał na niebie
def sygnal():
    b = lin(tlo('tlo_miasto-noca.jpg'))
    yy, xx = np.mgrid[0:N, 0:N].astype('float32') / N
    dol = .06                                     # miasto niżej, więcej nieba nad wzgórzami
    b = np.pad(b, ((round(dol * N), 0), (0, 0), (0, 0)), mode='reflect')[:N]
    jas = b.mean(-1)
    fakt = gaussian_filter(np.clip(jas / (rozmyj(jas, 80) + 1e-3), .35, 1.9), 1.2)     # faktura chmur
    # krąg światła, a logo jako cień w reflektorze
    cx, cy, r = .5, .345, .305
    fala = rozmyj(fakt, 18) - 1
    d = np.hypot(xx - cx, yy - cy) / r + .10 * fala
    krag = prog(1.08, .86, d) * (1.02 - .34 * np.clip(d, 0, 1) ** 2)
    k = N * r * .86 / 582
    svg = (SVG / 'reksio_logo_mono_czarny.svg').read_text()
    cienlogo = np.maximum.reduce([maska(i, k, N * cx - 590 * k, N * cy - 532 * k, N, svg) for i in ('ring', 'tarcza', 'reksio', 'fight-team')])
    cienlogo = gaussian_filter(cienlogo, 1.8)
    kol = np.array([.86, .94, 1.])
    chm = np.clip(.66 + .75 * (fakt - 1), .16, 1.2)
    ziemia = prog(.62 + dol, .67 + dol, yy)       # wzgórza i miasto nie łapią światła z chmur
    obraz = b * (.72 + .28 * ziemia)[..., None] * (1 - .45 * krag * cienlogo)[..., None]
    obraz += (krag * (1 - .985 * cienlogo) * chm)[..., None] * kol
    poswiata = rozmyj(krag, 170) * (1 - prog(1.05, .85, d)) * (1 - ziemia)
    obraz += poswiata[..., None] * kol * .045 * fakt[..., None]
    # snop światła: jasny u źródła, niknący ku chmurom
    sx, sy = SYG
    ax, ay = cx - sx, cy - sy
    dl = np.hypot(ax, ay)
    wzdl = ((xx - sx) * ax + (yy - sy) * ay) / dl
    wpop = ((xx - sx) * ay - (yy - sy) * ax) / dl
    t = np.clip(wzdl / dl, 0, 1)
    pol = .004 + (r * .80 - .004) * t
    snop = np.exp(-(np.abs(wpop) / pol) ** 3.2 * 1.3) * (wzdl > 0) * (.0085 / (t + .024) + .075 * (1 - .35 * t)) * (1 - prog(1.08, .86, d))
    snop = gaussian_filter(snop, 1.5) * np.clip(.85 + .3 * (fakt - 1) * (1 - ziemia), .5, 1.3)
    obraz += snop[..., None] * kol + np.exp(-np.hypot(xx - sx, yy - sy) / .006)[..., None] * kol * .8
    g = np.random.default_rng(5).normal(size=(N, N, 1)).astype('float32') * .010
    return srgb((np.clip(1 - np.exp(-1.7 * obraz), 0, 1) ** (1 / 2.2) + g).clip(0, 1) ** 2.2)


SYG = (.127, .772)                                # źródło światła: zamek na wzgórzu

if __name__ == '__main__':
    ktore = sys.argv[1:] or ['neon', 'pas', 'sygnal']
    for n, f, nazwa in (('neon', neon, '16-neon'), ('pas', pas, '17-pas-mistrzowski'), ('sygnal', sygnal, '18-sygnal')):
        if n in ktore:
            zapisz(f(), f'reksio_logo_tlo-{nazwa}')
