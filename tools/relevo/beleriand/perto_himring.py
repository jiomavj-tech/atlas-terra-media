"""Himring de perto, em Beleriand: a colina larga de topo plano onde Maedhros fez sua fortaleza, vigiando o leste contra Angband.
Desenho do Atlas. Uso: python3 perto_himring.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
IX, IY, IR = 537.6, 171.0, 6.5           # o alto da colina
def relevo(L, xs, ys, base, w, h):
    d = np.hypot(xs-IX, (ys-IY)*1.08)
    # de perto a colina é larga e de topo plano (o livro a descreve assim), não uma ponta
    larga = cv2.GaussianBlur(base, (0, 0), 3.0*w/(L.X1-L.X0))
    topo = 0.36
    # o corpo da colina: o relevo de fora, alisado e remapeado; onde ele passa de 0,5 o topo fica plano
    rem = 0.13+(topo-0.13)*suave((larga-0.13)/0.42)
    k = suave((larga-0.10)/0.08)
    hh = larga*(1-k)+rem*k
    platô = suave((IR-d)/2.5)
    hh = hh*(1-platô)+topo*platô
    rid = ruido(w, h, 7, 3, 3)
    hh = hh+rid*suave((hh-0.10)/0.15)*(1-suave((hh-0.33)/0.03))*0.010
    return hh
def pinta(L, T):
    xs, ys, n2 = T['xs'], T['ys'], T['n2']
    d = np.hypot(xs-IX, (ys-IY)*1.08)
    # o alto: grama fria e rala (Himring quer dizer sempre-frio), com o pátio de pedra da fortaleza
    alto = suave((IR+0.5-d)/1.5)
    T['col'] = T['col']*(1-alto[..., None]*0.6)+C(126, 140, 112)*(1+n2*0.08)*alto[..., None]*0.6
    pat = suave((3.1-d)/0.3)
    T['col'] = T['col']*(1-pat[..., None]*0.85)+C(160, 156, 146)*(1+n2*0.05)*pat[..., None]*0.85
    T['proprio'] = alto
def modelos(L):
    ST, ST2, TE = '#a9a397', '#8d877c', '#4a4440'
    MOD = []; TOPS = []
    z = L.gz(IX, IY)
    anel = [[round(IX+np.cos(a)*3.3, 2), round(IY+np.sin(a)*3.3/1.08, 2)] for a in np.linspace(0, 2*np.pi, 29)]
    MOD.append(['wall', anel, 0.9, ST2, 0.25])
    for a in np.linspace(0, 2*np.pi, 7)[:-1]:
        MOD.append(['cylA', round(IX+np.cos(a)*3.3, 2), round(IY+np.sin(a)*3.3/1.08, 2), z-0.2, z+1.35, 0.32, 0.3, 8, ST])
    # a torre de Maedhros e o salão
    MOD.append(['cylA', round(IX, 2), round(IY-0.4, 2), z-0.2, z+3.2, 0.65, 0.58, 10, ST])
    MOD.append(['cylA', round(IX, 2), round(IY-0.4, 2), z+3.2, z+3.5, 0.72, 0.72, 10, ST2])
    MOD.append(['cylA', round(IX, 2), round(IY-0.4, 2), z+3.5, z+4.4, 0.6, 0.04, 10, TE])
    MOD.append(['boxA', round(IX+0.4, 2), round(IY+1.3, 2), 1.3, 0.55, z-0.2, z+1.1, 0.0, ST, TE])
    # o portão, virado para o sul
    MOD.append(['boxA', round(IX, 2), round(IY+3.05, 2), 0.55, 0.3, z-0.2, z+1.6, 0.0, ST, ST])
    MOD.append(['boxA', round(IX, 2), round(IY+3.38, 2), 0.28, 0.03, z-0.1, z+0.9, 0.0, '#2a2622'])
    TOPS.append([round(IX, 2), round(IY, 2), 4.6, 4.8])
    return MOD, TOPS, [IX, IY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'himring', 'Himring', (514, 148, 562, 196))
    L.fazer(relevo, pinta, modelos)
