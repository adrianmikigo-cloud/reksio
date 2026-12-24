"""41 Combo: każdy cios dokłada warstwę kolorów logo, licznik x1..x4 leci jak po serii uderzeń."""
from PIL import ImageDraw, ImageFont

from silnik import *

SEK = 7.0
HITY = [.9, 1.7, 2.5, 3.3]
k, x, y = polozenie()
M = maski(k, x, y)
kol, kr = logo('reksio_logo_primary_ciemne-tlo', k, x, y)
BG = tlo('tlo_sala-ciemna_9x16.jpg')
WIN = winieta(.5)
CZC = np.array([.90, .012, .012], 'float32')
BIC = np.array([.80, .82, .85], 'float32')
LAY_B = np.clip(M['BIA'], 0, 1)[..., None] * BIC * 1.5
LAY_C = np.clip(M['CZE'], 0, 1)[..., None] * CZC * 1.6
CZAR = np.clip(M['CZA'], 0, 1)
POSW = rozmyj(kr[..., 0], 42)
FONT = ImageFont.truetype(str(TU.parents[4] / 'site/assets/fonts/Oswald-Bold.ttf'), 150)
FONTM = ImageFont.truetype(str(TU.parents[4] / 'site/assets/fonts/Oswald-Bold.ttf'), 62)


def tekst(s, font, cx, cy):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((cx, cy), s, 255, font, anchor='mm')
    return np.asarray(im).astype('float32') / 255


LICZ = [tekst(f'x{n}', FONT, W / 2, 1435) for n in (1, 2, 3, 4)]
KOMBO = tekst('C O M B O', FONTM, W / 2, 1332)
r = np.random.default_rng(41)
pts = punkty_w(M['ALL'], 260, r, kraw=6., kr=1.2)
P = []
for j, (px, py) in enumerate(pts):
    dx, dy = px - W / 2, py - 850
    dl = max(math.hypot(dx, dy), 1.)
    sp = r.uniform(180, 720)
    P.append([px, py, dx / dl * sp, dy / dl * sp - 120, HITY[j % 4] + r.uniform(-.04, .10), r.uniform(.35, .7), r.uniform(.8, 1.7)])
P = np.array(P, 'float32')


def klatka(t, i):
    p = [float(prog(h, h + .22, t)) for h in HITY]
    pfin = float(prog(HITY[3], HITY[3] + 1.0, t))
    ob = BG * 1.15 * (1 - .82 * CZAR[..., None] * p[2] * (1 - pfin))
    ob += LAY_B * p[0] * (1 - pfin) + LAY_C * p[1] * (1 - pfin)
    bit = sum(gasnie(t, h, .22, .03) for h in HITY)
    ob += (POSW * bit * .55)[..., None] * CZC
    if any(p[j] > 0 for j in range(3)):
        buf = np.zeros((H, W, 3), 'float32')
        iskry(buf, P, t, 950., 1.1, .05, 1.15)
        ob += buf + rozmyj(buf, 4) * .35
    if pfin > 0:
        ob = ob * (1 - kr * pfin) + kol * (1 + .35 * gasnie(t, HITY[3], .4, .08)) * pfin
    # licznik serii
    akt = max([j for j, h in enumerate(HITY) if t >= h] + [-1])
    if akt >= 0:
        sw = gasnie(t, HITY[akt], .5, .035)
        a = max(float(prog(HITY[akt], HITY[akt] + .12, t)) * (.35 if akt < 3 else .95), sw if akt < 3 else 0)
        col = BIC * (1 + 1.6 * sw) + CZC * sw * 1.4
        ob += LICZ[akt][..., None] * col * a * 1.5
        ob += KOMBO[..., None] * CZC * float(prog(HITY[0], HITY[0] + .3, t)) * 1.3
    sh = sum(gasnie(t, h, .16, .02) for h in HITY)
    ob = ob * WIN
    return ton(kamera(ob, 1.035 + .02 * float(prog(4.2, 7, t)) + .010 * sh, 9 * sh * math.sin(52 * t), 7 * sh * math.cos(47 * t), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG * 1.15, 1.05 + .04 * math.sin(2 * math.pi * t / 6), 14 * math.sin(2 * math.pi * t / 6 + 1), 8 * math.cos(2 * math.pi * t / 6), cy=850)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('41-combo', klatka, SEK, 6.4, samo, 'combo')
