"""21 Szkło: odłamki wirują w ciemnej hali, cofają się w czasie i składają w szklane logo."""
from silnik import *
from scipy.spatial import Voronoi

SEK = 7.0
k, x, y = polozenie()
kol, kr = logo('reksio_logo_czyste_ciemne-tlo', k, x, y)
M = maski(k, x, y)
yy, xx = np.mgrid[0:H, 0:W].astype('float32')
hala = tlo('tlo_arena-rozmyta_9x16.jpg')
SW = np.clip(hala - .22, 0, 1)
r = np.random.default_rng(21)

# ---- szkło: barwione w masie, z fazą na krawędzi każdej części
faz = np.zeros((H, W), 'float32')
for m, R in ((M['ring'] * (1 - M['obwodka']), 9), (M['rama'], 12), (M['reksio'], 11), (M['fight-team'], 9), (M['piesci-biale'], 5), (M['piesci-czerwone'], 5)):
    q = np.clip(odl(m) / R, 0, 1)
    faz = np.maximum(faz, (1 - (1 - q) ** 2) * R * (m > .3))
gy, gx = np.gradient(cv2.GaussianBlur(faz, (0, 0), 1.2))
CZY = kol / np.maximum(kr, .02)
czern = M['CZA'][..., None]
sw = np.clip(-(gx * .55 + gy * .84), -1, 1.4)
TAF = CZY * (.82 + .30 * np.clip(sw, -1, 1))[..., None] + (.42 * np.clip(sw, 0, 2) ** 1.5)[..., None] * np.array([1., .97, .96], 'float32')
OKNO = np.exp(-(((xx - 540) * .82 + (yy - 420) * .57) / 95) ** 2) + .5 * np.exp(-(((xx - 540) * .82 + (yy - 420) * .57 - 210) / 34) ** 2)
TAF = TAF * (1 - .10 * czern) + (.055 * OKNO)[..., None] * (kr > .02)
WARSTWA = np.dstack([TAF * kr, kr]).astype('float32')            # premultiplied

# ---- podział na odłamki: gęsto przy środku uderzenia, rzadziej na brzegu
C0 = np.array([540., 700.])
pk = []
for ile, r0, r1 in ((26, 20, 130), (44, 110, 270), (66, 240, 440), (70, 400, 640), (40, 640, 900)):
    a = r.uniform(0, 2 * math.pi, ile)
    q = r.uniform(r0, r1, ile)
    pk.append(np.c_[C0[0] + np.cos(a) * q, C0[1] + np.sin(a) * q])
pk = np.concatenate(pk)
pk = pk[(pk[:, 0] > 40) & (pk[:, 0] < 1040)]
bal = np.array([[-3000, -3000], [4000, -3000], [-3000, 5000], [4000, 5000]])
vor = Voronoi(np.r_[pk, bal])
OD = []
BLISKO = (cv2.dilate(kr[..., 0], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))) > .5).astype('float32')
RYSY = np.zeros((H, W), 'uint8')
for i in range(len(pk)):
    reg = vor.regions[vor.point_region[i]]
    if -1 in reg or not reg:
        continue
    P = vor.vertices[reg]
    c = P.mean(0)
    P = c + (P - c) * .995
    x0, y0 = np.floor(P.min(0)).astype(int) - 3
    x1, y1 = np.ceil(P.max(0)).astype(int) + 3
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 - x0 < 8 or y1 - y0 < 8 or x1 - x0 > 700 or y1 - y0 > 900:
        continue
    m = np.zeros((y1 - y0, x1 - x0), 'uint8')
    cv2.fillPoly(m, [np.round((P - (x0, y0)) * 16).astype('int32')], 255, cv2.LINE_AA, 4)
    m = m.astype('float32') / 255
    frag = WARSTWA[y0:y1, x0:x1] * m[..., None]
    pokr = float(frag[..., 3].sum() / max(m.sum(), 1))
    if pokr < .02:
        continue
    kra = np.clip(1 - np.abs(odl(m) - 1.6) / 2.0, 0, 1) * m
    # przezroczysta część odłamka: cienkie szkło widoczne głównie na krawędzi
    pusty = m * (1 - frag[..., 3]) * BLISKO[y0:y1, x0:x1]          # daleko od znaku szkło się urywa
    kra = kra * np.maximum(BLISKO[y0:y1, x0:x1], .0)
    cv2.polylines(RYSY, [np.round(P * 16).astype('int32')], True, 255, 2, cv2.LINE_AA, 4)
    d = c - C0
    dl = np.hypot(*d) + 1
    OD.append(dict(box=(x0, y0, x1, y1), c=c, fr=frag.astype('float32'), kra=kra.astype('float32'), pus=pusty.astype('float32'), dl=dl,
                   D=np.array([d[0] / dl * r.uniform(150, 620) + r.normal(0, 130), d[1] / dl * r.uniform(150, 760) + r.normal(0, 170) - 40, r.uniform(-500, 900) ** 1 * (.5 + .5 * r.random())]),
                   os=(lambda v: v / np.linalg.norm(v))(r.normal(0, 1, 3)), kat=r.uniform(1.6, 5.2) * r.choice([-1, 1]), op=.45 * dl / 600 + r.uniform(0, .16), fa=r.uniform(0, 6.28)))
RYS = (RYSY.astype('float32') / 255) * kr[..., 0]
F = 1500.
T_SKL = 2.45


def obrot(os, a):
    K_ = np.array([[0, -os[2], os[1]], [os[2], 0, -os[0]], [-os[1], os[0], 0]])
    return np.eye(3) + math.sin(a) * K_ + (1 - math.cos(a)) * K_ @ K_


def tlo_kl(t, moc=1.):
    q = rozmyj(np.roll(SW, int(10 * math.sin(.5 * t)), 1), 3)
    a = kamera(hala, 1.06, 9 * math.sin(.42 * t), 6 * math.cos(.37 * t), 0, 540, 960) * moc
    return a + q * .25 * (1 + .35 * math.sin(1.3 * t + 1)) * moc


PY = np.c_[r.uniform(0, W, 150), r.uniform(0, H, 150), r.normal(0, 16, 150), r.normal(-7, 9, 150), r.gamma(2, .7, 150) + .8, r.uniform(0, 6.28, 150)]


def drobinki(ob, t, moc=1.):
    b = np.zeros((H, W, 3), 'float32')
    X, Y = (PY[:, 0] + PY[:, 2] * t) % W, (PY[:, 1] + PY[:, 3] * t) % H
    m = (.10 + .10 * np.sin(1.7 * t + PY[:, 5])) * moc
    punkty(b, X, Y, m[:, None] * np.array([1., .93, .90]), PY[:, 4])
    return ob + b


def klatka(t, i):
    ob = drobinki(tlo_kl(t, .85 - .22 * float(prog(1.6, 3, t))), t)
    calosc = float(prog(T_SKL + .02, T_SKL + .22, t))
    ob = ob * (1 - .45 * CIEN * float(prog(1.2, 2.5, t)))
    if calosc < 1:
        war = np.zeros((H, W, 4), 'float32')
        dod = np.zeros((H, W, 3), 'float32')
        lista = []
        for o in OD:
            v = (t - o['op'] * .75 - .25) / (T_SKL - .25 - .50)
            u = 1 - min(max(v, 0), 1) ** 2.6                       # 1 = rozrzucone, 0 = na miejscu
            dryf = .10 * (t + .4)
            D = o['D'] * (u * (1 + dryf * u))
            z = D[2]
            lista.append((z, u, D, o))
        lista.sort(key=lambda q: q[0])
        for z, u, D, o in lista:
            x0, y0, x1, y1 = o['box']
            R_ = obrot(o['os'], o['kat'] * u + .5 * u * math.sin(.9 * t + o['fa']))
            cx, cy = o['c']
            nar = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], 'float32')
            P3 = (np.c_[nar - (cx, cy), np.zeros(4)]) @ R_.T + D
            s = F / (F - P3[:, 2])
            if (s <= 0).any() or s.max() > 5:
                continue
            Q = np.c_[540 + (cx + P3[:, 0] - 540) * s, 850 + (cy + P3[:, 1] - 850) * s].astype('float32')
            a0, b0 = np.floor(Q.min(0)).astype(int) - 1
            a1, b1 = np.ceil(Q.max(0)).astype(int) + 2
            a0, b0, a1, b1 = max(a0, 0), max(b0, 0), min(a1, W), min(b1, H)
            if a1 - a0 < 3 or b1 - b0 < 3:
                continue
            G = cv2.getPerspectiveTransform((nar - (x0, y0)).astype('float32'), (Q - (a0, b0)).astype('float32'))
            f = cv2.warpPerspective(np.dstack([o['fr'], o['kra'], o['pus']])[..., :4], G, (a1 - a0, b1 - b0), flags=cv2.INTER_LINEAR)
            e = cv2.warpPerspective(np.dstack([o['kra'], o['pus']]), G, (a1 - a0, b1 - b0), flags=cv2.INTER_LINEAR)
            n = R_[:, 2] * (1 if R_[2, 2] > 0 else -1)
            pol = max(0., float(n @ np.array([-.38, -.58, .72]))) ** 14 * 1.5 + max(0., float(n @ np.array([.75, -.1, .65]))) ** 20 * .8
            cz = .55 + .45 * abs(n[2])
            wy = war[b0:b1, a0:a1]
            sz = np.array([1., .95, .94], 'float32')
            al = f[..., 3:4]
            wy *= 1 - al
            wy[..., :3] += f[..., :3] * cz
            wy[..., 3:] += al
            dod[b0:b1, a0:a1] = dod[b0:b1, a0:a1] * (1 - .8 * al) + (e[..., :1] * (.05 + .55 * u ** .5 * (.25 + pol)) + (al * .55 + e[..., 1:2] * .22) * pol * min(u * 5, 1) * .6 + e[..., 1:2] * .018 * min(u * 4, 1)) * sz
        ob2 = ob * (1 - war[..., 3:]) + war[..., :3] + dod
    else:
        ob2 = ob
    if calosc > 0:
        L = ob * (1 - kr) + TAF * kr
        ob2 = ob2 * (1 - calosc) + L * calosc
    # rysy świecą w chwili złożenia i gasną
    a = t - T_SKL
    if a > -.2:
        e = float(prog(-.2, .02, a)) * math.exp(-max(a, 0) / .42)
        fala = np.exp(-((np.hypot(xx - 540, yy - 700) - 1500 * max(a, 0)) / 150) ** 2)
        ob2 += (RYS * (e * .75 + 1.3 * fala * math.exp(-max(a, 0) / .5)))[..., None] * np.array([1., .95, .92], 'float32')
        ob2 += (fala * .10 * math.exp(-max(a, 0) / .22))[..., None]
    # odblask przesuwa się po tafli
    for t0, dl, m_ in ((2.75, 1.1, .50), (5.0, 1.5, .34)):
        q = (t - t0) / dl
        if 0 < q < 1:
            g = np.exp(-(((xx * .86 + yy * .5) - (50 + 1650 * q)) / 70) ** 2) + .5 * np.exp(-(((xx * .86 + yy * .5) - (-90 + 1650 * q)) / 22) ** 2)
            ob2 += (g * m_ * kr[..., 0] * (.35 + .65 * np.clip(.4 + sw, 0, 1)))[..., None]
    ob2 += .12 * rozmyj(np.clip(ob2 - .75, 0, 4), 10) + .10 * rozmyj(np.clip(ob2 - .6, 0, 4), 40)
    ob2 = kamera(ob2, 1.0 + .05 * float(prog(2.4, 7, t)) + .02 * math.exp(-max(a, 0) / .12) * (a > 0))
    return ton(ob2, 1.35, i)


CIEN = rozmyj(kr[..., 0], 70)[..., None]


def samo(t, i):
    return ton(drobinki(tlo_kl(t), t, 1.6), 1.35, i)


if __name__ == '__main__':
    start('21-szklo', klatka, SEK, 6.5, samo, 'arena-rozmyta')
