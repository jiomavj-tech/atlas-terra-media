"""Eglarest de perto, em Beleriand: o porto do sul das Falas, na foz do Nenning, cidade de Círdan, com os molhes de pedra,
o porto abrigado, os navios e a torre. Desenho do Atlas. O mesmo desenho de porto serve a Brithombar (perto_brithombar.py).
Uso: python3 perto_eglarest.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
def porto(slug, nome, rect, P, seed):
    """P: centro da cidade (cx, cy), boca do porto (bx, by) no mar, raio do porto rp e o lado do mar (direção, em radianos)."""
    cx, cy = P['c']; bx, by = P['boca']; rp = P['rp']
    def canal(xs, ys):
        if not P.get('canal'): return np.zeros_like(xs)
        (ax, ay), (bx_, by_) = P['canal']; vx, vy = bx_-ax, by_-ay
        t = np.clip(((xs-ax)*vx+(ys-ay)*vy)/(vx*vx+vy*vy), 0, 1)
        return suave((P.get('lc', 1.1)-np.hypot(xs-ax-t*vx, ys-ay-t*vy))/0.5)
    def relevo(L, xs, ys, base, w, h):
        # a água do porto e da costa perto da cidade fica plana, para os navios boiarem
        db = np.hypot(xs-bx, ys-by)
        plano = suave((rp+3-db)/5.0)*suave((0.01-base)/0.02)
        hh = base*(1-plano)+(-0.005)*plano
        cn = canal(xs, ys); hh = hh*(1-cn)+(-0.005)*cn
        # o chão da cidade, um pouco acima do mar e plano
        dc = np.hypot(xs-cx, ys-cy)
        H0 = float(L.amostra(cv2.GaussianBlur(L.hgt, (0, 0), 3), np.array([[cx]]), np.array([[cy]]))[0, 0])
        cid = suave((P['rc']+0.8-dc)/2.5)*suave((base-0.0)/0.02)
        hh = hh*(1-cid*0.8)+H0*cid*0.8
        return hh
    def pinta(L, T):
        xs, ys, n2 = T['xs'], T['ys'], T['n2']
        dc = np.hypot(xs-cx, ys-cy)
        cn = canal(xs, ys); T['agua'] = np.maximum(T['agua'], cn)
        T['col'] = T['col']*(1-cn[..., None])+C(60, 112, 138)*cn[..., None]
        cid = suave((P['rc']-dc+T['n1'][..., 0]*1.5)/1.2)*(1-T['agua'])
        T['col'] = T['col']*(1-cid[..., None]*0.45)+C(170, 164, 140)*(1+n2*0.08)*cid[..., None]*0.45
        T['proprio'] = cid
    def modelos(L):
        ST, ST2, TE, TELHA = '#e2ddd0', '#c6c0b2', '#7f93a8', '#6f7f92'
        MOD = []; TOPS = []
        # os molhes: dois braços de pedra saindo da costa e abraçando o porto
        for braco in P['molhes']:
            MOD.append(['wall', [[round(x, 2), round(y, 2)] for x, y in braco], 0.35, ST2, 0.4])
            x, y = braco[-1]; z = max(L.gz(x, y), -0.3)
            MOD.append(['cylA', round(x, 2), round(y, 2), z-0.3, z+1.6, 0.28, 0.24, 8, ST])
            MOD.append(['cylA', round(x, 2), round(y, 2), z+1.6, z+2.1, 0.26, 0.04, 8, TELHA])
        # navios no porto, de velas brancas
        for x, y, a in P['navios']:
            MOD.append(['boat', round(x, 2), round(y, 2), a, '#f2eee4', '#5a4634'])   # a vela é uma cor; com 1 saía preta (12.185)
        # as casas da cidade, brancas de telhado azul-acinzentado, fora da água
        rng = np.random.default_rng(seed); n = 0; t = 0
        while n < P['casas'] and t < 2000:
            t += 1; a = rng.uniform(0, 2*np.pi); rr = np.sqrt(rng.uniform(0.03, 1))*P['rc']
            x, y = cx+np.cos(a)*rr, cy+np.sin(a)*rr
            if L.amostra(L.WAT, np.array([[x]]), np.array([[y]]))[0, 0] > 0.25: continue
            if np.hypot(x-P['torre'][0], y-P['torre'][1]) < 1.0: continue
            w_, d_, h_ = rng.uniform(0.28, 0.5), rng.uniform(0.22, 0.38), rng.uniform(0.35, 0.7)
            z = L.gz(x, y); MOD.append(['boxA', round(x, 2), round(y, 2), w_/2, d_/2, z-0.1, z+h_, round(float(rng.uniform(0, 3.14)), 2), ST, TE]); n += 1
        # a torre de Círdan
        tx, ty = P['torre']; z = L.gz(tx, ty)
        MOD.append(['cylA', round(tx, 2), round(ty, 2), z-0.2, z+3.0, 0.42, 0.36, 10, ST])
        MOD.append(['cylA', round(tx, 2), round(ty, 2), z+3.0, z+3.25, 0.46, 0.46, 10, ST2])
        MOD.append(['cylA', round(tx, 2), round(ty, 2), z+3.25, z+4.1, 0.4, 0.03, 10, TELHA])
        TOPS.append([round(tx, 2), round(ty, 2), 4.3, 4.5])
        return MOD, TOPS, [cx, cy]
    L = Lugar(sys.argv[1], sys.argv[2], slug, nome, rect)
    return L.fazer(relevo, pinta, modelos)
if __name__ == '__main__':
    porto('eglarest', 'Eglarest', (44, 452, 92, 494), {
        'c': (70.5, 479.5), 'rc': 4.6, 'boca': (62.5, 473.0), 'rp': 3.5, 'torre': (66.8, 476.6),
        'canal': [(61.5, 473.0), (68.8, 472.6)], 'lc': 1.2,
        'molhes': [[(64.6, 469.4), (62.4, 470.0), (60.6, 471.4)], [(64.6, 476.4), (62.4, 476.0), (60.6, 474.6)]],
        'navios': [(62.4, 472.2, 0.15), (61.9, 474.0, -0.25), (65.2, 472.9, 0.05)], 'casas': 46}, 31)
