"""Afina de leve o rosto na foto da Dani (pedido de 30/11/2026).

Deformação local, só da bochecha para baixo: puxa os lados do rosto um pouco
para o centro com queda suave, sem mexer nos olhos nem no fundo.
Uso: python afinar_rosto.py [intensidade]   (padrão 0.11)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PASTA = Path(__file__).resolve().parent / "fotos"
k_max = float(sys.argv[1]) if len(sys.argv) > 1 else 0.11

im = Image.open(PASTA / "foto_danii_fundo_tv.jpg").convert("RGB")
a = np.asarray(im).astype(np.float32)
H, W, _ = a.shape
s = W / 1500  # medidas tiradas na versão de 1500 px de largura
cx, cy = 365 * s, 1045 * s
olhos, queixo = 1000 * s, 1135 * s
R = 150 * s

x0, x1 = int(cx - R * 1.6), int(cx + R * 1.6)
y0, y1 = int(olhos - R), int(queixo + R * 0.8)
ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
dx, dy = (xs - cx) / (R * 1.0), (ys - cy) / (R * 1.1)  # não passa da parede escura à esquerda
queda = np.clip(1 - np.sqrt(dx * dx + dy * dy), 0, 1) ** 1.5
vert = np.clip((ys - olhos) / (queixo - olhos), 0, 1) ** 0.8
k = k_max * queda * vert

sx = cx + (xs - cx) * (1 + k)
xi = np.floor(sx).astype(int)
f = (sx - xi)[..., None]
yi = ys.astype(int)
p0 = a[yi, np.clip(xi, 0, W - 1)]
p1 = a[yi, np.clip(xi + 1, 0, W - 1)]
out = a.copy()
out[y0:y1, x0:x1] = p0 * (1 - f) + p1 * f

res = Image.fromarray(out.clip(0, 255).astype(np.uint8))
res.save(PASTA / "foto_danii_fundo_tv_retocada.jpg", quality=94)

box = (int(cx - R * 1.4), int(olhos - R * 0.9), int(cx + R * 1.4), int(queixo + R * 0.6))
antes, depois = im.crop(box), res.crop(box)
w, h = antes.size
comp = Image.new("RGB", (w * 2 + 20, h), "white")
comp.paste(antes, (0, 0))
comp.paste(depois, (w + 20, 0))
comp.thumbnail((1200, 700))
comp.save(PASTA.parent / "dani-antes-depois.jpg")
print("ok")

# ── Papada (pedido de 30/11/2026): puxa o pescoço para cima por baixo do
# queixo, encolhendo a dobra entre o queixo e o pescoço, com queda suave.
a2 = np.asarray(res).astype(np.float32)
d_max = 26 * s
yA, yB = int(queixo - 25 * s), int(queixo + 95 * s)
xA, xB = int(cx - 150 * s), int(cx + 130 * s)
ys, xs = np.mgrid[yA:yB, xA:xB].astype(np.float32)
t = (ys - yA) / (yB - yA)
perfil = np.sin(np.pi * t) ** 1.2                      # zero nas pontas, máximo no meio
lado = np.clip(1 - np.abs(xs - (cx - 10 * s)) / (125 * s), 0, 1) ** 1.3
sy = ys + d_max * perfil * lado
yi = np.floor(sy).astype(int)
f = (sy - yi)[..., None]
xi = xs.astype(int)
q0 = a2[np.clip(yi, 0, H - 1), xi]
q1 = a2[np.clip(yi + 1, 0, H - 1), xi]
a2[yA:yB, xA:xB] = q0 * (1 - f) + q1 * f
res2 = Image.fromarray(a2.clip(0, 255).astype(np.uint8))
res2.save(PASTA / "foto_danii_fundo_tv_retocada.jpg", quality=94)
box = (int(cx - R * 1.4), int(olhos - R * 0.9), int(cx + R * 1.4), int(queixo + R * 0.9))
antes, depois = im.crop(box), res2.crop(box)
w, h = antes.size
comp = Image.new("RGB", (w * 2 + 20, h), "white")
comp.paste(antes, (0, 0))
comp.paste(depois, (w + 20, 0))
comp.thumbnail((1200, 760))
comp.save(PASTA.parent / "dani-antes-depois.jpg")
print("papada ok")
