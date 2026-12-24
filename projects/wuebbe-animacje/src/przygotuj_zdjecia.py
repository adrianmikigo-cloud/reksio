"""Zdjęcia WÜBBE do rolek 83-92: powiększone 2,5x, z wycinankami maszyn (jednorazowo, wynik jest w ../zdjecia).

python przygotuj_zdjecia.py <katalog powiększeń 4x png> <katalog masek npy>
Powiększenie: Real-ESRGAN x4plus na obszarze maszyny (74%) + Lanczos; maski: ISNet. Treść zdjęć bez zmian.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

F = 2.5
# drobne napisy na maszynach (oryginalne piksele): sieć je przekręca, tu zostaje samo Lanczos
NAPISY = {'deere': [(508, 270, 648, 296), (430, 305, 465, 345)]}
# ręcznie wskazane kawałki tła, które sieć wzięła za maszynę (wielokąty w oryginalnych pikselach)
USUN = {'albach': [[(592, 230), (592, 297), (584, 301), (584, 352), (594, 348), (608, 347), (619, 342), (662, 335), (665, 318), (674, 318), (681, 335), (710, 328), (710, 308),
                    (719, 296), (739, 289), (751, 295), (771, 295), (778, 310), (788, 314), (790, 324), (795, 324), (796, 318), (805, 321), (812, 314), (828, 315), (835, 321),
                    (846, 323), (858, 314), (862, 308), (899, 314), (903, 311), (909, 317), (924, 321), (924, 334), (933, 335), (932, 346), (924, 348), (926, 452), (930, 481),
                    (961, 484), (964, 513), (952, 533), (930, 545), (1030, 600), (1030, 230)]],
        'sennebogen': [[(530, 283), (563, 283), (575, 330), (574, 374), (546, 382), (530, 383)],
                       [(626, 452), (645, 460), (667, 440), (674, 466), (686, 482), (706, 492), (704, 512), (640, 512), (622, 480)]]}
LANC = Path('/tmp/sr4l')
OUT = Path(__file__).resolve().parent.parent / 'zdjecia'


def pudlo(a, r):
    return cv2.blur(a, (2 * r + 1, 2 * r + 1), borderType=cv2.BORDER_REFLECT)


def filtr(I, p, r, eps):
    """Filtr prowadzony: krawędź maski dopasowuje się do krawędzi na zdjęciu."""
    mI, mp = pudlo(I, r), pudlo(p, r)
    a = (pudlo(I * p, r) - mI * mp) / (pudlo(I * I, r) - mI * mI + eps)
    return pudlo(a, r) * I + pudlo(mp - a * mI, r)


def zrob(naz, png, npy):
    a = cv2.imread(str(png))
    if naz in NAPISY and len(sys.argv) > 1 and (LANC / f'{naz}.png').exists():
        b, m = cv2.imread(str(LANC / f'{naz}.png')), np.zeros(a.shape[:2], 'float32')
        for x0, y0, x1, y1 in NAPISY[naz]:
            m[y0 * 4:y1 * 4, x0 * 4:x1 * 4] = 1
        m = cv2.GaussianBlur(m, (0, 0), 12)[..., None]
        a = (a * (1 - m) + b * m).astype('uint8')
    w, h = round(a.shape[1] / 4 * F), round(a.shape[0] / 4 * F)
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT / f'{naz}.jpg'), a, [cv2.IMWRITE_JPEG_QUALITY, 89, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    if npy.exists():
        m = cv2.resize(np.load(npy).astype('float32'), (w, h), interpolation=cv2.INTER_CUBIC)
        g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype('float32') / 255
        q = np.clip(filtr(g, m, 5, 1e-3), 0, 1) * .6 + np.clip(m, 0, 1) * .4
        q = np.clip((q - .12) / .76, 0, 1)
        if naz in USUN:
            u = np.zeros((h, w), 'uint8')
            for p in USUN[naz]:
                cv2.fillPoly(u, [np.round(np.array(p) * F).astype('int32')], 255, cv2.LINE_AA)
            q *= 1 - cv2.GaussianBlur(u.astype('float32') / 255, (0, 0), 1.6)
        cv2.imwrite(str(OUT / 'maski' / f'{naz}.png'), (q * 255).astype('uint8'))
    print(naz, w, h)


if __name__ == '__main__':
    A, B = Path(sys.argv[1]), Path(sys.argv[2])
    for p in sorted(A.glob('*.png')):
        if '.tmp' not in p.name and (len(sys.argv) < 4 or p.stem in sys.argv[3:]):
            zrob(p.stem, p, B / f'{p.stem}.npy')
