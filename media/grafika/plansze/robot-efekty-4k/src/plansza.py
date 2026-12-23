"""Jedna plansza 4K z wieloma efektami na głowie robota.

Uruchomienie:  pip install pillow numpy resvg-py opencv-python-headless  &&  python plansza.py
Wyjście:  ../robot-efekty-4k.png  (3840x2160)  +  .jpg

Głowa: robot-glowa.svg (tylko głowa, baza kolor). Efekty policzone w kodzie
z maski i transformacji odległościowej: neon, złoty relief, hologram,
glitch RGB, stal, mono. Litery: DejaVu Bold skondensowane, chroma-split,
obrys i poświata.
"""
import io
import math
import random
from pathlib import Path

import cv2
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont

W, H = 3840, 2160
TU = Path(__file__).resolve().parent
WYJSCIE = TU.parent
SVG = (TU.parents[3] / 'grafika' / 'postac' / 'robot-glowa.svg').read_text(encoding='utf-8')
CZCIONKA = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def render(svg, w):
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))).convert('RGBA'))


def rozmyj(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def odl_z_maski(m):
    b = (m > 0.5).astype(np.uint8)
    return cv2.distanceTransform(b, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) \
        - cv2.distanceTransform(1 - b, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)


def tekst(napis, rozmiar, kolor, stroke=0, stroke_kolor=None, kondens=0.72):
    """Bold, skondensowany napis jako RGBA (przezroczyste tło)."""
    cz = ImageFont.truetype(CZCIONKA, rozmiar)
    tmp = Image.new('RGBA', (10, 10))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), napis, font=cz, stroke_width=stroke)
    img = Image.new('RGBA', (bbox[2] - bbox[0] + 4, bbox[3] - bbox[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((-bbox[0] + 2, -bbox[1] + 2), napis, font=cz, fill=kolor,
                             stroke_width=stroke, stroke_fill=stroke_kolor)
    if kondens != 1.0:
        img = img.resize((int(img.width * kondens), img.height), Image.LANCZOS)
    return img


def napisz(tlo, napis, x, y, rozmiar, kolor, stroke=0, stroke_kolor=None, kondens=0.72):
    im = tekst(napis, rozmiar, kolor, stroke, stroke_kolor, kondens)
    tlo.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


# ------------------------------------------------------------------ efekty głowy
def efekt_neon(spr, migot=0.95):
    m = (spr[..., 3] > 127).astype(np.float32)
    o = odl_z_maski(m)
    krawedz = ((o >= -4) & (o <= 4)).astype(np.float32)
    sw = np.clip(rozmyj(krawedz, 18) * 0.5 + krawedz * migot, 0, 1)
    rgb = np.zeros(spr.shape[:2] + (3,), dtype=np.float32)
    rgb[..., 0] = sw
    rgb[..., 1] = sw * 0.16
    rgb[..., 2] = sw * 0.16
    rgb += (spr[..., :3].astype(np.float32) / 255 * 0.55) * m[..., None]
    alfa = np.clip(m + sw * 0.7, 0, 1)
    rgba = np.dstack([np.clip(rgb, 0, 1) * 255, alfa * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def efekt_pas(spr):
    m = (spr[..., 3] > 127).astype(np.float32)
    o = odl_z_maski(m)
    sw = np.clip(o / 70.0, -1, 1)
    kol = spr[..., :3].astype(np.float32) / 255
    lum = 0.299 * kol[..., 0] + 0.587 * kol[..., 1] + 0.114 * kol[..., 2]
    zloto = np.array([0.82, 0.62, 0.24]) * (0.6 + 0.4 * sw[..., None]) * (0.72 + 0.28 * lum[..., None])
    obrys = ((np.abs(o) < 3) & (m > 0)).astype(np.float32)
    rgb = zloto * m[..., None] + np.array([0.15, 0.11, 0.04]) * obrys[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 1) * 255, m * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def efekt_hologram(spr):
    m = (spr[..., 3] > 127).astype(np.float32)
    yy = np.arange(spr.shape[0])[:, None]
    skan = np.where((yy % 7) < 2, 0.55, 1.0).astype(np.float32)
    grad = np.linspace(0.35, 1.0, spr.shape[0])[:, None]
    kol = spr[..., :3].astype(np.float32) / 255
    lum = 0.299 * kol[..., 0] + 0.587 * kol[..., 1] + 0.114 * kol[..., 2]
    cyan = np.array([0.2, 0.9, 1.0])[None, None, :] * grad[..., None] * skan[..., None] * (0.55 + 0.45 * lum[..., None])
    rgb = cyan * m[..., None]
    glow = rozmyj(m, 14)
    rgb += glow[..., None] * np.array([0.05, 0.35, 0.45])
    rgba = np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(m + glow * 0.5, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def efekt_glitch(spr, ziarno=7):
    r = random.Random(ziarno)
    a = spr.astype(np.int16)
    a[..., 0] = np.roll(a[..., 0], 14, axis=1)
    a[..., 2] = np.roll(a[..., 2], -14, axis=1)
    for _ in range(7):
        y0, h = r.randint(0, spr.shape[0] - 50), r.randint(14, 55)
        a[y0:y0 + h] = np.roll(a[y0:y0 + h], r.randint(-26, 26), axis=1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def efekt_stal(spr):
    m = (spr[..., 3] > 127).astype(np.float32)
    o = odl_z_maski(m)
    grad = np.linspace(0.45, 0.9, spr.shape[0])[:, None]
    kol = spr[..., :3].astype(np.float32) / 255
    lum = 0.299 * kol[..., 0] + 0.587 * kol[..., 1] + 0.114 * kol[..., 2]
    szary = np.array([0.6, 0.65, 0.72])[None, None, :] * grad[..., None] * (0.6 + 0.4 * lum[..., None])
    goraco = ((np.abs(o) < 3) & (m > 0)).astype(np.float32)
    rgb = szary * m[..., None] + np.array([1.0, 0.45, 0.12]) * (goraco * rozmyj(goraco, 6) * 2.4)[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 1) * 255, m * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def efekt_mono(spr):
    m = (spr[..., 3] > 127).astype(np.float32)
    kol = spr[..., :3].astype(np.float32) / 255
    lum = 0.299 * kol[..., 0] + 0.587 * kol[..., 1] + 0.114 * kol[..., 2]
    rgb = np.where((lum > 0.5)[..., None], np.array([1.0, 1.0, 1.0]), np.array([0.09, 0.09, 0.09])) * m[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 1) * 255, m * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def efekt_magentowy(spr):
    m = (spr[..., 3] > 127).astype(np.float32)
    o = odl_z_maski(m)
    wew = np.array([0.35, 0.05, 0.45]) * m[..., None]
    krawedz = ((np.abs(o) < 4.5)).astype(np.float32)
    sw = np.clip(rozmyj(krawedz, 16) * 0.5 + krawedz, 0, 1)
    rgb = wew + np.array([1.0, 0.15, 0.85]) * sw[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(m + sw * 0.7, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


# ------------------------------------------------------------------ plansza
def main():
    hero = render(SVG, 1250)
    hero_neon = efekt_neon(hero, migot=1.0)

    tlo = Image.new('RGB', (W, H), (11, 12, 14))
    d = ImageDraw.Draw(tlo, 'RGBA')
    for x in range(0, W, 120):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=2)
    for y in range(0, H, 120):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=2)
    # poświata centralna
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.clip(1 - np.sqrt(((xx - W * 0.32) / (W * 0.35)) ** 2 + ((yy - H * 0.52) / (H * 0.4)) ** 2), 0, 1) ** 2
    arr = np.asarray(tlo).astype(np.float32)
    arr[..., 0] += 90 * glow
    arr[..., 1] += 10 * glow
    arr[..., 2] += 12 * glow
    tlo = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

    # nagłówek: chroma-split + biel
    for przes, kol in [(-14, (255, 42, 42, 255)), (14, (42, 230, 255, 255))]:
        im = tekst('ROBOT', 620, kol, kondens=0.68)
        tlo.alpha_composite(im, (int(W / 2 - im.width / 2 + przes), 150))
    im = tekst('ROBOT', 620, (255, 255, 255, 255), stroke=10, stroke_kolor=(20, 20, 22, 255), kondens=0.68)
    tlo.alpha_composite(im, (int(W / 2 - im.width / 2), 150))
    # podtytuł
    im = tekst('REKSIO FIGHT TEAM', 150, (255, 255, 255, 255), stroke=4, stroke_kolor=(218, 46, 46, 255), kondens=0.78)
    tlo.alpha_composite(im, (int(W / 2 - im.width / 2), 620))

    # bohater z lewej (na poświacie)
    tlo.alpha_composite(hero_neon, (280, 760))

    # kafelki z prawej: 2 kolumny x 3 wiersze
    spr = render(SVG, 520)
    warianty = [
        ('ZŁOTY RELIEF', efekt_pas(spr)),
        ('HOLOGRAM', efekt_hologram(spr)),
        ('GLITCH RGB', efekt_glitch(spr, 7)),
        ('CHROM / STAL', efekt_stal(spr)),
        ('MONO', efekt_mono(spr)),
        ('MAGENTA NEON', efekt_magentowy(spr)),
    ]
    for i, (etykieta, im) in enumerate(warianty):
        kol, wiersz = i % 2, i // 2
        x = 2050 + kol * 660
        y = 800 + wiersz * 460
        tlo.alpha_composite(im, (x, y))
        napisz(tlo, etykieta, x + 260, y + im.height + 48, 44, (230, 230, 232, 255),
               stroke=2, stroke_kolor=(218, 46, 46, 255), kondens=0.8)

    # slogan pod nagłówkiem
    im = tekst('WIELU EFEKTÓW • JEDNA GŁOWA • CZYSTY WEKTOR', 58, (200, 200, 204, 255), kondens=0.8)
    tlo.alpha_composite(im, (int(W / 2 - im.width / 2), 712))

    tlo.save(WYJSCIE / 'robot-efekty-4k.png')
    tlo.convert('RGB').save(WYJSCIE / 'robot-efekty-4k.jpg', quality=92)
    print('plansza:', WYJSCIE / 'robot-efekty-4k.png', tlo.size)


if __name__ == '__main__':
    main()
