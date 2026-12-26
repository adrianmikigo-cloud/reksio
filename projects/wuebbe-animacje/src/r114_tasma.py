"""114 Taśma: zwijana miara wyjeżdża z dołu kadru, przechodzi po pniu, mierzy średnicę,
a potem zwija się w okrąg i zamyka w zębatkę z logo.
Zdjęcie: ../zdjecia/drzewo.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 13.0
T0 = 10.6
P = plakat('drzewo')
P = np.clip(P, 0, 1) ** 1.22 * np.array([1.02, 1.00, .94], 'float32') + .002
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .50, 78)
WIN = winietaf(.60)

X0, Y0, Y1 = 858., 1980., 770.               # taśma: od dołu kadru w górę pnia
RC = (886., 650.)                             # środek okręgu wokół pnia
RR = 104.
BLAT = np.array([1., .97, .88], 'float32')
OBR = np.array([.12, .12, .13], 'float32')


def krzywa(u):
    """Punkt na taśmie: u 0..1 od dołu do góry, z lekkim wybrzuszeniem."""
    u = np.asarray(u, 'float32')
    y = Y0 + (Y1 - Y0) * u
    x = X0 + 46 * np.sin(u * 2.1) - 26 * u
    return x, y


def tasma(ob, t):
    p1 = plynnie(t, .3, 5.2)
    p2 = plynnie(t, 5.0, 9.2)
    buf = np.zeros((H, W), 'float32')       # biała taśma
    tik = np.zeros((H, W), 'float32')       # podziałka
    pod = np.zeros((H, W), 'float32')       # ciemna podkładka pod taśmę
    fade = 1 - .85 * plynnie(t, 9.6, T0)
    if p1 > .002:
        n = max(2, int(620 * p1))
        us = np.linspace(0, p1, n)
        xs, ys = krzywa(us)
        pts = np.c_[xs, ys].astype('int32')
        sz = 24.
        for k in (-sz, sz):
            off = np.c_[xs + k, ys].astype('int32')
            cv2.polylines(pod, [off], False, 1., 9, cv2.LINE_AA)
        cv2.polylines(pod, [pts], False, 1., int(sz * 2 + 8), cv2.LINE_AA)
        cv2.polylines(buf, [pts], False, .97, int(sz * 2), cv2.LINE_AA)
        d = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]
        for k in range(1, int(d[-1] / 30.)):
            i = int(np.searchsorted(d, k * 30.))
            if i >= len(xs) - 1:
                break
            dl = 15. if k % 5 else 24.
            vx, vy = xs[i + 1] - xs[i - 1], ys[i + 1] - ys[i - 1]
            nrm = math.hypot(vx, vy) + 1e-6
            nx, ny = -vy / nrm, vx / nrm
            cv2.line(tik, (int(xs[i] - nx * dl), int(ys[i] - ny * dl)), (int(xs[i] + nx * dl), int(ys[i] + ny * dl)), 1., 4, cv2.LINE_AA)
        ex, ey = xs[-1], ys[-1]
        cv2.circle(pod, (int(ex), int(ey)), 30, 1., -1, cv2.LINE_AA)
        cv2.circle(buf, (int(ex), int(ey)), 25, .97, -1, cv2.LINE_AA)
    if p2 > .002:
        a0 = -1.75
        ang = np.linspace(a0, a0 + math.tau * p2, max(3, int(420 * p2)))
        pts = np.c_[RC[0] + RR * np.cos(ang), RC[1] + RR * np.sin(ang)].astype('int32')
        cv2.polylines(pod, [pts], False, 1., 24, cv2.LINE_AA)
        cv2.polylines(buf, [pts], False, .97, 15, cv2.LINE_AA)
        for k in range(0, len(pts), 7):
            x, y = pts[k]
            vx, vy = -np.sin(ang[k]), np.cos(ang[k])
            cv2.line(tik, (int(x - vx * 11), int(y - vy * 11)), (int(x + vx * 11), int(y + vy * 11)), 1., 4, cv2.LINE_AA)
    for m, kolor, moc in ((pod, OBR, .55), (buf, BLAT, 1.), (tik, OBR, .8)):
        a = np.clip(m, 0, 1)[..., None] * (moc * fade if m is not buf else fade)
        ob = ob * (1 - a) + kolor * a
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.02 + .07 * u, -12 + 26 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960).astype('float32')
    if znak:
        ob = tasma(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('114-tasma', klatka, SEK, SEK - .5, tlo_, 'drzewo-tasma')
