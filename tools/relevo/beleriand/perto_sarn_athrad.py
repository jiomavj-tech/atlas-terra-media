"""Sarn Athrad de perto, em Beleriand: o Vau de Pedras do Gelion na estrada dos anões, com as pedras do vau,
onde Beren e os Elfos Verdes emboscaram os anões que voltavam do saque de Menegroth. Desenho do Atlas.
Uso: python3 perto_sarn_athrad.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
VX, VY = 631.8, 360.0            # o vau
MX, MY = 0.0, 0.0                # (sem túmulo aqui)
EST = [(606.0, 364.0), (620.0, 362.0), (VX, VY), (642.0, 357.0), (654.0, 353.0)]   # a estrada dos anões, de oeste a leste
def dseg(xs, ys, P):
    d = np.full(xs.shape, 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
        vx, vy = bx-ax, by-ay; t = np.clip(((xs-ax)*vx+(ys-ay)*vy)/(vx*vx+vy*vy), 0, 1)
        d = np.minimum(d, np.hypot(xs-ax-t*vx, ys-ay-t*vy))
    return d
def relevo(L, xs, ys, base, w, h):
    hh = base
    # o vau: o leito fica raso e largo no lugar da estrada
    dv = np.hypot((xs-VX)*0.6, ys-VY)
    vau = suave((2.2-dv)/1.2)*(L.amostra(L.WAT, xs, ys) > 0.3)
    hh = np.maximum(hh, hh*(1-vau)+0.055*vau)
    return hh
def pinta(L, T):
    xs, ys, n2, n1 = T['xs'], T['ys'], T['n2'], T['n1']
    de = dseg(xs, ys, EST)
    est = suave((0.55-de)/0.25)*(1-T['agua'])
    est = est*(0.75+0.25*n1[..., 0])
    T['col'] = T['col']*(1-est[..., None]*0.6)+C(150, 132, 100)*(1+n2*0.08)*est[..., None]*0.6
    dv = np.hypot((xs-VX)*0.6, ys-VY)
    raso = suave((2.0-dv)/0.8)*T['agua']
    T['col'] = T['col']*(1-raso[..., None]*0.45)+C(120, 140, 130)*raso[..., None]*0.45
    T['proprio'] = est
def modelos(L):
    MOD = []; TOPS = []
    rng = np.random.default_rng(14)
    # as pedras do vau, atravessando o rio na linha da estrada
    for k in range(12):
        f = k/11.0; x = VX-2.6+f*5.2+rng.uniform(-0.1, 0.1); y = VY+0.5-f*1.0+rng.uniform(-0.1, 0.1); s = rng.uniform(0.15, 0.22)
        MOD.append(['blobA', round(x, 2), round(y, 2), round(L.gz(x, y)-0.05, 2), [[s, 0], [s*0.95, s*0.35], [s*0.5, s*0.6], [0.02, s*0.65]], 7, '#8a847a'])
    TOPS.append([VX, VY, 0.4, 0.5])
    return MOD, TOPS, [VX, VY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'sarn-athrad', 'Sarn Athrad', (608, 336, 652, 380))
    L.fazer(relevo, pinta, modelos, {'seed': 71, 'arv': [120, 7.0, 26.0]})
