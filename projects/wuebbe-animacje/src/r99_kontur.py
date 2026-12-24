"""99 Kontur: rębak Crambo w zmierzchu. Najpierw świecą tylko krawędzie maszyny,
potem światło wchodzi od dołu i zdjęcie nabiera koloru, na końcu pojawia się logo.
Zdjęcie: ../zdjecia/crambo.jpg (strona firmy, powiększone 4x przez Lanczos)."""
from foto import *  # noqa: F401,F403
from foto import _cache  # noqa: F401

SEK = 9.0
NAZ = 'crambo'
sk, sx, sy, X, Y, go, do, ya, yb = KADRY[NAZ]
P = plakat(NAZ)
P = np.clip(P, 0, 1) ** 1.04 * np.array([1.03, 1.00, .95], 'float32')
CIEM = np.clip(P, 0, 1) ** 2.1 * np.array([.14, .19, .28], 'float32') + .005
z = sk / FZ
M = np.float32([[z, 0, X + ZAP - sx * sk], [0, z, Y + ZAP - (sy + go) * sk]])
szary = cv2.cvtColor(np.clip(P, 0, 1).astype('float32'), cv2.COLOR_RGB2GRAY)
KRAW = cv2.Canny((szary * 255).astype('uint8'), 28, 72).astype('float32') / 255
MP = cv2.warpAffine(maskaz(NAZ), M, (W + 2 * ZAP, H + 2 * ZAP), flags=cv2.INTER_LINEAR)
MP = cv2.dilate((MP > .35).astype('float32'), np.ones((61, 61)))
KRAW = cv2.GaussianBlur(KRAW * MP, (0, 0), 1.1)
GL = cv2.GaussianBlur(KRAW, (0, 0), 9)

L = Logo(700, 540, 1070)
CIENL = podklad(L, .66, 84)
C = L.cz('wszystko')
GLOW = cv2.GaussianBlur(C[..., 3], (0, 0), 40)
WIN = winietaf(.54)
PY = Pyl(70, 99, (1., .95, .82), .05, 10, -5)
GP = np.linspace(0, 1, P.shape[0], dtype='float32')[:, None, None]      # 0 góra, 1 dół


def kam(t):
    u = plynnie(t, 0., SEK)
    return 1.03 + .05 * u, -14 + 30 * u, 2 - 8 * u


def widok(t, i, znak=True, przes=0.):
    zk, dx, dy = kam(t)
    jas = ruch(P, zk, dx + przes, dy, 540, 960)
    ciem = ruch(CIEM, zk, dx + przes, dy, 540, 960)
    kr = ruch(KRAW, zk, dx + przes, dy, 540, 960)
    gl = ruch(GL, zk, dx + przes, dy, 540, 960)
    # światło wchodzi od dołu: dolne partie pierwsze
    gr = np.linspace(0, 1, H, dtype='float32')[:, None]
    w = np.clip((t - 1.5 - 2.6 * (1 - gr)) / .9, 0, 1)
    w = w * w * (3 - 2 * w)
    ob = ciem * (1 - w[..., None]) + jas * w[..., None]
    # góra kadru przygaszona: białe litery muszą być czytelne na jasnym niebie
    prz = (1 - .44 * np.exp(-((np.linspace(0, 1, H, dtype='float32') - .05) ** 2) / .06))[:, None]
    ob = ob * prz[..., None]
    # krawędzie: świecą najmocniej, zanim zdjęcie nabierze koloru
    e = (1 - .75 * w[..., None])
    ob = ob + (kr * (.55 + .45 * math.sin(t * 2.2)))[..., None] * np.array([.42, 1.0, .30], 'float32') * e * 1.2
    ob = ob + gl[..., None] * .30 * np.array([.30, .85, .20], 'float32') * e
    if znak:
        q = wych(t, 5.5, 6.7)
        if q > .002:
            ob = ob * (1 - CIENL * min(q, 1) * .9)
            ob = ob + GLOW[..., None] * (.30 * min(q, 1)) * np.array([.88, 1., .72], 'float32')
            ob = naloz(ob, C, min(q, 1.04))
    return ob * WIN


def klatka(t, i):
    return wyj(PY.rys(widok(t, i).astype('float32'), t, .6), i)


def tlo_(t, i):
    return wyj(widok(t, i, False, 12 * math.sin(t * .45)).astype('float32'), i)


start('99-kontur', klatka, SEK, 4.4, tlo_, 'rebak-kontur')
