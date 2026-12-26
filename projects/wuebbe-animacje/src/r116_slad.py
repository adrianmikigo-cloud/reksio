"""116 Ślad: z drona widać pole i dwie linie śladu opon, które przedłużają się,
zataczają okrąg i domykają w zębatkę z logo.
Zdjęcie: ../zdjecia/zniwa-dron.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 13.5
T0 = 11.0
P = plakat('zniwa-dron')
P = np.clip(P, 0, 1) ** 1.03 * np.array([1.03, 1.00, .96], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .50, 78)
WIN = winietaf(.48)
Ś = np.array([.055, .045, .030], 'float32')      # ślad opony na ściernisku
OKR = (540., 1040.)
R0 = 290.


def slad_linia(buf, pts, prog, szer, kolor):
    """Rysuje część linii do postępu prog, przerywaną jak bieżnik."""
    if prog <= .002:
        return
    n = max(2, int(len(pts) * prog))
    for i in range(1, n):
        if (i // 4) % 2:
            continue
        cv2.line(buf, tuple(int(v) for v in pts[i - 1]), tuple(int(v) for v in pts[i]), 1., szer, cv2.LINE_AA)


def slad(ob, t):
    p1 = plynnie(t, .4, 6.4)
    p2 = plynnie(t, 6.0, 9.8)
    buf = np.zeros((H, W, 3), 'float32')
    m = np.zeros((H, W), 'float32')
    # dwie koleiny od dołu kadru do okręgu
    for (xa, ya, xb, yb) in ((140., 1980., 430., 1180.), (950., 1980., 650., 1180.)):
        us = np.linspace(0, 1, 240)
        xs = xa + (xb - xa) * us + 40 * np.sin(us * 2.4)
        ys = ya + (yb - ya) * us
        pts = np.c_[xs, ys].astype('int32')
        slad_linia(buf, pts, p1, 46, Ś)
        slad_linia(m, pts, p1, 46, Ś)
    # okrąg: ślad zatacza koło
    if p2 > .002:
        a = np.linspace(-1.9, -1.9 + math.tau * p2, 280)
        xs = OKR[0] + R0 * np.cos(a)
        ys = OKR[1] + R0 * np.sin(a)
        slad_linia(m, np.c_[xs, ys].astype('int32'), 1., 46, Ś)
        # wewnątrz: spirala, jakby maszyna jechała w kółko
        ps = np.clip((p2 - .25) / .75, 0, 1)
        if ps > .02:
            us = np.linspace(0, ps, 300)
            aa = us * math.tau * 2.6 - 1.6
            rr = R0 * .92 * us ** .85
            slad_linia(m, np.c_[(OKR[0] + rr * np.cos(aa)), (OKR[1] + rr * np.sin(aa))].astype('int32'), 1., 26, Ś)
    # ślad przyciemnia ziemię i lekko ją rozjaśnia na krawędziach
    a = np.clip(m, 0, 1)[..., None]
    ob = ob * (1 - a * .50) + np.array([.14, .10, .07], 'float32') * a * .40
    jas = np.clip(cv2.GaussianBlur(m, (0, 0), 9) - m, 0, 1)[..., None]
    return ob + jas * .12


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.02 + .05 * u, -10 + 20 * u, 6 - 14 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 980).astype('float32')
    if znak:
        ob = slad(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('116-slad', klatka, SEK, SEK - .5, tlo_, 'pole-slad')
