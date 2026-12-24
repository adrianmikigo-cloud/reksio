"""Generatory prozaicznych teł branżowych (leśnictwo) 1080x1920 do piachu tla/.

Tła dla nowych animacji WUEBBE 61-66 (zdjęcie ze strony firmy niedostępne
z sandboksa — grafiki generowane proceduralnie w palecie marki):
  tlo_las-mgla_9x16.jpg  — sosnowy las o świcie, warstwy + mgła (62, 65)
  tlo_sloje_9x16.jpg     — przekrój pnia, słoje drewna (61, 63)
  tlo_korona_9x16.jpg    — ciemna korona/liście z prześwitami światła (64)
  tlo_deski_9x16.jpg     — poziome deski z słojami i sękami (69 frez CNC)

Uruchomienie: python3 generuj_tla_lesne.py   (nadpisuje pliki w ../tla/)
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
OUT = Path(__file__).resolve().parent.parent / 'tla'
R = np.random.default_rng(20261224)


def vgrad(top, bot):
    t = np.linspace(0, 1, H, dtype='float32')[:, None, None]
    a = np.array(top, 'float32')[None, None, :]
    b = np.array(bot, 'float32')[None, None, :]
    return (a * (1 - t) + b * t) * np.ones((1, W, 1), 'float32')


def glow(cx, cy, rad, kolor, moc):
    yy, xx = np.mgrid[0:H, 0:W].astype('float32')
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / float(rad * rad)
    g = np.exp(-d2 * 2.2)[..., None] * np.array(kolor, 'float32')[None, None, :] * moc
    return g


def winieta_bazowa(moc=.45):
    yy, xx = np.mgrid[0:H, 0:W].astype('float32')
    d = np.sqrt(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
    return (1 - moc * np.clip(d - .55, 0, 1) ** 1.5)[..., None].astype('float32')


def grain(a, amp=5.):
    return a + R.normal(0, amp, a.shape).astype('float32')


def zapisz(a, nazwa, q=90):
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    im.save(OUT / nazwa, quality=q, optimize=True)
    print(nazwa, 'OK')


def warstwa_sosen(warstwa, y_baza, h_min, h_max, szer, kolor, gestosc=1.0, pień=8):
    """warstwa: PIL RGBA; rysuje rząd sosen (trójkąt + pień) o podstawie y_baza."""
    d = ImageDraw.Draw(warstwa)
    x = -40.
    while x < W + 40:
        h = R.uniform(h_min, h_max) * R.uniform(.85, 1.12)
        w2 = szer * .80 * R.uniform(.85, 1.15) * (h / ((h_min + h_max) / 2))
        cx = x + R.uniform(-12, 12)
        yb = y_baza + R.uniform(-40, 90)
        top = yb - h
        d.rectangle([cx - pień / 2, yb - h * .14, cx + pień / 2, yb + 4], fill=kolor)
        for fr, ww in ((0., 1.), (.18, .80), (.38, .58), (.58, .36)):
            yy = top + h * fr
            d.polygon([(cx, yy), (cx - w2 * ww, yy + h * .30), (cx + w2 * ww, yy + h * .30)], fill=kolor)
        x += R.uniform(64, 104) * gestosc


def las_mgla():
    a = vgrad((58, 74, 54), (16, 22, 15))                       # świt: jasna góra -> ciemny dół
    a += glow(430, 470, 560, (190, 215, 150), .45)               # poświata słońca
    a += glow(430, 470, 240, (235, 245, 205), .5)
    pil = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')
    # warstwy lasu: od dalekiej (mglista) do bliskiej (prawie czarna)
    plany = [  # (y_bazy, hmin, hmax, szerokość, kolor RGBA, rozmycie)
        (1220, 520, 820, 150, (74, 92, 70, 150), 3),
        (1380, 540, 800, 175, (52, 68, 50, 185), 2),
        (1580, 520, 760, 205, (34, 46, 33, 220), 1),
        (1800, 480, 720, 240, (20, 28, 20, 245), 0),
        (2020, 440, 660, 270, (10, 15, 11, 255), 0),
    ]
    for (yb, h0, h1, sz, kol, bl) in plany:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        warstwa_sosen(lay, yb, h0, h1, sz, kol)
        if bl:
            lay = lay.filter(ImageFilter.GaussianBlur(bl))
        pil.alpha_composite(lay)
    # pasma mgły
    mg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mg)
    for _ in range(9):
        yc = R.uniform(500, 1750)
        dm.ellipse([-220, yc - R.uniform(40, 90), W + 220, yc + R.uniform(40, 90)],
                   fill=(200, 220, 185, int(R.integers(26, 70))))
    mg = mg.filter(ImageFilter.GaussianBlur(46))
    pil.alpha_composite(mg)
    a = np.asarray(pil.convert('RGB')).astype('float32')
    a = a * winieta_bazowa(.5)
    a += glow(W / 2, 1750, 700, (120, 145, 95), .10)             # mgła przy ziemi
    zapisz(grain(a, 4), 'tlo_las-mgla_9x16.jpg')


def sloje():
    cx, cy = 540., 830.
    yy, xx = np.mgrid[0:H, 0:W].astype('float32')
    dx, dy = xx - cx, yy - cy
    rad = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    # szum kątowy: słoje nie są idealnymi okręgami
    seg = 180
    klucz = R.normal(0, 7, seg)
    klucz = np.convolve(np.r_[klucz[-2:], klucz, klucz[:2]], np.ones(5) / 5, 'valid')[:seg]
    wob = np.interp((ang + math_pi) / (2 * math_pi) * seg, np.r_[np.arange(seg), seg],
                    np.r_[klucz, klucz[0]])
    wob2 = 9 * np.sin(3 * ang + 1.7) + 5 * np.sin(7 * ang + .4)
    f = rad + wob + wob2
    faza = f / 46. + .12 * np.sin(f / 130.)
    jas = .5 + .5 * np.sin(faza * 2 * np.pi)
    jas = np.clip(jas * 1.25 - .12, 0, 1)
    ciemny = np.array([38, 40, 33], 'float32')
    jasny = np.array([104, 106, 88], 'float32')
    a = ciemny[None, None, :] * (1 - jas[..., None]) + jasny[None, None, :] * jas[..., None]
    # ciemniejsze linie roczne co kilka słojów + pęknięcia promieniste
    linia = (np.abs(((faza % 1.0) - .5)) < .045).astype('float32')
    a *= (1 - .45 * linia[..., None])
    for k_ in range(5):
        aa = R.uniform(0, 2 * np.pi)
        p = np.abs(np.sin(ang - aa)) * rad
        a *= (1 - .5 * np.clip(1 - p / 7., 0, 1)[..., None] * (rad > 60)[..., None])
    rdza = np.exp(-((rad - 430) ** 2) / (2 * 60 ** 2))[..., None]  # jaśniejszy pierścień akcentu
    a += rdza * np.array([26, 30, 16], 'float32')[None, None, :]
    a *= (.55 + .45 * np.clip(1 - rad / 1500., 0, 1))[..., None]
    a = cv2.GaussianBlur(a, (0, 0), .8)
    a = a * winieta_bazowa(.55)
    zapisz(grain(a, 5), 'tlo_sloje_9x16.jpg')


math_pi = float(np.pi)


def korona():
    a = vgrad((30, 42, 26), (9, 13, 8))
    pil = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')
    # ciemne skupiska liści
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(850):
        cx, cy = R.uniform(-80, W + 80), R.uniform(-80, H + 80)
        rw, rh = R.uniform(35, 150), R.uniform(25, 110)
        od = int(R.integers(60, 170))
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=(8, 13, 7, od))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    pil.alpha_composite(lay)
    # jaśniejsze skupiska + prześwity
    lay2 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(lay2)
    for _ in range(380):
        cx, cy = R.uniform(-60, W + 60), R.uniform(-60, H + 60)
        rw, rh = R.uniform(20, 90), R.uniform(14, 60)
        od = int(R.integers(25, 90))
        d2.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=(86, 110, 58, od))
    lay2 = lay2.filter(ImageFilter.GaussianBlur(7))
    pil.alpha_composite(lay2)
    a = np.asarray(pil.convert('RGB')).astype('float32')
    a += glow(600, 420, 520, (150, 175, 105), .16)               # światło z góry
    for _ in range(46):                                          # drobne prześwity słoneczne
        cx, cy = R.uniform(0, W), R.uniform(0, H * .8)
        a += glow(cx, cy, R.uniform(18, 55), (210, 230, 165), R.uniform(.10, .3))
    a = cv2.GaussianBlur(a, (0, 0), 1.1)
    a = a * winieta_bazowa(.6)
    zapisz(grain(a, 4), 'tlo_korona_9x16.jpg')


def deski():
    """Poziome deski: pasma słojów wzdłuż włókien, sęki, ciemne styki między deskami."""
    a = np.zeros((H, W, 3), 'float32')
    tonacje = [(74, 70, 56), (64, 62, 50), (80, 76, 60), (58, 56, 47), (70, 66, 54), (62, 59, 48)]
    # wydłużony szum wzdłuż włókien (niska rozdzielczość w pionie)
    zi = R.normal(0, 1, (H // 7, W // 90)).astype('float32')
    zi = cv2.resize(zi, (W, H), interpolation=cv2.INTER_CUBIC)
    zi = cv2.GaussianBlur(zi, (0, 0), 3)
    zi = (zi - zi.min()) / (np.ptp(zi) + 1e-6)
    yy = np.arange(H)[:, None]
    for j, ton in enumerate(tonacje):
        y0, y1 = j * (H // 6), (j + 1) * (H // 6)
        pasmo = np.array(ton, 'float32')[None, None, :] * (.72 + .55 * zi[y0:y1])[..., None]
        a[y0:y1] = pasmo
        # smugi słojów: cienkie ciemne linie wzdłuż deski
        for _ in range(9):
            yc = y0 + R.uniform(14, H // 6 - 14)
            skl = np.exp(-((yy[y0:y1] - yc) ** 2) / (2 * R.uniform(1.5, 4) ** 2))
            a[y0:y1] *= (1 - .22 * skl)[..., None]
    # sęki: koncentryczne elipsy
    pil = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')
    d = ImageDraw.Draw(pil)
    for _ in range(7):
        cx_, cy_ = R.uniform(80, W - 80), R.uniform(90, H - 90)
        for rr_ in range(26, 4, -5):
            d.ellipse([cx_ - rr_ * 1.5, cy_ - rr_, cx_ + rr_ * 1.5, cy_ + rr_],
                      outline=(34, 32, 24, 130), width=2)
    a = np.asarray(pil.convert('RGB')).astype('float32')
    # styki desek: ciemna linia + jasny rant poniżej
    styk = np.zeros((H, W, 1), 'float32')
    for j in range(1, 6):
        yc = j * (H // 6)
        styk[max(yc - 3, 0):yc + 3] = 1.
        a[yc + 3:yc + 6] *= 1.12
    a *= (1 - .62 * styk)
    a = cv2.GaussianBlur(a, (0, 0), .9)
    a = a * (.62 + .38 * winieta_bazowa(.5))
    zapisz(grain(a, 4.5), 'tlo_deski_9x16.jpg')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    las_mgla()
    sloje()
    korona()
    deski()
