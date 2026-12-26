"""119 Blueprint: na zdjęcie pracującej maszyny nakłada się rysunek techniczny —
rama, wymiary, osie, okręgi kół — a na końcu stempluje się w logo.
Zdjęcie: ../zdjecia/forwarder.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 13.0
T0 = 10.6
P = plakat('forwarder')
P = np.clip(P, 0, 1) ** 1.04 * np.array([1.02, 1.00, .97], 'float32') + .004
P = P + cv2.GaussianBlur(P, (0, 0), 44) * .10

L = Logo(800, 540, 500)
Z = Znak(L, .52, 78)
WIN = winietaf(.48)
KR = Logo(1000, W / 2, H / 2)
LIN = np.array([.86, .93, 1., ], 'float32')


def ramka(buf, t):
    p = plynnie(t, .5, 4.2)
    if p <= .002:
        return
    x0, x1, y0, y1 = 96, W - 96, 300, 1720
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * p, (y1 - y0) / 2 * p
    cv2.rectangle(buf, (int(cx - hw), int(cy - hh)), (int(cx + hw), int(cy + hh)), (0.55, 0.55, 0.55), 3, cv2.LINE_AA)
    # narożniki
    d = 46
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ax, ay = cx + sx * hw, cy + sy * hh
        cv2.line(buf, (int(ax), int(ay)), (int(ax - sx * d), int(ay)), (1., 1., 1.), 6, cv2.LINE_AA)
        cv2.line(buf, (int(ax), int(ay)), (int(ax), int(ay - sy * d)), (1., 1., 1.), 6, cv2.LINE_AA)


def siatka(buf, t):
    p = plynnie(t, .9, 4.6)
    if p <= .002:
        return
    for x in range(120, W - 100, 120):
        cv2.line(buf, (x, 320), (x, int(320 + 1380 * p)), (0.10, 0.11, 0.12), 1, cv2.LINE_AA)
    for y in range(360, 1720, 120):
        cv2.line(buf, (110, y), (int(110 + (W - 220) * p), y), (0.10, 0.11, 0.12), 1, cv2.LINE_AA)


def wymiary(buf, t):
    p = plynnie(t, 1.8, 5.8)
    if p <= .002:
        return
    y = 430
    x0, x1 = 150, W - 150
    xm = x0 + (x1 - x0) * p
    cv2.line(buf, (x0, y), (int(xm), y), (1., 1., 1.), 3, cv2.LINE_AA)
    for x in (x0, int(xm)):
        cv2.line(buf, (x, y - 26), (x, y + 26), (1., 1., 1.), 3, cv2.LINE_AA)
    if p > .96:
        for s in (-1, 1):
            cv2.fillPoly(buf, [np.array([[x1 + s * 4, y], [x1 + s * 60, y - 16], [x1 + s * 60, y + 16]], 'int32')], (1., 1., 1.))
    # pionowy wymiar po prawej
    p2 = plynnie(t, 2.6, 6.4)
    if p2 > .002:
        x = W - 96
        cv2.line(buf, (x, 400), (x, int(400 + 900 * p2)), (1., 1., 1.), 3, cv2.LINE_AA)
        for yy in range(420, int(400 + 900 * p2), 60):
            cv2.line(buf, (x - 16, yy), (x + 16, yy), (0.8, 0.8, 0.8), 2, cv2.LINE_AA)


def osie(buf, t):
    p = plynnie(t, 3.2, 6.6)
    if p <= .002:
        return
    cx, cy = 540, 1260
    r = 300 * p
    cv2.circle(buf, (cx, cy), int(r), (0.8, 0.85, 0.95), 3, cv2.LINE_AA)
    cv2.circle(buf, (cx, cy), int(r * .34), (0.7, 0.75, 0.85), 2, cv2.LINE_AA)
    for a in (0, 90, 180, 270):
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        cv2.line(buf, (cx, cy), (int(x), int(y)), (0.7, 0.75, 0.85), 2, cv2.LINE_AA)
    for a in (45, 135, 225, 315):
        x, y = cx + r * 1.14 * math.cos(math.radians(a)), cy + r * 1.14 * math.sin(math.radians(a))
        cv2.line(buf, (cx, cy), (int(x), int(y)), (0.42, 0.45, 0.5), 1, cv2.LINE_AA)


def stempel(ob, t):
    """Zębatka z logo stempluje się w kadrze i zostawia odcisk."""
    p = plynnie(t, 7.0, 9.4)
    if p <= .002:
        return ob
    sk = 2.5 - 1.5 * p
    sc = .62 * sk
    q = cv2.warpAffine(KR.cz('kolo', kolor=(1., 1., 1.)), np.float32([[sc, 0, 540 - W * sc / 2], [0, sc, 1000 - H * sc / 2]]), (W, H))
    al = np.clip(q[..., 3:4] * .85 * p ** 2.6 * (1 - plynnie(t, T0 - .3, T0 + .5)), 0, 1)
    ob = ob * (1 - al * .85) + q[..., :3] * al
    # kurz przy uderzeniu
    d = np.exp(-((t - 7.9) / .18) ** 2)
    if d > .02:
        y, x = np.mgrid[0:H, 0:W].astype('float32')
        r = np.hypot(x - 540, y - 1120)
        ob = ob + (np.exp(-((r - 260 - 300 * (t - 7.9)) / 80.) ** 2) * .16 * d)[..., None] * np.array([.9, .9, .88], 'float32')
    return ob


def kam(t):
    u = plynnie(t, 0., T0)
    return 1.03 + .05 * u, -12 + 24 * u, 4 - 10 * u


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 1000).astype('float32')
    if znak:
        buf = np.zeros((H, W, 3), 'float32')
        siatka(buf, t)
        ramka(buf, t)
        wymiary(buf, t)
        osie(buf, t)
        a = np.clip(buf.max(2, keepdims=True), 0, 1)
        ob = ob * (1 - a * .8) + buf * .8
        ob = stempel(ob, t)
        ob = Z.rys(ob, t, T0, ring=True, kolo=True, litery=True)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)), i)


start('119-blueprint', klatka, SEK, SEK - .5, tlo_, 'forwarder-blueprint')
