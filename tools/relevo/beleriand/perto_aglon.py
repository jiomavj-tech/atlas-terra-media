"""Desfiladeiro de Aglon de perto, em Beleriand: a passagem estreita entre Dorthonion e as alturas de Himring,
onde soprava um vento frio do norte, guardada por Celegorm e Curufin com uma muralha e torres. Desenho do Atlas.
Uso: python3 perto_aglon.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, suave, C
RECT = (466, 150, 512, 196)
def eixo(ys): return 498.5+1.3*np.sin((ys-150.0)/9.0)
def paredes(xs, ys):
    d = np.abs(xs-eixo(ys))
    return suave((d-1.4)/2.6)
def relevo(L, xs, ys, base, w, h):
    p = paredes(xs, ys)
    fundo = np.minimum(base, 0.12)
    d = np.abs(xs-eixo(ys))
    # a oeste, a borda de Dorthonion vira um paredão; a leste, um espigão de Himring que desce aos poucos
    oeste = xs < eixo(ys)
    crista = np.where(oeste, 1.15*suave((d-1.4)/3.0)*np.exp(-np.maximum(d-7.0, 0)/6.0), suave((d-1.4)/3.0)*np.exp(-np.maximum(d-4.0, 0)/5.0))
    return fundo*(1-p)+np.maximum(base, 0.12)*p+0.15*crista
def pinta(L, T):
    xs, ys, n1 = T['xs'], T['ys'], T['n1']
    p = paredes(xs, ys)
    rocha = p*suave((3.5-np.abs(xs-eixo(ys)))/1.5)*(1-T['agua'])
    T['col'] = T['col']*(1-rocha[..., None]*0.5)+C(142, 136, 126)*(1+n1*0.12)*rocha[..., None]*0.5
    T['proprio'] = rocha
def modelos(L):
    PE, TE = '#9a948a', '#4c4a52'
    MOD = []; TOPS = []
    y = 173.0; x = float(eixo(np.array([y]))[0])
    # a muralha atravessando o desfiladeiro, com portão e duas torres
    # (12.191) a muralha em blocos que sobem as encostas, para não sumir dentro do chão
    for i in range(-13, 14):
        bx = x+i*0.2
        if abs(bx-x) < 0.55: continue
        za, zb = L.gz(bx-0.12, y), L.gz(bx+0.12, y)
        z0, z1 = min(za, zb), max(za, zb)
        MOD.append(['boxA', round(bx, 2), y, 0.24, 0.5, z0-0.3, z1+1.0, 0.0, PE, None])
        if i % 2 == 0:
            MOD.append(['boxA', round(bx, 2), y, 0.12, 0.55, z1+1.0, z1+1.18, 0.0, PE, None])
    # o portão entre as torres: arco de pedra e a porta escura
    zg = L.gz(x, y)
    MOD.append(['boxA', round(x, 2), y, 1.15, 0.42, zg+0.95, zg+1.25, 0.0, PE, None])
    MOD.append(['boxA', round(x, 2), y, 0.85, 0.3, zg-0.05, zg+0.95, 0.0, '#2a2420', None])
    for tx in (x-0.8, x+0.8):
        z = L.gz(tx, y)
        MOD.append(['cylA', round(tx, 2), y, z-0.1, z+1.9, 0.44, 0.38, 8, PE])
        MOD.append(['cylA', round(tx, 2), y, z+1.9, z+2.6, 0.46, 0.03, 8, TE])
    # uma torre de vigia no alto, de cada lado
    for tx, ty in ((x-4.6, 168.0), (x+4.6, 178.0)):
        z = L.gz(tx, ty)
        MOD.append(['cylA', tx, ty, z-0.1, z+2.0, 0.3, 0.26, 8, PE])
        MOD.append(['cylA', tx, ty, z+2.0, z+2.6, 0.32, 0.03, 8, TE])
    TOPS.append([round(x, 2), y, 2.3, 2.6])
    return MOD, TOPS, [round(x, 2), y]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'aglon', 'Aglon', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 59, 'arv': [70, 10.0, 22.0], 'tipos': [0]})
