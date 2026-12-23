"""Generuje wektor (SVG) z rastrowego logo REKSIO Fight Team.

Uruchomienie:  pip install pillow numpy scipy scikit-image resvg-py  &&  python trace.py
Wejście:  ../../anton-overlay/ReksioLogo-source.jpg   (1290x1291 px)
Wyjście:  ../trace/reksio_znak_trace.svg  +  PNG 2000 px + podsumowanie QA w stdout.

Metoda (ta sama zasada co ręczne przerysowanie, tylko automatyczna):
  1. Segmentacja po chromancji: czerwień / czerń / biel. Szarości (pasek,
     poświata, blade stare „FIGHT TEAM") są odrzucane jako przezroczystość.
  2. Usunięcie drobnych składników (grunge, kropki faktury).
  3. Kontury z skimage.measure.find_contours, uproszczenie
     approximate_polygon, zamiana na krzywe Q (środki boków = węzły,
     wierzchołki = punkty kontrolne) — jak w zloz.py:plamy().
  4. Warstwy nazywane heurystyką z położenia składnika:
     tarcza / ring / reksio / akcenty / piesci-biale.
     Kolejność rysowania: czarne -> czerwone -> białe (liczbowe „dziury"
     liter i światła na pięściach lądują na wierzchu).
Uwaga: to wersja automatyczna v1 — zaokrąglone narożniki liter, brak
napisu FIGHT TEAM (ten pochodzi z osobnych obrysów Antona). Do druku i
haftu nadal używać ręcznie przerysowanych plików w ../svg/.
"""
import io
import sys
from pathlib import Path

import numpy as np
import resvg_py
from PIL import Image
from scipy import ndimage as ndi
from skimage.measure import approximate_polygon, find_contours

TU = Path(__file__).resolve().parent
ZRODLO = TU.parents[1] / 'anton-overlay' / 'ReksioLogo-source.jpg'
WYJSCIE = TU.parent / 'trace'
WYJSCIE.mkdir(parents=True, exist_ok=True)

KOLORY = {'czerwien': '#DA2E2E', 'czerni': '#1B1B1B', 'biel': '#FFFFFF'}
TOL = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0     # tolerancja uproszczenia [px]
MIN_POW = 25                                               # minimalny składnik [px]


def segmentuj(rgb):
    """Maski trzech klas logo; wszystko inne (szarości) = przezroczystość."""
    r, g, b = (rgb[..., i].astype(np.int16) for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    czerwien = (r > 90) & (r - np.maximum(g, b) > 40)
    czerni = mx < 90
    biel = (mn > 200) & ((mx - mn) < 40)
    return {'czerwien': czerwien, 'czerni': czerni, 'biel': biel}


def czysc(maska, odrzucaj_tlo=False):
    """Usuwa składniki mniejsze niż MIN_POW; zwraca (czysta_maska, [(etykieta, rozmiar, (x0, y0, x1, y1))]).
    Przy odrzucaj_tlo=True spada też składnik dotykający krawędzi obrazu (tło, np. biały papier)."""
    lab, n = ndi.label(maska)
    if n == 0:
        return maska, []
    rozmiary = ndi.sum(maska, lab, range(1, n + 1))
    slajsy = ndi.find_objects(lab, max_label=n)
    czysta = np.zeros_like(maska)
    skrzynki = []
    for i, rozm in enumerate(rozmiary, start=1):
        sl = slajsy[i - 1]
        dotyka_krawedzi = sl[1].start == 0 or sl[0].start == 0 or sl[1].stop == maska.shape[1] or sl[0].stop == maska.shape[0]
        if rozm >= MIN_POW and not (odrzucaj_tlo and dotyka_krawedzi):
            czysta |= lab == i
            skrzynki.append((i, rozm, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    return czysta, skrzynki


def krzywa(kontur):
    """Kontur (y, x) -> ścieżka Q: środki boków = węzły, wierzchołki = punkty kontrolne."""
    c = approximate_polygon(kontur, TOL)[:-1]            # bez powtórzonego końca
    if len(c) < 4:
        return ''
    c = c[:, ::-1]                                        # (x, y)
    s = (c + np.roll(c, -1, axis=0)) / 2
    return (f'M{s[-1][0]:.1f} {s[-1][1]:.1f}'
            + ''.join(f'Q{p[0]:.1f} {p[1]:.1f} {q[0]:.1f} {q[1]:.1f}' for p, q in zip(c, s))
            + 'Z')


def kontury_skladnika(maska):
    d = ''
    for k in find_contours(maska.astype(np.float32), 0.5):
        d += krzywa(k)
    return d


def nazwij(klasa, rozm, skrzynka, W, H, najwiekszy_czarny):
    x0, y0, x1, y1 = skrzynka
    cx, cy = (x0 + x1) / 2 / W, (y0 + y1) / 2 / H
    if klasa == 'czerni':
        return 'tarcza' if rozm == najwiekszy_czarny else 'czerni-inne'
    if klasa == 'czerwien':
        if cy > 0.58:
            return 'reksio'
        if cx < 0.22 or cx > 0.78:
            return 'ring'
        return 'akcenty'
    return 'piesci-biale'


def main():
    im = Image.open(ZRODLO).convert('RGB')
    W, H = im.size
    rgb = np.asarray(im)
    maski = segmentuj(rgb)

    warstwy = {}            # id -> (kolor, [ścieżki])
    punkty = []
    oceniane = np.zeros((H, W), dtype=bool)          # piksele logo po oczyszczeniu (do QA)
    oceniane_klasa = np.full((H, W), '', dtype='<U8')
    for klasa, maska in maski.items():
        czysta, skrzynki = czysc(maska, odrzucaj_tlo=(klasa == 'biel'))
        oceniane |= czysta
        oceniane_klasa[czysta] = klasa
        lab, _n = ndi.label(maska)
        najwiekszy = max((r for _, r, _ in skrzynki), default=0) if klasa == 'czerni' else 0
        for etykieta, rozm, skrzynka in skrzynki:
            d = kontury_skladnika(lab == etykieta)
            if not d:
                continue
            nazwa = nazwij(klasa, rozm, skrzynka, W, H, najwiekszy)
            warstwy.setdefault(nazwa, (KOLORY[klasa], []))[1].append(d)
            punkty.append(skrzynka)

    # przycięcie do ramki zawartości + margines
    x0 = max(0, min(p[0] for p in punkty) - 6)
    y0 = max(0, min(p[1] for p in punkty) - 6)
    x1 = min(W, max(p[2] for p in punkty) + 6)
    y1 = min(H, max(p[3] for p in punkty) + 6)

    kolej = ['tarcza', 'czerni-inne', 'ring', 'akcenty', 'reksio', 'piesci-biale']
    czesci = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1-x0} {y1-y0}" '
              f'role="img" aria-label="REKSIO Fight Team – znak (auto-trace)"><title>REKSIO Fight Team – znak</title>']
    for nazwa in kolej:
        if nazwa in warstwy:
            kolor, sciezki = warstwy[nazwa]
            czesci.append(f'<path id="{nazwa}" fill="{kolor}" d="{"".join(sciezki)}"/>')
    svg = '\n'.join(czesci) + '\n</svg>\n'

    (WYJSCIE / 'reksio_znak_trace.svg').write_text(svg, encoding='utf-8')
    png = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=2000)))).convert('RGBA')
    png.save(WYJSCIE / 'reksio_znak_trace_2000px.png')

    # QA: render w rozmiarze źródła i porównanie klasyfikacji pikseli (tylko logo)
    render = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(
        svg_string=svg, width=x1 - x0, height=y1 - y0)))).convert('RGBA')
    pelny = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pelny.alpha_composite(render, (x0, y0))
    klasy = np.full((H, W), '', dtype='<U8')
    for nazwa, m in segmentuj(np.asarray(pelny.convert('RGB'))).items():
        klasy[m & (np.asarray(pelny)[..., 3] > 128)] = nazwa
    zdefiniowane = oceniane
    zgodne = np.sum((klasy == oceniane_klasa) & zdefiniowane)
    print(f'SVG: {len(svg)} B, warstwy: {list(warstwy)}')
    print(f'Ramka: {x1-x0}x{y1-y0} px (źródło {W}x{H}), tolerancja {TOL} px')
    print(f'QA: {zgodne / zdefiniowane.sum() * 100:.1f}% pikseli logo w tej samej klasie koloru '
          f'({zgodne:,}/{zdefiniowane.sum():,})')
    print(f'Wyjście: {WYJSCIE / "reksio_znak_trace.svg"}')


if __name__ == '__main__':
    main()
