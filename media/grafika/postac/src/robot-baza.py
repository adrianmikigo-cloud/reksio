"""Buduje bazę wektorową z twarzy robota (Freepik, zrodla/Robot face-bro.svg).

Uruchomienie:  python robot-baza.py
Wyjście:
  ../robot-baza-kolor.svg  – tylko twarz, tło przezroczyste, barwy klubu:
                             mięta #92E3A9 -> czerwień #DA2E2E,
                             granat #263238 -> czerń #1B1B1B, biel bez zmian.
  ../robot-baza-mono.svg   – jeden kolor #1B1B1B; białe płaty stają się
                             wycięciami (elementy białe usuwane).

Usunięte: grupa tła (plama) oraz dekoracje Graphics/Texts – baza ma być
samą twarzą, gotową do dalszych modyfikacji. Dekoracje da się dokładać
ponownie z oryginału.
"""
import copy
import re
from pathlib import Path
from xml.etree import ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)

TU = Path(__file__).resolve().parent
ZRODLO = TU.parent / 'zrodla' / 'Robot face-bro.svg'
WYJSCIE = TU.parent

KOLOR = {'#92e3a9': '#DA2E2E', '#263238': '#1B1B1B', '#fff': '#FFFFFF', '#ffffff': '#FFFFFF', '#000': '#1B1B1B'}


def q(tag):
    return f'{{{NS}}}{tag}'


def znajdz_gruppe(root, id_):
    for g in root.iter(q('g')):
        if g.get('id') == id_:
            return g
    raise ValueError(f'brak grupy {id_}')


def przebarw(elem, mapa):
    """Zamienia fill/stroke w atrybutach style i prezentacji według mapy."""
    for attr in ('style', 'fill', 'stroke'):
        v = elem.get(attr)
        if not v:
            continue
        def zamien(m):
            hexv = m.group(1).lower()
            return m.group(0).replace(m.group(1), mapa.get(hexv, m.group(1)))
        elem.set(attr, re.sub(r'(?:fill|stroke):(#[0-9a-fA-F]{3,8})', zamien, v)
                        if attr == 'style' else mapa.get(v.lower(), v))


def przebarw_drzewo(grupa, mapa):
    for e in grupa.iter():
        przebarw(e, mapa)


def mono(grupa):
    """Jeden kolor; białe elementy usuwane (wycięcia), kontury zachowane."""
    def odwiedz(el):
        for dziecko in list(el):
            styl = dziecko.get('style', '') or ''
            fill = dziecko.get('fill', '') or ''
            m = re.search(r'fill:(#[0-9a-fA-F]{3,8})', styl)
            if (m and m.group(1).lower() in ('#fff', '#ffffff')) or fill.lower() in ('#fff', '#ffffff'):
                el.remove(dziecko)
            else:
                przebarw(dziecko, {'#92e3a9': '#1B1B1B', '#263238': '#1B1B1B', '#000': '#1B1B1B'})
                odwiedz(dziecko)
    odwiedz(grupa)


def zapis(grupa, nazwa, tytul):
    svg = ET.Element(q('svg'), {
        'viewBox': '0 0 500 500',
        'role': 'img', 'aria-label': tytul,
    })  # xmlns dokleja ET.register_namespace('', NS) przy serializacji
    ET.SubElement(svg, q('title')).text = tytul
    svg.append(grupa)
    ET.indent(svg, space='  ')
    (WYJSCIE / nazwa).write_text(ET.tostring(svg, encoding='unicode'), encoding='utf-8')
    print('zapisano:', WYJSCIE / nazwa)


def main():
    tree = ET.parse(ZRODLO)
    root = tree.getroot()

    kolor = copy.deepcopy(znajdz_gruppe(root, 'freepik--robot-face--inject-2'))
    kolor.set('id', 'twarz')
    przebarw_drzewo(kolor, KOLOR)
    zapis(kolor, 'robot-baza-kolor.svg', 'Robot – baza kolor')

    jednokolor = copy.deepcopy(znajdz_gruppe(root, 'freepik--robot-face--inject-2'))
    jednokolor.set('id', 'twarz')
    mono(jednokolor)
    zapis(jednokolor, 'robot-baza-mono.svg', 'Robot – baza jeden kolor')


if __name__ == '__main__':
    main()
