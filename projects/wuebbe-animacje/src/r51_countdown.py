"""51 Countdown (szablon uniwersalny): liczby 3-2-1, potem punkty zlatują się w logo. Parametry: konfig.py."""
from silnik import *

import konfig as K

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo(K.LOGO_PELNE, k, x, y)
BG = tlo('tlo_sala-ciemna_9x16.jpg') * 1.1
WIN = winieta(.5)
NUM = [napis(z, wd, W / 2, 440)[0] for z, wd in (('3', 260), ('2', 262), ('1', 167))]
CZASY = [.45, 1.35, 2.25]
r = np.random.default_rng(51)
TGT = punkty_w(kr[..., 0], 2600, r, kraw=6., kr=1.4)
ang = r.uniform(0, 2 * math.pi, len(TGT))
rad = r.uniform(450, 1050, len(TGT))
STA = np.c_[540 + rad * np.cos(ang), 850 + rad * np.sin(ang) * .8]
KOLP = np.where(r.random((len(TGT), 1)) < .5, K.K_BIALY, K.K_CZERWONY) * r.uniform(.7, 1.3, (len(TGT), 1))
KOLP = KOLP.astype('float64')
may_delay = np.clip(rad / 2400, 0, .8)


def klatka(t, i):
    ob = BG.copy()
    logo_p = float(prog(3.0, 5.4, t))
    if logo_p < 1:
        for z, t0, m in zip(NUM, CZASY, (K.K_CZERWONY, K.K_BIALY, K.K_CZERWONY)):
            a = float(prog(t0, t0 + .18, t)) * (1 - float(prog(t0 + .72, t0 + .9, t)))
            if a > 0:
                ob += z[..., None] * m * (1.5 * a + 1.2 * gasnie(t, t0, .3, .04)) * (1 - logo_p)
    if t > 2.9:
        u = np.clip((t - 3.0 - may_delay) / 1.9, 0, 1)
        u = 1 - (1 - u) ** 3
        X = STA[:, 0] + (TGT[:, 0] - STA[:, 0]) * u
        Y = STA[:, 1] + (TGT[:, 1] - STA[:, 1]) * u
        buf = np.zeros((H, W, 3), 'float32')
        punkty(buf, X.astype('float64'), Y.astype('float64'), KOLP * (.5 + .9 * u)[:, None], (1.6 + 1.3 * u).astype('float64'))
        ob += buf + rozmyj(buf, 4) * .35
    pfin = float(prog(5.2, 6.2, t))
    if pfin > 0:
        ob = ob * (1 - kr * pfin) + kol * pfin * (1 + .3 * gasnie(t, 5.2, .45, .08))
    ob = ob * WIN
    return ton(kamera(ob, 1.04 + .03 * float(prog(5.2, 7, t)), cy=850), 1.35, i)


def samo(t, i):
    ob = kamera(BG, 1.05 + .04 * math.sin(2 * math.pi * t / 6), 12 * math.sin(2 * math.pi * t / 6 + 1), cy=850)
    return ton(ob * WIN, 1.35, i)


if __name__ == '__main__':
    start('51-countdown', klatka, SEK, 6.4, samo, 'countdown')
