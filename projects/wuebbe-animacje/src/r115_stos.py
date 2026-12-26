"""115 Stos: kłody wtaczają się pojedynczo i układają w stos 4-3-2-1;
na czole ostatniej, najgrubszej, jest wypalona zębatka z logo.
Zdjęcie: ../zdjecia/tory.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 14.0
T0 = 11.4
P = plakat('tory')
P = np.clip(P, 0, 1) ** 1.14 * np.array([1.02, .99, .95], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .52, 78)
WIN = winietaf(.50)
KR = Logo(1100, W / 2, H / 2).cz('wszystko')

R = 88.                                   # promień czoła kłody
ROWS = [[(770 + s * 2 * R, 1790) for s in (-1.5, -.5, .5, 1.5)],
        [(770 + s * 2 * R, 1618) for s in (-1, 0, 1)],
        [(770 + s * 2 * R, 1446) for s in (-.5, .5)],
        [(770., 1274)]]
KOLEJ = [(r, c) for r in range(4) for c in range(len(ROWS[r]))]
KORA = np.array([.075, .048, .030], 'float32')
DREW = np.array([.30, .21, .12], 'float32')


def kloda(ob, cx, cy, r, t0, t, znak=False):
    """Czoło kłody: kora, drewno, słoje; wjeżdża z prawej i siada."""
    if t < t0:
        return ob
    u = plynnie(t, t0, t0 + .9)
    dx = 900 * (1 - u) ** 2
    dy = -40 * math.sin(min(1, (t - t0) / .55) * math.pi) * (1 - u)
    x, y = cx + dx, cy + dy
    m = np.zeros((H, W), 'float32')
    cv2.circle(m, (int(x), int(y)), int(r), 1., -1, cv2.LINE_AA)
    al = np.clip(m, 0, 1)[..., None]
    ob = ob * (1 - al) + KORA * .8 * al
    m2 = np.zeros((H, W), 'float32')
    cv2.circle(m2, (int(x), int(y)), int(r * .84), 1., -1, cv2.LINE_AA)
    a2 = np.clip(m2, 0, 1)[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype('float32')
    d = np.hypot(xx - x, yy - y) / max(r, 1)
    ob = ob * (1 - a2) + DREW[None, None, :] * (.62 + .30 * np.clip(1 - d, 0, 1))[..., None] * a2
    for k in range(1, 6):
        cv2.circle(ob, (int(x), int(y)), int(r * .84 * k / 6.), tuple(float(v) for v in DREW * 1.5), 2, cv2.LINE_AA)
    if znak:
        q = plynnie(t, t0 + .6, t0 + 1.6)
        if q > .002:
            sc = 2 * r * .82 / W
            qq = cv2.warpAffine(KR, np.float32([[sc, 0, x - W * sc / 2], [0, sc, y - H * sc / 2]]), (W, H)) * a2 * q
            ob = naloz(ob, qq, .95)
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.02 + .06 * u, -10 + 20 * u, 6 - 12 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 1000).astype('float32')
    if znak:
        for k, (r_, c_) in enumerate(KOLEJ):
            t0 = 1.0 + k * .70
            cx, cy = ROWS[r_][c_]
            ob = kloda(ob, cx, cy, R, t0, t, znak=(len(KOLEJ) - 1 == k))
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('115-stos', klatka, SEK, SEK - .5, tlo_, 'klody-stos')
