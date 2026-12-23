"""Energetyczny montaż: naprzemiennie bokser (profil) i robot (baza kolor).

Uruchomienie:  pip install pillow numpy resvg-py imageio imageio-ffmpeg  &&  python montaz.py
Wyjście:  ../reksio_montaz-energetyczny_v1.mp4  (1080x1920, 30 kl./s, 12 s)
           ../arkusz.jpg – kontaktówka: jeden kadr z każdego ujęcia.

Każde ujęcie trwa 2,0 s (60 klatek), z 3-klatkowym białym błyskiem na starcie.
Efekty: punch-in, glitch (paski + rozdzielenie kanałów), slam z wstrząsem,
spin-zoom z podświetlaniem, zoom-blur z liniami ruchu, finał z obiema postaciami.
"""
import io
import math
import random
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
KLATKI = 60                      # 2,0 s na ujęcie
TU = Path(__file__).resolve().parent
POSTACIE = TU.parents[3] / 'grafika' / 'postac'
WYJSCIE = TU.parent

BOKSER = (POSTACIE / 'bokser-zaawansowany.svg').read_text(encoding='utf-8')
ROBOT = (POSTACIE / 'robot-baza-kolor.svg').read_text(encoding='utf-8')


def render(svg, w):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))).convert('RGBA')


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_out_back(t, s=1.7):
    u = t - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def odskok(t):
    """Prosty bounce na końcu wejścia."""
    if t < 0.7:
        return ease_out(t / 0.7) * 0.85
    u = (t - 0.7) / 0.3
    return 0.85 + 0.15 * math.sin(u * math.pi * 2) * (1 - u)


def glow_podklad():
    """Ciemne tło z czerwoną poświatą w centrum – rysowane raz, pulsuje przez alfa."""
    a = np.zeros((H, W), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.55)) ** 2 + ((yy - H * 0.46) / (H * 0.34)) ** 2)
    a = np.clip(1 - d, 0, 1) ** 2.2
    rgb = np.zeros((H, W, 3), dtype=np.uint8)
    rgb[..., 0] = (16 + 150 * a).astype(np.uint8)
    rgb[..., 1] = (18 + 24 * a).astype(np.uint8)
    rgb[..., 2] = (20 + 28 * a).astype(np.uint8)
    return Image.fromarray(rgb, 'RGB')


TLO = glow_podklad()


def umiesc(spryt, skala, x, y, kat=0, wstrzas=0, ziarno=0):
    """Skaluje/obraca sprite i dokleja na tle; wstrzas = losowe przesunięcie."""
    w, h = int(spryt.width * skala), int(spryt.height * skala)
    im = spryt.resize((w, h), Image.LANCZOS)
    if kat:
        im = im.rotate(kat, resample=Image.BICUBIC, expand=True)
    if wstrzas:
        r = random.Random(ziarno)
        x += r.randint(-wstrzas, wstrzas)
        y += r.randint(-wstrzas, wstrzas)
    klatka = TLO.copy()
    klatka.paste(im, (round(x) - w // 2, round(y) - h // 2), im)
    return klatka


def glitch(klatka, moc, ziarno):
    """Paski poziome przesunięte losowo + rozdzielenie kanałów RGB."""
    r = random.Random(ziarno)
    a = np.asarray(klatka).astype(np.int16)
    for _ in range(6):
        y0, h = r.randint(0, H - 60), r.randint(12, 60)
        dx = r.randint(-moc, moc)
        pas = a[y0:y0 + h, :]
        a[y0:y0 + h, :] = np.roll(pas, dx, axis=1)
    przesun = max(1, moc // 4)
    a[..., 0] = np.roll(a[..., 0], przesun, axis=1)
    a[..., 2] = np.roll(a[..., 2], -przesun, axis=1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')


def linie_ruchu(klatka, ile, ziarno):
    """Poziome smugi prędkości po lewej stronie kadru."""
    d = ImageDraw.Draw(klatka)
    r = random.Random(ziarno)
    for _ in range(ile):
        y = r.randint(300, 1400)
        x0, dl = r.randint(20, 200), r.randint(120, 420)
        d.line([(x0, y), (x0 + dl, y)], fill=(230, 230, 230), width=r.randint(3, 7))
    return klatka


def blysk(klatka, alfa):
    """Biały błysk o danej sile 0..1."""
    if alfa <= 0:
        return klatka
    warstwa = Image.new('RGB', (W, H), (255, 255, 255))
    return Image.blend(klatka, warstwa, alfa)


def kadr_bokser(t, typ, spryt):
    u = t / KLATKI
    cy, szer = H * 0.5, 880
    if typ == 'punch':
        k = umiesc(spryt, szer / spryt.width * (0.94 + 0.12 * ease_out(u)), W / 2, cy, kat=-2 * (1 - u))
    elif typ == 'slam':
        k = umiesc(spryt, szer / spryt.width * (1.28 - 0.28 * odskok(u)), W / 2, cy,
                   wstrzas=int(22 * max(0, 1 - t / 18)), ziarno=t)
        if t == 2:
            k = blysk(k, 0.85)
    elif typ == 'predkosc':
        k = TLO.copy()
        for przes, alfa in [(70, 0.35), (35, 0.4), (0, 1.0)]:
            im = spryt.resize((szer, int(spryt.height * szer / spryt.width)), Image.LANCZOS)
            warstwa = im.copy()
            if alfa < 1:
                warstwa.putalpha(im.getchannel('A').point(lambda v: int(v * alfa)))
            k.paste(warstwa, (W // 2 - szer // 2 + int(przes * (1 - u)), round(cy) - warstwa.height // 2), warstwa)
        k = linie_ruchu(k, 14, t)
    else:
        k = umiesc(spryt, szer / spryt.width, W / 2, cy)
    return k


def kadr_robot(t, typ, spryt):
    u = t / KLATKI
    cy, szer = H * 0.5, 820
    if typ == 'glitch':
        k = umiesc(spryt, szer / spryt.width * (1 + 0.05 * math.sin(u * 6 * math.pi)), W / 2, cy)
        if 10 <= t <= 25 or 45 <= t <= 55:
            k = glitch(k, 26, t)
    elif typ == 'spin':
        k = umiesc(spryt, szer / spryt.width * (0.9 + 0.15 * ease_out_back(min(u * 1.15, 1))),
                   W / 2, cy, kat=-14 * (1 - ease_out(u)))
        # pas podświetlenia przesuwający się w dół
        d = ImageDraw.Draw(k)
        y = int(H * (0.15 + 0.75 * u))
        d.rectangle([0, y, W, y + 26], fill=(255, 255, 255))
        k = k.filter(ImageFilter.GaussianBlur(3))
        k = blysk(k, 0.12)
    else:
        k = umiesc(spryt, szer / spryt.width, W / 2, cy)
    return k


def kadr_finał(t, bokser, robot):
    u = t / KLATKI
    k = TLO.copy()
    for spryt, cx, szer in [(bokser, W * 0.30, 560), (robot, W * 0.70, 520)]:
        im = spryt.resize((szer, int(spryt.height * szer / spryt.width)), Image.LANCZOS)
        k.paste(im, (int(cx - szer / 2), int(H * 0.5 - im.height / 2)), im)
    if t >= KLATKI - 4:
        k = blysk(k, (t - (KLATKI - 5)) / 4)
    return k


UJECIA = [
    ('bokser', 'punch'), ('robot', 'glitch'), ('bokser', 'slam'),
    ('robot', 'spin'), ('bokser', 'predkosc'), ('finał', None),
]


def main():
    bokser = render(BOKSER, 1400)
    robot = render(ROBOT, 1400)
    writer = imageio.get_writer(str(WYJSCIE / 'reksio_montaz-energetyczny_v1.mp4'),
                                 fps=FPS, codec='libx264', quality=8, macro_block_size=1)
    arkusz = []
    for rodzaj, typ in UJECIA:
        for t in range(KLATKI):
            if rodzaj == 'bokser':
                k = kadr_bokser(t, typ, bokser)
            elif rodzaj == 'robot':
                k = kadr_robot(t, typ, robot)
            else:
                k = kadr_finał(t, bokser, robot)
            if t < 3:                                  # błysk na starcie ujęcia
                k = blysk(k, 0.9 * (1 - t / 3))
            if t == KLATKI // 2:
                arkusz.append(k.resize((360, 640), Image.LANCZOS))
            writer.append_data(np.asarray(k))
    writer.close()
    s = Image.new('RGB', (1080, 1280), (16, 18, 20))  # kontaktówka 3x2
    for i, im in enumerate(arkusz):
        s.paste(im.resize((360, 640)), ((i % 3) * 360, (i // 3) * 640))
    s.save(WYJSCIE / 'arkusz.jpg', quality=88)
    print('gotowe:', WYJSCIE / 'reksio_montaz-energetyczny_v1.mp4', '| ujęcia:', len(UJECIA))


if __name__ == '__main__':
    main()
