"""Krople na szybie i obiektywie: małe, naturalne — soczewka, refleks i cienka obwódka.

Kropla nie jest białym kółkiem: środek załamuje światło (ciemniejszy), z boku ma jasny
refleks, a cała jest mniejsza niż w tanich efektach. Rysowanie idzie na gotowych
„sprite'ach”, więc setki kropli na klatkę nie zwalniają renderu.
"""
import math
import numpy as np

_S = {}


def _sprite(r):
    """Maska jednej kropli: core (zaciemnienie), rim (obwódka), spec (refleks)."""
    s = max(2, int(math.ceil(r * 2.6)))
    yy, xx = np.mgrid[-s:s + 1, -s:s + 1].astype('float32')
    d = np.hypot(xx, yy)
    core = np.exp(-(d / max(r * 1.12, .6)) ** 4)
    rim = np.exp(-((d - r * .92) / max(r * .30, .42)) ** 2) * np.clip(.55 - (xx + yy) / (r * 2.6), 0, 1)
    spec = np.exp(-(((xx + r * .40) ** 2 + (yy + r * .44) ** 2) / (2 * max(r * .30, .34) ** 2)))
    kol = np.array([.86, .92, 1.], 'float32')
    return (core.astype('float32'), (rim[..., None] * kol).astype('float32'),
            (spec[..., None] * kol).astype('float32'), s)


def _sp(r):
    k = round(float(r), 1)
    if k not in _S:
        _S[k] = _sprite(k)
    return _S[k]


class Krople:
    """Krople w trzech wielkościach: mgiełka (1–2 px), średnie (2,5–4,5 px), duże (5–8 px)."""

    def __init__(s, ziarno=0, mikro=340, male=80, duze=14, od_y=0., splyw=True):
        r = np.random.default_rng(ziarno)
        gr = [(mikro, 1.0, 2.0, .50), (male, 2.5, 4.5, .34), (duze, 5.0, 8.0, .17)]
        poz = []
        for n, a, b, kry in gr:
            x = r.uniform(-8, 1088, n)
            y = r.uniform(od_y, 1920, n)
            rr = r.uniform(a, b, n)
            v = r.uniform(.5, 2.2, n) if splyw else np.zeros(n)
            k = kry * r.uniform(.65, 1.3, n)
            for i in range(n):
                poz.append((float(x[i]), float(y[i]), round(float(rr[i]), 1), float(v[i]), float(k[i])))
        poz.sort(key=lambda p: p[2])
        s.poz = poz

    def rys(s, ob, t, ile=1.):
        """Kładzie krople na obrazie; ile = 0..1 (parowanie)."""
        if ile <= .015:
            return ob
        H, W = ob.shape[:2]
        t = float(t)
        for x, y, rr, v, k in s.poz:
            core, rim, spec, sz = _sp(rr)
            cy = (y + v * 42. * t) % (H + 90) - 45
            ix, iy = int(x) - sz, int(cy) - sz
            if ix < 0 or iy < 0 or ix + 2 * sz + 1 > W or iy + 2 * sz + 1 > H:
                continue
            a = k * ile
            p = ob[iy:iy + 2 * sz + 1, ix:ix + 2 * sz + 1]
            p *= (1 - core * a * .55)[..., None]
            p += rim * a * .26 + spec * a * .55
        return ob
