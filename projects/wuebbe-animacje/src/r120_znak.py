"""120 Znak: przejazd kamery wzdłuż leśnej drogi, przy której stoi tabliczka z logo.
Tabliczka rośnie, mija obiektyw, a na końcu logo zostaje w kadrze.
Zdjęcie: ../zdjecia/droga.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 13.5
T0 = 11.2                                    # finał „Znak”
P = plakat('droga')
P = np.clip(P, 0, 1) ** 1.04 * np.array([1.03, 1.00, .96], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .50, 78)
WIN = winietaf(.48)


def panel():
    """Tabliczka: ciemnozielona płyta z białym logo i cienką białą ramką."""
    pw, ph = 780, 980
    a = np.zeros((ph, pw, 4), 'float32')
    cv2.rectangle(a, (0, 0), (pw - 1, ph - 1), (1, 1, 1, 1), -1)
    pod = np.zeros((ph, pw, 3), 'float32') + np.array([.055, .155, .075], 'float32')
    y, x = np.mgrid[0:ph, 0:pw].astype('float32')
    r = 26.
    d = np.minimum.reduce([x, y, pw - 1 - x, ph - 1 - y])
    kraw = np.clip((d - r + 1.5) / 2.5, 0, 1)[..., None]
    bia = np.clip((d - 2.2) / 2.5, 0, 1)[..., None] * (1 - np.clip((d - 12) / 2.5, 0, 1))[..., None]
    pod = pod * kraw + (1 - kraw) * np.array([.62, .68, .60], 'float32')
    pod = pod * (1 - bia) + bia * np.array([.96, .96, .92], 'float32')
    pod = pod * (.80 + .20 * np.clip(1 - d / 26., 0, 1))[..., None]
    a[..., :3] = pod * a[..., 3:]
    # logo: warstwa kadru przycięta do liter i wpasowana w tabliczkę
    lg = Logo(1200, W / 2, H / 2).cz('wszystko')
    ys, xs = np.nonzero(lg[..., 3] > .02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    lg = lg[y0:y1, x0:x1]
    sk = min((pw - 110) / lg.shape[1], (ph - 300) / lg.shape[0])
    lg = cv2.resize(lg, (int(lg.shape[1] * sk), int(lg.shape[0] * sk)), interpolation=cv2.INTER_AREA)
    oy, ox = (ph - lg.shape[0]) // 2 + 10, (pw - lg.shape[1]) // 2
    sl = a[oy:oy + lg.shape[0], ox:ox + lg.shape[1]]
    al = lg[..., 3:4]
    sl[..., :3] = sl[..., :3] * (1 - al) + lg[..., :3]
    return a


S = panel()


def tabliczka(ob, t):
    """Tabliczka jedzie na kamerę i mija ją z prawej strony."""
    u = plynnie(t, .2, 9.4)
    if u >= .999:
        return ob
    # tabliczka rośnie i przejeżdża prawą stroną kadru — wychodzi za krawędź,
    # bez nagłego zniknięcia (to dawało skok jasności 20% na jednej klatce)
    sk = .09 + 1.15 * u ** 2.8
    cx = 470 + 430 * u ** 2
    cy = 880 + 190 * u ** 2 - 70 * u
    # mijanie: rozmycie + zanik (płynnie, bez skoku jasności)
    al = 1. - float(np.clip((u - .88) / .11, 0, 1))
    if al <= .003:
        return ob
    M = np.float32([[sk, 0, cx - S.shape[1] * sk / 2], [0, sk, cy - S.shape[0] * sk / 2]])
    q = cv2.warpAffine(S, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    v = max(0., (u - .60)) * 2.2
    if v > .02:
        q = q * (1 - v) + cv2.GaussianBlur(q, (0, 0), 16 * v) * v
    q = q * al
    return naloz(ob, q, 1.)


def kam(t):
    u = plynnie(t, 0., 10.4)
    return 1.05 + .30 * u, -10 + 26 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 1010).astype('float32')
    if znak:
        ob = tabliczka(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('120-znak', klatka, SEK, SEK - .5, tlo_, 'droga-znak')
