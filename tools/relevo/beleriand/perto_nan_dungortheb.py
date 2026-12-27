"""Nan Dungortheb de perto, em Beleriand: o vale escuro entre os paredões de Ered Gorgoroth e a cerca de Melian,
onde moravam as aranhas da raça de Ungoliant. Chão cinzento, árvores mortas e teias esticadas entre elas.
Beren e, muito antes, Fingon e os Noldor que atravessaram o vale passaram por ali com medo. Desenho do Atlas.
Uso: python3 perto_nan_dungortheb.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (412, 250, 458, 288)
def relevo(L, xs, ys, base, w, h):
    return base
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    vale = suave((ys-258.0)/2.5)*(1-T['agua'])
    # o chão do vale: cinzento, sem vida, com manchas escuras
    manchas = suave((ruido(L.TW, L.TH, 50, 3, 11)+0.05)/0.25)
    cor = C(92, 88, 80)*(1-manchas[..., None]*0.35)
    T['col'] = T['col']*(1-vale[..., None]*0.7)+cor*(1+n1*0.1)*vale[..., None]*0.7
    T['proprio'] = vale
def modelos(L):
    MOD = []; TREES = []; rng = np.random.default_rng(113)
    mortas = []
    t = 0
    while len(mortas) < 120 and t < 8000:
        t += 1; x = rng.uniform(RECT[0]+3, RECT[2]-3); y = rng.uniform(261, RECT[3]-3)
        X = np.array([[x]], np.float32); Y = np.array([[y]], np.float32)
        if L.amostra(L.WAT, X, Y)[0, 0] > 0.2: continue
        z = L.gz(x, y); hgt = float(rng.uniform(1.0, 1.8))   # mais altas e escuras, para se verem (12.174)
        # árvore morta: tronco fino e cinzento, com dois galhos
        MOD.append(['cylA', round(x, 2), round(y, 2), round(z-0.05, 2), round(z+hgt, 2), 0.09, 0.02, 5, '#2a2624'])
        for a in rng.uniform(0, 6.28, 4):
            r_ = float(rng.uniform(0.18, 0.34)); bx, by = x+np.cos(a)*r_, y+np.sin(a)*r_
            MOD.append(['cylA', round(bx, 2), round(by, 2), round(z+hgt*float(rng.uniform(0.45, 0.7)), 2), round(z+hgt*float(rng.uniform(0.8, 1.0)), 2), 0.035, 0.008, 4, '#2a2624'])
        mortas.append((x, y, z, hgt))
    # teias: lençóis claros e meio transparentes entre árvores vizinhas
    n = 0
    for i, (x, y, z, hg) in enumerate(mortas):
        for (x2, y2, z2, h2) in mortas[i+1:]:
            d = np.hypot(x2-x, y2-y)
            if 0.5 < d < 2.2 and rng.random() < 0.5 and n < 90:
                mx, my = (x+x2)/2, (y+y2)/2; a = float(np.arctan2(y2-y, x2-x))
                zb = min(z, z2)+0.15; zt = zb+min(hg, h2)*0.7
                # a teia em fios: vários fios finos esticados de um tronco ao outro, em alturas diferentes (12.174)
                for k in range(5):
                    zk = zb+(zt-zb)*k/4.0
                    MOD.append(['boxA', round(mx, 2), round(my, 2), round(d/2, 2), 0.012, round(zk, 3), round(zk+0.014, 3), round(a, 2), [0.94, 0.94, 0.9, 0.55], None])
                n += 1
    return MOD, [[435.0, 268.0, 1.0, 1.0]], [435.0, 268.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'nan-dungortheb', 'Nan Dungortheb', RECT)
    L.fazer(relevo, pinta, modelos)
