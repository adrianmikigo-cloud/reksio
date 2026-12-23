"""Efekty jak w rolkach logo ReksIO, tylko na głowie robota (tylko głowa).

Uruchomienie:  pip install pillow numpy resvg-py opencv-python-headless imageio imageio-ffmpeg
               python glowa.py
Wyjście:  ../robot-glowa-01-neon.mp4 ... 06-tetno.mp4  (1080x1920, 30 kl./s, 6,5 s)
          ../arkusz.jpg – jeden kadr z każdego efektu.

Efekty (kształt z wektora, bez AI): neon, pas mistrzowski (relief), sygnał
(reflektor), burza (piorun), stal (palnik), tętno (rysowanie rytmem serca).
"""
import io
import math
import random
from pathlib import Path

import cv2
import imageio.v2 as imageio
import numpy as np
import resvg_py
from PIL import Image

W, H, FPS = 1080, 1920, 30
T = 6.5
KLATKI = int(T * FPS)
TU = Path(__file__).resolve().parent
WYJSCIE = TU.parent
SVG = (TU.parents[3] / 'grafika' / 'postac' / 'robot-glowa.svg').read_text(encoding='utf-8')

# ------------------------------------------------------------------ baza
def render(svg, w):
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w)))).convert('RGBA'))


def rozmyj(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def odl_z_maski(m):
    b = (m > 0.5).astype(np.uint8)
    return cv2.distanceTransform(b, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) \
        - cv2.distanceTransform(1 - b, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)


def glow_podklad(kolor, promien, cy=0.46):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * promien)) ** 2 + ((yy - H * cy) / (H * promien * 0.7)) ** 2)
    a = np.clip(1 - d, 0, 1) ** 2.0
    rgb = np.zeros((H, W, 3), dtype=np.uint8)
    rgb[..., 0] = (12 + kolor[0] * a).astype(np.uint8)
    rgb[..., 1] = (13 + kolor[1] * a).astype(np.uint8)
    rgb[..., 2] = (15 + kolor[2] * a).astype(np.uint8)
    return rgb.astype(np.float32) / 255


# sprite głowy: stały rozmiar i położenie, wszystko liczone raz
SPR = render(SVG, 820)
SH, SW = SPR.shape[:2]
X0, Y0 = (W - SW) // 2, (H - SH) // 2
MASKA = np.zeros((H, W), dtype=np.float32)
MASKA[Y0:Y0 + SH, X0:X0 + SW] = (SPR[..., 3] > 127).astype(np.float32)
ODL = odl_z_maski(MASKA)
KOLORY = np.zeros((H, W, 3), dtype=np.float32)
KOLORY[Y0:Y0 + SH, X0:X0 + SW] = SPR[..., :3].astype(np.float32) / 255
TLO_CIEMNE = glow_podklad((150, 20, 26), 0.55)
TLO_ZLOTE = glow_podklad((180, 120, 30), 0.8)
TLO_STAL = glow_podklad((70, 78, 88), 0.9)
TLO_NIEBO = glow_podklad((40, 55, 85), 0.9)

# ------------------------------------------------------------------ efekty
def neon(t, klatka):
    krawedz = ((ODL >= -3.5) & (ODL <= 3.5)).astype(np.float32)
    pasy = (np.arange(W)[None, :] // 90) % 3
    migot = 0.82 + 0.18 * np.sin(37 * t + pasy * 1.7)
    if 1.1 < t < 1.35 or 4.2 < t < 4.5:          # dwa „zawieruchy" rurki
        migot = migot * 0.35
    swiatlo = rozmyj(krawedz * migot, 26) * 0.55 + krawedz * migot * 0.95
    ramka = np.zeros_like(klatka)
    sw = np.clip(swiatlo, 0, 1)
    ramka[..., 0] = sw
    ramka[..., 1] = sw * 0.16
    ramka[..., 2] = sw * 0.16
    wew = MASKA[..., None] * np.array([0.08, 0.08, 0.09])
    return np.clip(klatka * (1 - MASKA[..., None]) + wew + ramka, 0, 1)


def pas(t, klatka):
    swiatlo = np.clip(ODL / 70.0, -1, 1)          # relief na całej głowie
    lum = 0.299 * KOLORY[..., 0] + 0.587 * KOLORY[..., 1] + 0.114 * KOLORY[..., 2]
    zloto = np.array([0.82, 0.62, 0.24]) * (0.6 + 0.4 * swiatlo[..., None]) * (0.72 + 0.28 * lum[..., None])
    spec = np.exp(-(((np.arange(W)[None, :] - (W / 2 + 320 * math.sin(2 * math.pi * t / 3.2))) / 90) ** 2))
    zloto = zloto + 0.35 * spec[..., None] * MASKA[..., None]
    obrys = ((np.abs(ODL) < 3) & (MASKA > 0)).astype(np.float32)
    wynik = np.clip(klatka * (1 - MASKA[..., None]) + zloto * MASKA[..., None]
                    + np.array([0.15, 0.11, 0.04]) * obrys[..., None], 0, 1)
    return wynik


def sygnal(t, klatka):
    kat = 0.5 * math.sin(2 * math.pi * t / 5.2) * max(0, 1 - max(0, t - 3.4) / 1.2)
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = xx - W / 2, yy
    promien = np.sqrt(dx ** 2 + dy ** 2)
    kat_piksela = np.arctan2(dx, np.maximum(dy, 1))
    belka = np.exp(-((kat_piksela - kat) ** 2) / 0.02) * np.exp(-promien / 1500)
    jasnosc = 0.42 + 0.75 * belka
    return np.clip(klatka * (1 - MASKA[..., None]) + KOLORY * jasnosc[..., None] * MASKA[..., None], 0, 1)


def burza(t, klatka):
    piorun = 0.0
    for t0 in (1.2, 3.8):
        if t >= t0:
            piorun = max(piorun, math.exp(-(t - t0) / 0.28))
    deszcz = np.zeros_like(klatka)
    r = random.Random(int(t * FPS))
    for _ in range(140):
        x, y = r.randint(0, W), int((r.randint(0, H) + t * 900) % H)
        deszcz[y:y + 26, x:x + 1] += np.array([0.55, 0.65, 0.75]) * 0.35
    wynik = np.clip(klatka * (1 - MASKA[..., None]) * (0.75 + 0.25 * piorun)
                    + KOLORY * (0.7 + 0.7 * piorun) * MASKA[..., None]
                    + deszcz, 0, 1)
    return wynik


def stal(t, klatka):
    cx, cy = W / 2, Y0 + SH / 2
    yy, xx = np.mgrid[0:H, 0:W]
    kat = np.arctan2(yy - cy, xx - cx)
    u = min(t / 4.2, 1.0)
    front = (kat - kat.min()) / (2 * math.pi)
    wyciete = MASKA * (front <= u)
    goraco = ((np.abs(front - u) < 0.012) & (MASKA > 0)).astype(np.float32)
    metal = KOLORY * 0.25 * (1 - wyciete[..., None]) + np.array([0.62, 0.66, 0.72]) * wyciete[..., None]
    metal = metal + np.array([1.0, 0.35, 0.1]) * (goraco * rozmyj(goraco, 8) * 2.8)[..., None]
    if t > 4.2:                                   # chłodzenie
        metal = metal * (1 - 0.55 * min((t - 4.2) / 1.6, 1))
    return np.clip(klatka * (1 - MASKA[..., None]) + metal * MASKA[..., None], 0, 1)


def tetno(t, klatka):
    # rytm serca: dwa uderzenia (lub-dub) co 0,8 s
    faza = (t % 0.8) / 0.8
    bicie = max(math.exp(-faza / 0.12), 0.7 * math.exp(-max(faza - 0.25, 0) / 0.1))
    cx, cy = W / 2, Y0 + SH / 2
    yy, xx = np.mgrid[0:H, 0:W]
    kat = (np.arctan2(yy - cy, xx - cx) - (-math.pi)) / (2 * math.pi)
    odsylanie = min(t / 4.0, 1.0)
    rysowane = MASKA * (kat <= odsylanie)
    krawedz = ((np.abs(kat - odsylanie) < 0.01) & (MASKA > 0)).astype(np.float32)
    swiatlo = rozmyj(krawedz, 10) * 1.2 + krawedz * 1.5
    ramka = np.zeros_like(klatka)
    ramka[..., 0] = np.clip(swiatlo, 0, 1)
    ramka[..., 1] = np.clip(swiatlo, 0, 1) * 0.2
    ramka[..., 2] = np.clip(swiatlo, 0, 1) * 0.2
    wynik = np.clip(klatka * (1 - MASKA[..., None])
                    + np.array([0.17, 0.17, 0.19]) * (MASKA - rysowane)[..., None]  # słaba sylwetka nierysowanej części
                    + KOLORY * rysowane[..., None] * (0.7 + 0.3 * bicie)
                    + ramka * bicie, 0, 1)
    # linia EKG na dole
    x0 = int((t * 420) % (W + 200)) - 200
    for i in range(-1, 2):
        x = x0 + i * 200
        if 0 <= x < W:
            y = H - 110 + int(26 * math.exp(-((x - (x + 60)) ** 2) / 200)) * 0
            wynik[int(H - 110):int(H - 100), max(x, 0):min(x + 200, W), 0] = np.clip(
                wynik[int(H - 110):int(H - 100), max(x, 0):min(x + 200, W), 0] + 0.5 * bicie, 0, 1)
    return wynik


EFEKTY = [
    ('01-neon', neon, TLO_CIEMNE),
    ('02-pas', pas, TLO_ZLOTE),
    ('03-sygnal', sygnal, TLO_NIEBO),
    ('04-burza', burza, TLO_NIEBO),
    ('05-stal', stal, TLO_STAL),
    ('06-tetno', tetno, TLO_CIEMNE),
]


def main():
    arkusz = []
    for nazwa, funkcja, tlo in EFEKTY:
        writer = imageio.get_writer(str(WYJSCIE / f'robot-glowa-{nazwa}.mp4'),
                                    fps=FPS, codec='libx264', quality=8, macro_block_size=1)
        for i in range(KLATKI):
            t = i / FPS
            k = funkcja(t, tlo.copy())
            if i == int(3 * FPS):
                arkusz.append((Image.fromarray((np.clip(k, 0, 1) * 255).astype(np.uint8)).resize((360, 640))))
            writer.append_data((np.clip(k, 0, 1) * 255).astype(np.uint8))
        writer.close()
        print('gotowe:', nazwa)
    s = Image.new('RGB', (1080, 1280), (16, 18, 20))
    for i, im in enumerate(arkusz):
        s.paste(im, ((i % 3) * 360, (i // 3) * 640))
    s.save(WYJSCIE / 'arkusz.jpg', quality=88)


if __name__ == '__main__':
    main()
