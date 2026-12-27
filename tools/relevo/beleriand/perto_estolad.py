"""Estolad de perto, em Beleriand: a terra do acampamento, ao sul de Nan Elmoth, onde os primeiros Homens que vieram
a Beleriand, o povo de Bëor e o de Marach, moraram nos primeiros anos. Cabanas de madeira e tendas, fogueiras, campos
lavrados em faixas e caminhos de terra. Desenho do Atlas. Uso: python3 perto_estolad.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (548, 432, 596, 480)
ALDEIAS = [(566.0, 452.0, 3.0), (578.5, 460.5, 2.6), (570.0, 466.0, 2.2)]
def relevo(L, xs, ys, base, w, h):
    return base
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    m = 1-T['agua']
    campo = np.zeros_like(xs); terreiro = np.zeros_like(xs)
    for x, y, r in ALDEIAS:
        d = np.hypot(xs-x, ys-y)
        campo = np.maximum(campo, suave((r+3.5-d)/1.5)*suave((d-r)/0.6))
        terreiro = np.maximum(terreiro, suave((r-d)/0.6))
    faixa = (np.sin((xs*0.8-ys*0.5)*2.4) > 0).astype(np.float32)[..., None]
    cc = np.where(faixa > 0, C(176, 160, 96), C(126, 140, 74))
    T['col'] = T['col']*(1-(campo*m)[..., None]*0.55)+cc*(campo*m)[..., None]*0.55
    T['col'] = T['col']*(1-(terreiro*m)[..., None]*0.5)+C(150, 136, 104)*(1+n1*0.1)*(terreiro*m)[..., None]*0.5
    T['proprio'] = np.maximum(campo, terreiro)*m
def modelos(L):
    MAD, TE, LONA = '#7a5a3a', '#5a4630', '#d8ccb0'
    MOD = []; TOPS = []; rng = np.random.default_rng(149)
    for x0, y0, r in ALDEIAS:
        for k in range(int(r*6)):
            a = rng.uniform(0, 6.28); rr = np.sqrt(rng.uniform(0.05, 1))*(r-0.3)
            x, y = x0+np.cos(a)*rr, y0+np.sin(a)*rr; z = L.gz(x, y)
            if rng.random() < 0.55:
                MOD.append(['boxA', round(x, 2), round(y, 2), 0.26, 0.17, z-0.05, z+0.32, round(float(a), 2), MAD, TE])
            else:
                rt = float(rng.uniform(0.2, 0.3))
                MOD.append(['cylA', round(x, 2), round(y, 2), z-0.05, z+rt*2.2, rt, 0.02, 6, LONA])
        z = L.gz(x0, y0)
        MOD.append(['capA', x0, y0, z+0.03, 0, 0.09, 8, [1.0, 0.6, 0.2, 1.0]])
        TOPS.append([x0, y0, 0.6, 0.8])
    return MOD, TOPS, [572.0, 458.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'estolad', 'Estolad', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 151, 'arv': [90, 9.0, 24.0], 'tipos': [1, 2]})
