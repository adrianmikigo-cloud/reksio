"""Składa wektorowe logo REKSIO Fight Team z tłami.

Uruchomienie:  pip install pillow numpy scipy scikit-image resvg-py  &&  python zloz.py
Logo jest renderowane wprost z ../../wektor/svg, bez zmiany kolorów i kształtu.
"""
import io
import math
import re
from pathlib import Path

import numpy as np
import resvg_py
from PIL import Image
from scipy.ndimage import gaussian_filter
from skimage.measure import approximate_polygon, find_contours

TU = Path(__file__).resolve().parent
OUT = TU.parent
SVG = OUT.parent / 'wektor' / 'svg'
TLA = OUT.parents[2] / 'tla-i-tekstury'
N = 2160                      # bok gotowej grafiki w px

CIEMNE = 'reksio_logo_primary_ciemne-tlo'
JASNE = 'reksio_logo_primary_kolor'
BIALE = 'reksio_logo_mono_bialy'
CZARNE = 'reksio_logo_mono_czarny'


def render(svg, w):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))).convert('RGBA')


def polozenie(szer, srodek_y):
    """Skala i przesunięcie logo: oś tarczy w połowie szerokości, środek na srodek_y."""
    k = N * szer / 1180
    return k, N / 2 - 590 * k, N * srodek_y - 523 * k


def przygas(tlo, ile, cy, rx, ry):
    """Łagodnie przyciemnia samo tło pod logo (elipsa), logo zostaje bez zmian."""
    y, x = np.mgrid[0:N, 0:N] / N
    d = np.sqrt(((x - .5) / rx) ** 2 + ((y - cy) / ry) ** 2)
    m = 1 - ile * np.clip(1.25 - d, 0, 1) ** .8
    return Image.fromarray((np.asarray(tlo) * m[..., None]).clip(0, 255).astype('uint8'))


def foto(plik, logo, szer, cy, gasniecie=None):
    tlo = Image.open(TLA / plik).convert('RGB').resize((N, N), Image.LANCZOS)
    if gasniecie:
        tlo = przygas(tlo, *gasniecie)
    k, x, y = polozenie(szer, cy)
    znak = render((SVG / f'{logo}.svg').read_text(), round(1180 * k))
    tlo = tlo.convert('RGBA')
    tlo.alpha_composite(znak, (round(x), round(y)))
    return tlo.convert('RGB')


def wektor(tlo_svg, logo, szer, cy, tytul):
    k, x, y = polozenie(szer, cy)
    sciezki = re.sub(r'<title>.*?</title>', '', re.search(r'<svg[^>]*>(.*)</svg>', (SVG / f'{logo}.svg').read_text(), re.S)[1]).strip()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" role="img" aria-label="{tytul}"><title>{tytul}</title>\n'
            f'<g id="tlo">{tlo_svg}</g>\n<g id="logo" transform="translate({x:.2f} {y:.2f}) scale({k:.5f})">\n{sciezki}\n</g></svg>\n')


def promienie(cy, ile=22):
    c, r = N / 2, N * 1.2
    kliny = ''
    for i in range(ile):
        a, b = (2 * math.pi * (i + s) / ile - math.pi / 2 for s in (-.25, .25))
        kliny += f'M{c:g} {cy:g}L{c + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}L{c + r * math.cos(b):.1f} {cy + r * math.sin(b):.1f}Z'
    return (f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{c:g}" cy="{cy:g}" r="{N * .78:g}">'
            '<stop offset="0" stop-color="#5A1216"/><stop offset=".45" stop-color="#2A0D10"/><stop offset="1" stop-color="#0E0F11"/></radialGradient>'
            f'<radialGradient id="p" gradientUnits="userSpaceOnUse" cx="{c:g}" cy="{cy:g}" r="{N * .8:g}">'
            '<stop offset="0" stop-color="#8E1A20" stop-opacity="0"/><stop offset=".4" stop-color="#8E1A20" stop-opacity=".55"/><stop offset="1" stop-color="#8E1A20" stop-opacity=".25"/></radialGradient></defs>'
            f'<path fill="url(#g)" d="M0 0H{N}V{N}H0Z"/><path fill="url(#p)" d="{kliny}"/>')


def raster(krok=46, tlo='#FFFFFF'):
    s, d = krok / math.sqrt(2), ''
    n = int(N / s) + 2
    for i in range(n):
        for j in range(n):
            if (i + j) % 2:
                continue
            x, y = i * s, j * s
            t = abs(x - y) / N          # 0 na przekątnej, 1 w lewym dolnym i prawym górnym rogu
            r = krok * .60 * max(0, (t - .56) / .44) ** .75
            if r > 1.2:
                d += f'M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0Z'
    return f'<path fill="{tlo}" d="M0 0H{N}V{N}H0Z"/><path fill="#DA2E2E" d="{d}"/>'


def plamy(ziarno, prog, sy, sx, waga=None, m=540):
    """Miękkie plamy z wygładzonego szumu, zamienione na krzywe."""
    a = gaussian_filter(np.random.default_rng(ziarno).normal(size=(m, m)), (sy, sx), mode='wrap')
    a = a / a.std()
    if waga is not None:
        a = a + waga
    a = np.pad(a, 1, constant_values=-9)
    d = ''
    for c in find_contours(a, prog):
        c = approximate_polygon(c, .55)[:-1, ::-1] * (N + 24) / m - 12
        if len(c) < 5:
            continue
        s = (c + np.roll(c, -1, 0)) / 2     # środki boków = węzły, wierzchołki = punkty kontrolne
        d += f'M{s[-1][0]:.0f} {s[-1][1]:.0f}' + ''.join(f'Q{p[0]:.0f} {p[1]:.0f} {q[0]:.0f} {q[1]:.0f}' for p, q in zip(c, s)) + 'Z'
    return d


def moro():
    y, x = np.mgrid[0:540, 0:540] / 540 - .5
    brzeg = np.clip(np.hypot(x / .62, y / .60), 0, 1.3) * 3.4 - 3.5      # czerwień tylko przy krawędziach
    return (f'<path fill="#17191B" d="M0 0H{N}V{N}H0Z"/>'
            f'<path fill="#25282B" fill-rule="evenodd" d="{plamy(4, .15, 13, 24)}"/>'
            f'<path fill="#0C0D0E" fill-rule="evenodd" d="{plamy(11, .75, 10, 19)}"/>'
            f'<path fill="#34383C" fill-rule="evenodd" d="{plamy(23, 1.05, 8, 15)}"/>'
            f'<path fill="#741A1F" fill-rule="evenodd" d="{plamy(31, .8, 9, 17, brzeg)}"/>')


def zapisz(im, nazwa):
    im.save(OUT / f'{nazwa}.jpg', quality=93, subsampling=0, optimize=True, dpi=(300, 300))


if __name__ == '__main__':
    zapisz(foto('tlo_ring-reflektory.jpg', CIEMNE, .66, .455), 'reksio_logo_tlo-01-ring')
    zapisz(foto('tlo_dym-czerwony.jpg', CIEMNE, .70, .44, (.75, .44, .42, .36)), 'reksio_logo_tlo-02-dym')
    zapisz(foto('tlo_cegla-czarna.jpg', CIEMNE, .76, .50), 'reksio_logo_tlo-03-cegla')
    zapisz(foto('tlo_skora-czarna.jpg', CIEMNE, .76, .475), 'reksio_logo_tlo-04-skora')
    zapisz(foto('tlo_beton-jasny.jpg', JASNE, .78, .50), 'reksio_logo_tlo-05-beton')
    zapisz(foto('tlo_plotno-czerwone.jpg', BIALE, .74, .50), 'reksio_logo_tlo-06-plotno')
    zapisz(foto('tlo_flaga-bialo-czerwona.jpg', CZARNE, .74, .50), 'reksio_logo_tlo-09-flaga')
    zapisz(foto('tlo_asfalt-mokry.jpg', CIEMNE, .72, .50, (.45, .50, .46, .42)), 'reksio_logo_tlo-10-asfalt')
    zapisz(foto('tlo_marmur-czarny.jpg', CIEMNE, .70, .47), 'reksio_logo_tlo-11-marmur')
    zapisz(foto('tlo_pedzel-czerwony.jpg', JASNE, .72, .50), 'reksio_logo_tlo-12-pedzel')
    zapisz(foto('tlo_burza.jpg', CIEMNE, .66, .46), 'reksio_logo_tlo-13-burza')
    zapisz(foto('tlo_stal-iskry.jpg', CIEMNE, .72, .47, (.40, .47, .45, .42)), 'reksio_logo_tlo-14-stal')
    for nazwa, tlo, logo, szer, cy, tytul in (
            ('reksio_logo_tlo-07-promienie', promienie(N * .455), CIEMNE, .76, .50, 'REKSIO Fight Team na tle z promieniami'),
            ('reksio_logo_tlo-08-raster', raster(tlo='#DCDEE1'), JASNE, .76, .50, 'REKSIO Fight Team na jasnoszarym tle z rastrem'),
            ('reksio_logo_tlo-15-moro', moro(), CIEMNE, .76, .50, 'REKSIO Fight Team na ciemnym moro')):
        s = wektor(tlo, logo, szer, cy, tytul)
        (OUT / f'{nazwa}.svg').write_text(s)
        zapisz(render(s, N).convert('RGB'), nazwa)
