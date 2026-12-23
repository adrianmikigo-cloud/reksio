"""01 Neon: rurki migają i zapalają się po kolei, światło pada na cegły."""
from silnik import *

SEK = 7.0
k, x, y = polozenie()
q = 2 * k
M = {i: maska(sciezka(i), k, x, y, 2) for i in ('tarcza', 'piesci-biale', 'piesci-czerwone', 'reksio', 'fight-team')}
dR = odl(M['reksio'])


def pol(a):
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)


def rura(d, r):                          # przekrój szklanej rurki: 1 w osi, 0 na krawędzi
    return np.sqrt(np.clip(1 - (d / (r * q)) ** 2, 0, 1))


tar = rura(-odl(M['tarcza']) - 15 * q, 5.4) * (dR < -11 * q)
n, lab, st, _ = cv2.connectedComponentsWithStats((tar > 0).astype('uint8'))
tar = tar * (st[:, 4] > 700 * q)[lab] * (lab > 0)
LEWY = ('M69.4 288V396 M145.2 303V377 M69.4 308.3H145.2 M69.4 341.5H145.2 M69.4 373.5H145.2'
        'M221 293L151 307L223 324.5L151 340.5L227 357L151 372'
        'M62 405L231 370 M235 393L131 410L242 434 M62 414V533L272 587L241 457Z')
osie = maska(LEWY, k, x, y, 2, styl='fill="none" stroke="#000" stroke-width=".9" stroke-linejoin="round"')
rl = rura(cv2.distanceTransform((osie < .5).astype('uint8'), cv2.DIST_L2, cv2.DIST_MASK_PRECISE), 3.3)
rp = rl[:, ::-1]
rek = rura(dR - 8 * q, 4.1)
fig = rura(odl(M['fight-team']) - 4.6 * q, 2.8)
bia = np.clip(odl(M['piesci-biale']) / (3.2 * q), 0, 1) ** .5
cze = np.clip(odl(M['piesci-czerwone']) / (3.2 * q), 0, 1) ** .5

# grupy zapalane osobno: (mapa rurek, kolor, sekunda zapłonu)
G = [(pol(tar), 0, .22), (pol(rl), 1, .95), (pol(rp), 1, 1.15), (pol(bia), 0, 1.55), (pol(cze), 1, 1.72)]
lr, nr = czesci(M['reksio'])
for j, i in enumerate(nr):
    pole = cv2.dilate((lr == i).astype('uint8'), np.ones((5, 5), 'uint8'))
    G.append((pol((rek * pole).astype('float32')), 1, 2.15 + .17 * j))
lf, nf = czesci(M['fight-team'])
xs = [np.nonzero((lf == i).any(0))[0].mean() for i in nf]
przerwa = max(range(len(nf) - 1), key=lambda j: xs[j + 1] - xs[j])
for j, grupa in enumerate((nf[:przerwa + 1], nf[przerwa + 1:])):
    G.append((pol((fig * np.isin(lf, grupa)).astype('float32')), 0, 3.35 + .22 * j))
del M, dR, tar, rl, rp, rek, fig, bia, cze, lab, osie
print('grupy', len(G))

CZ, ZI = np.array([1., .045, .03], 'float32'), np.array([.62, .80, 1.], 'float32')
KOL = [CZ if c else ZI * .8 for _, c, _ in G]
rury = np.stack([g[0] for g in G]).astype('float32')
nr_g = rury.argmax(0).astype('uint8')
tube = rury.max(0)
czerwona = np.array([c for _, c, _ in G], 'float32')[nr_g] * (tube > 0)
MALE = (W // 4, H // 4)
swiat, blask = [], []
for g in rury:
    s = 1.5 * rozmyj(g, 20) + 3.2 * rozmyj(g, 66) + 4.2 * rozmyj(g, 190)
    b = .30 * rozmyj(g, 12) + .12 * rozmyj(g, 46)
    swiat.append(cv2.resize(s, MALE, interpolation=cv2.INTER_AREA))
    blask.append(cv2.resize(b, MALE, interpolation=cv2.INTER_AREA))
swiat, blask = np.stack(swiat), np.stack(blask)
mur = tlo('tlo_cegla-neon_9x16.jpg') * winieta(.62)
DYM = szum(4, 1500, 2600, 520)
DYM = np.pad(DYM, ((0, H), (0, W)), mode='wrap')
IMP = [(0, .75), (.05, .05), (.10, .5), (.145, .0), (.23, 1.)]


def moc(t, t0, j):
    a = t - t0
    if a < 0:
        return 0.
    v = [m for s, m in IMP if a >= s][-1]
    if a >= .23:
        v = 1 + .45 * math.exp(-(a - .23) / .13)
    if j == 9 and 5.3 < t < 5.62:                     # „I” na chwilę traci styk
        v *= (.25, 1., .15, .7)[min(int((t - 5.3) / .08), 3)]
    return v * (1 + .018 * math.sin(2 * math.pi * (11.3 * t + .37 * j)))


def klatka(t, i):
    I = np.array([moc(t, g[2], j) for j, g in enumerate(G)], 'float32')
    I *= 1 + .5 * gasnie(t, 3.85, .22)                # wszystko świeci: krótki pełny rozbłysk
    sw = np.zeros((MALE[1], MALE[0], 3), 'float32')
    bl = np.zeros_like(sw)
    for j in range(len(G)):
        if I[j] > 0:
            sw += (swiat[j] * I[j])[..., None] * KOL[j]
            bl += (blask[j] * I[j])[..., None] * KOL[j]
    sw = cv2.resize(sw, (W, H), interpolation=cv2.INTER_LINEAR)
    bl = cv2.resize(bl, (W, H), interpolation=cv2.INTER_LINEAR)
    dym = DYM[int(300 - 26 * t) % 2600:, int(40 * t):][:H, :W]
    ob = mur * (.075 + 7.5 * sw) + bl * (.45 + 1.3 * dym[..., None] ** 2)
    ob += sw * (dym[..., None] ** 3) * .10
    c = tube * I[nr_g]
    em = c[..., None] * np.where(czerwona[..., None] > 0, CZ, ZI * .8)
    ob += .55 * rozmyj(em, 4)
    kr = np.clip(tube, 0, 1)[..., None]
    szklo = kr ** 3 * np.array([.055, .058, .062], 'float32') + .010 * kr
    zar = c[..., None]
    rc = zar * (CZ * 1.5 + tube[..., None] ** 5 * np.array([.6, .9, .74], 'float32'))
    rb = zar * (ZI * 1.1 + tube[..., None] ** 3 * 1.1)
    ob = ob * (1 - kr * .8) + szklo + np.where(czerwona[..., None] > 0, rc, rb)
    ob = kamera(ob, 1 + .045 * t / SEK)
    return ton(ob, 1.25, i)


if __name__ == '__main__':
    film('01-neon', klatka, SEK, 6.4)
