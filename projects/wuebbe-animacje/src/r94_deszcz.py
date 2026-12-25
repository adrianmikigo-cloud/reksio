"""94 Deszcz: harwester na naczepie w brzozowym lesie, deszcz na szybie i krople na obiektywie.
Kamera patrzy przez mokre szkło, w kroplach i strugach powoli pojawia się logo firmy.
Zdjęcie: ../zdjecia/transport.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401
from krople import Krople

SEK = 9.0
P = plakat('transport')
gr = np.linspace(0, 1, P.shape[0], dtype='float32')[:, None, None]
P = np.clip(P, 0, 1) ** 1.30 * (.60 + .52 * gr)                  # niebo ciemniejsze, dół jaśniejszy
P = P * np.array([.82, .92, 1.04], 'float32') + np.array([.004, .008, .014], 'float32')
P = P + .10 * cv2.GaussianBlur(P, (0, 0), 30)                   # rozproszone światło pochmurnego dnia

L = Logo(790, 540, 985)
CIEN = podklad(L, .62, 84)
C = L.cz('wszystko')
AL = C[..., 3]
GLOW = cv2.GaussianBlur(AL, (0, 0), 40)

WIN = winietaf(.52)
r = np.random.default_rng(94)
YY, XX = np.mgrid[0:H, 0:W]
XX = XX.astype('float32')
YY = YY.astype('float32')


def warstwa_deszczu(n, v, dl, grub, krycie, skos):
    """Krople spadające w jednej płaszczyźnie: x0, y0, długość, prędkość."""
    return (r.uniform(-200, W + 200, n), r.uniform(-300, H, n), r.uniform(dl * .6, dl, n),
            v * r.uniform(.85, 1.2, n), grub, krycie, skos)


D1 = warstwa_deszczu(420, 1600, 46, 1, .26, .13)                 # daleko: krótkie, cienkie
D2 = warstwa_deszczu(210, 2600, 86, 1, .30, .17)                 # środek
D3 = warstwa_deszczu(52, 3400, 132, 1, .16, .22)                 # blisko: dłuższe smugi
# krople na szybie i obiektywie: małe, w trzech wielkościach
KR = Krople(ziarno=942, mikro=420, male=95, duze=12, od_y=60.)


def deszcz(ob, t, war):
    x0, y0, dl, v, grub, krycie, skos = war
    m = np.zeros((H, W), 'uint8')
    for i in range(len(v)):
        y = (y0[i] + v[i] * t) % (H + 340) - 170
        x = x0[i] + skos * y
        if -60 < x < W + 60:
            xa, ya = int(x), int(y)
            xb, yb = int(x - dl[i] * skos), int(y - dl[i])
            cv2.line(m, (xa, ya), (xb, yb), 150, grub, cv2.LINE_AA)          # ogon
            xc, yc = int(x - dl[i] * .38 * skos), int(y - dl[i] * .38)
            cv2.line(m, (xa, ya), (xc, yc), 255, grub, cv2.LINE_AA)          # jaśniejsza głowa
    al = cv2.GaussianBlur(m.astype('float32') / 255, (0, 0), 1.1)
    al = np.clip(al * 1.15, 0, 1)
    return ob * (1 - al[..., None] * krycie * .30) + al[..., None] * krycie * np.array([.62, .72, .84], 'float32')


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.03 + .045 * u + .006 * math.sin(t * 1.7), -14 + 30 * u + 5 * math.sin(t * .9), 6 - 14 * u + 4 * math.cos(t * 1.1)


def widok(t, i, znak=True, przes=0.):
    z, dx, dy = kam(t)
    ob = ruch(P, z, dx + przes, dy, 540, 960)
    if znak:
        q = wych(t, 2.9, 4.9)
        if q > .002:
            ob = ob * (1 - CIEN * min(q, 1))
            ob = ob + GLOW[..., None] * (.26 * min(q, 1)) * np.array([.70, .82, 1., ], 'float32')
            ob = naloz(ob, C * np.array([.94, .97, 1.0, 1.0], 'float32'), min(q, 1.04))
    ob = deszcz(ob, t, D1)
    ob = deszcz(ob, t, D2)
    ob = KR.rys(ob, t)
    ob = deszcz(ob, t, D3)
    return ob * WIN


def klatka(t, i):
    return wyj(widok(t, i).astype('float32'), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 14 * math.sin(t * .5)).astype('float32'), i)


start('94-deszcz', klatka, SEK, 6.2, tlo_, 'les-w-deszczu')
