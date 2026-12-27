"""Amon Rûdh de perto, em Beleriand: a colina nua e solitária, de encostas de pedra e o alto coberto de flores vermelhas,
com a porta escondida da casa de Mîm, onde Túrin e o seu bando se abrigaram. Desenho do Atlas.
Uso: python3 perto_amon_rudh.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
IX, IY = 284.0, 421.6
def relevo(L, xs, ys, base, w, h):
    d = np.hypot(xs-IX, (ys-IY)*1.05)
    # encostas íngremes de pedra e o alto arredondado e largo
    corpo = suave((9.5-d)/5.5)
    rid = (1-np.abs(ruido(w, h, 10, 4, 5)))**2
    rug = ruido(w, h, 22, 3, 6)
    morro = np.minimum(base, 0.15)+0.15*corpo+rid*corpo*0.025+rug*corpo*0.006
    k = suave((12.0-d)/2.5)
    hh = base*(1-k)+morro*k
    # a saliência da porta, a meia altura na encosta sul
    sal = suave((1.2-np.hypot(xs-PX_, (ys-PY_)*1.6))/0.6)
    zs = float(0.14+0.15*suave((9.5-np.hypot(PX_-IX, (PY_-IY)*1.05))/5.5))
    hh = hh*(1-sal)+zs*sal
    return hh
PX_, PY_ = IX+0.6, IY+5.2          # a porta de Mîm
def pinta(L, T):
    xs, ys, n1, n2, ht = T['xs'], T['ys'], T['n1'], T['n2'], T['ht']
    d = np.hypot(xs-IX, (ys-IY)*1.05)
    nua = suave((8.0-d)/2.5)
    T['col'] = T['col']*(1-nua[..., None]*0.8)+C(128, 122, 110)*(1+n2*0.12)*nua[..., None]*0.8
    # as flores vermelhas no alto, em manchas
    salp = suave((ruido(L.TW, L.TH, 260, 2, 11)+0.05)/0.25)
    fl = suave((5.6-d)/2.2)*(0.45+0.55*salp)*suave((n1[..., 0]+0.6)/0.5)
    T['col'] = T['col']*(1-fl[..., None]*0.6)+C(150, 46, 40)*(1+n2*0.15)*fl[..., None]*0.6
    T['proprio'] = nua
def modelos(L):
    MOD = []; TOPS = []
    z = L.gz(PX_, PY_)
    # a porta escura na pedra, virada para o sul, e pedras soltas na saliência
    MOD.append(['boxA', round(PX_, 2), round(PY_-0.45, 2), 0.45, 0.06, z-0.2, z+0.9, 0.0, '#1c1916'])
    MOD.append(['boxA', round(PX_, 2), round(PY_-0.5, 2), 0.7, 0.25, z+0.85, z+1.15, 0.0, '#77726a', None])   # verga reta, sem telhado (12.182)
    rng = np.random.default_rng(9)
    for _ in range(6):
        x = PX_+rng.uniform(-1.1, 1.1); y = PY_+rng.uniform(-0.1, 0.7); s = rng.uniform(0.12, 0.25)
        MOD.append(['blobA', round(x, 2), round(y, 2), round(L.gz(x, y)-0.05, 2), [[s, 0], [s*0.9, s*0.6], [s*0.4, s*1.0], [0.02, s*1.15]], 6, '#7d776d'])
    zt = L.gz(IX, IY)
    TOPS.append([round(IX, 2), round(IY, 2), 0.8, 1.0])
    return MOD, TOPS, [IX, IY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'amon-rudh', 'Amon Rûdh', (262, 400, 306, 444))
    L.fazer(relevo, pinta, modelos)
