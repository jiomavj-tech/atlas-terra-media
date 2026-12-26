"""Ivrin de perto, em Beleriand: a lagoa clara ao pé das Ered Wethrin, onde a água cai da montanha em cascata
e de onde sai o Narog para o sul. Túrin bebeu ali e voltou a si. Desenho do Atlas.
Uso: python3 perto_ivrin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (178, 242, 224, 290)
def lago(L, xs, ys):
    from scipy import ndimage as nd
    m = nd.binary_fill_holes(L.WAT > 0.4).astype(np.float32)
    return L.amostra(cv2.GaussianBlur(m, (0, 0), 2.2), xs, ys)
CX, CY = 200.0, 267.5            # o meio da lagoa
QX, QY = 199.0, 261.2            # o pé da cascata, na margem norte
TOPO_Q = (199.4, 257.0)          # o alto da cascata
def relevo(L, xs, ys, base, w, h):
    lg = lago(L, xs, ys)
    hh = base*(1-suave((lg-0.3)/0.3))+0.07*suave((lg-0.3)/0.3)
    # a garganta da cascata: um corte estreito na encosta norte até a lagoa
    t = np.clip(((xs-QX)*(TOPO_Q[0]-QX)+(ys-QY)*(TOPO_Q[1]-QY))/((TOPO_Q[0]-QX)**2+(TOPO_Q[1]-QY)**2), 0, 1)
    dq = np.hypot(xs-(QX+t*(TOPO_Q[0]-QX)), ys-(QY+t*(TOPO_Q[1]-QY)))
    corte = suave((1.1-dq)/0.6)*suave((ys-(TOPO_Q[1]-1.5))/1.0)
    hh = hh-corte*0.03
    return hh
def pinta(L, T):
    xs, ys, n2 = T['xs'], T['ys'], T['n2']
    lg = suave((lago(L, xs, ys)-0.42)/0.12)
    T['agua'] = np.maximum(T['agua'], lg)
    # água clara: mais verde-azulada e mais clara que a dos rios
    T['col'] = T['col']*(1-lg[..., None])+C(70, 132, 150)*(1+n2*0.04)*lg[..., None]
    T['agua_propria'] = lg
    # a cascata: espuma branca descendo a encosta e na lagoa, ao pé dela
    t = np.clip(((xs-QX)*(TOPO_Q[0]-QX)+(ys-QY)*(TOPO_Q[1]-QY))/((TOPO_Q[0]-QX)**2+(TOPO_Q[1]-QY)**2), 0, 1)
    dq = np.hypot(xs-(QX+t*(TOPO_Q[0]-QX)), ys-(QY+t*(TOPO_Q[1]-QY)))
    q = suave((0.45-dq)/0.2)*suave((ys-(TOPO_Q[1]-0.5))/0.5)
    pe = np.exp(-(((xs-QX)/1.3)**2+((ys-(QY+1.0))/0.9)**2))*lg
    esp = np.clip(q+pe*(0.6+0.6*n2[..., 0]), 0, 1)
    T['col'] = T['col']*(1-esp[..., None])+C(222, 232, 236)*esp[..., None]
    T['agua'] = np.maximum(T['agua'], q)
    T['proprio'] = np.maximum(lg, q)
def modelos(L):
    MOD = []; TOPS = []
    z0 = L.gz(QX, QY+0.3); z1 = L.gz(*TOPO_Q)
    # a cascata: uma lâmina de água branca do alto da encosta até a lagoa, em três degraus
    for k in range(3):
        a = k/3; b = (k+1)/3
        x = QX+(TOPO_Q[0]-QX)*(a+b)/2; y = QY+(TOPO_Q[1]-QY)*(a+b)/2
        za = z0+(z1-z0)*a; zb = z0+(z1-z0)*b
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.32, 0.07, round(za-0.15, 2), round(zb+0.05, 2), 0.0, '#e4ecf0'])
    TOPS.append([round(CX, 2), round(CY, 2), 0.3, 0.4])
    return MOD, TOPS, [CX, CY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'ivrin', 'Ivrin', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 59, 'arv': [90, 8.0, 24.0]})
