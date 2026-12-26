"""Assa o relevo de Beleriand para o motor 3D: altura (com as matas no canal azul), luz e textura,
gravados em imagens/relevo/ com a impressão digital no nome.
Uso: python3 assar_beleriand.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, sys, os, hashlib, shutil
from PIL import Image
from scipy import ndimage as nd
SRC, DST = sys.argv[1], sys.argv[2]
hgt = np.load(os.path.join(SRC, 'hgt.npy')); water = np.load(os.path.join(SRC, 'water.npy'))
fm = np.load(os.path.join(SRC, 'forest.npy')); snow = np.load(os.path.join(SRC, 'snow.npy'))
MW, MH = 800, 760
GW, GH = 400, 380
h = cv2.resize(hgt, (GW, GH), interpolation=cv2.INTER_AREA); h = np.maximum(h, -0.04)
enc = np.clip((h+0.05)/1.25, 0, 1)*65535; hi = (enc//256).astype(np.uint8); lo = (enc % 256).astype(np.uint8)
mata = (np.clip(cv2.resize(fm, (GW, GH), interpolation=cv2.INTER_AREA), 0, 1)*255).astype(np.uint8)
Image.fromarray(np.dstack([hi, lo, mata]), 'RGB').save(os.path.join(SRC, 'blr_hm.png'), optimize=True)
W, H = MW, MH; HS = 46*1.05
hf = cv2.resize(hgt, (W, H), interpolation=cv2.INTER_AREA)*HS
gy, gx = np.gradient(hf); L = np.array([-0.62, -0.55, 0.56]); L /= np.linalg.norm(L)
n = np.dstack([-gx, -gy, np.ones_like(hf)]); n /= np.linalg.norm(n, axis=2, keepdims=True); lam = np.clip(n@L, 0, 1)
s = 0.5; hs = cv2.resize(hf, (int(W*s), int(H*s))); yy, xx = np.mgrid[0:hs.shape[0], 0:hs.shape[1]].astype(np.float32)
sx, sy = L[0]/np.hypot(L[0], L[1]), L[1]/np.hypot(L[0], L[1]); tanE = L[2]/np.hypot(L[0], L[1]); sh = np.zeros_like(hs)
for t in range(1, 160):
    d = float(t); hh = nd.map_coordinates(hs, [yy+sy*d, xx+sx*d], order=1, mode='nearest'); sh = np.maximum(sh, np.clip((hh-(hs+d/s*tanE))/2.5, 0, 1))
sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 1.2), (W, H))
ao = np.clip(1-(cv2.GaussianBlur(hf, (0, 0), 9)-hf)*0.05, 0.55, 1)
flatL = float(L[2])
light = (0.55+0.62*(lam-flatL)+0.45*flatL)*(1-0.5*sh)*ao
wat = cv2.resize(water, (W, H), interpolation=cv2.INTER_AREA); sn = cv2.resize(snow, (W, H), interpolation=cv2.INTER_AREA)
Image.fromarray((np.dstack([np.clip(light/1.3, 0, 1), np.clip(sn, 0, 1), np.clip(wat, 0, 1)])*255).astype(np.uint8), 'RGB').save(os.path.join(SRC, 'blr_lm.png'), optimize=True)
os.makedirs(DST, exist_ok=True)
out = {}
for nome, arq, ext in (('relevo', 'blr_hm.png', 'png'), ('luz', 'blr_lm.png', 'png'), ('textura', 'blr_tex.webp', 'webp')):
    b = open(os.path.join(SRC, arq), 'rb').read(); dig = hashlib.sha256(b).hexdigest()[:10]
    fn = 'beleriand-%s-%s.%s' % (nome, dig, ext); open(os.path.join(DST, fn), 'wb').write(b); out[nome] = fn
    print(fn, len(b))
import json; json.dump(out, open(os.path.join(SRC, 'arquivos.json'), 'w'))
