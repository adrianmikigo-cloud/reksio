"""Normalizacja logo WUEBBE do płótna 1180x1046 (zgodnie z założeniami polozenie() silnika).

Źródło: ../logo/Logo_Wuebbe.svg (pobrane 2026-12-24 z repo adrianmikigo-cloud/LL,
wuebbe/img/Logo_Wuebbe.svg; plik SVG wygenerowany tracerem VTracer).
Wynik: ../logo/logo_wuebbe_1180x1046.svg — ta sama grafika, przeskalowana tak, by
widoczny znak (bbox alfy) zajmował ~1020 px szerokości i był wyśrodkowany.
Uruchomienie: python3 normalizuj_logo.py  (wymaga resvg-py, Pillow, numpy)
"""
import io
import re
from pathlib import Path

import numpy as np
import resvg_py
from PIL import Image

TU = Path(__file__).resolve().parent
LOGO = TU.parent / 'logo'
SRC = LOGO / 'Logo_Wuebbe.svg'
DST = LOGO / 'logo_wuebbe_1180x1046.svg'
CW, CH = 1180, 1046
MAXW, MAXH = 1020, 880

src = SRC.read_text(encoding='utf-8')
m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', src)
vx, vy, vw, vh = (float(v) for v in m.groups())
inner = re.search(r'<svg[^>]*>(.*)</svg>', src, re.S).group(1)

# bbox widocznej grafiki w renderze źródłowym
arr = np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=src, width=2000)))).convert('RGBA'))
alpha = arr[..., 3] > 12
ys, xs = np.where(alpha)
rw, rh = arr.shape[1], arr.shape[0]
bx0, bx1 = vx + vw * xs.min() / rw, vx + vw * (xs.max() + 1) / rw
by0, by1 = vy + vh * ys.min() / rh, vy + vh * (ys.max() + 1) / rh
bw, bh = bx1 - bx0, by1 - by0
scale = min(MAXW / bw, MAXH / bh)
tx = (CW - bw * scale) / 2 - bx0 * scale
ty = (CH - bh * scale) / 2 - by0 * scale
print(f"zrodlo viewBox={vx},{vy},{vw}x{vh}  bbox={bx0:.0f}..{bx1:.0f} x {by0:.0f}..{by1:.0f}")
print(f"skala={scale:.4f}  translate=({tx:.1f},{ty:.1f})  wynik {bw*scale:.0f}x{bh*scale:.0f} na {CW}x{CH}")

out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}">'
       f'<g transform="translate({tx:.3f} {ty:.3f}) scale({scale:.6f})">{inner}</g></svg>')
DST.write_text(out, encoding='utf-8')
print("zapisano:", DST)
