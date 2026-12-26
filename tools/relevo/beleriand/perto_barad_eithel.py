"""Barad Eithel de perto, em Beleriand: a fortaleza de Fingolfin (e depois de Fingon) junto à nascente do Sirion,
na encosta leste das Ered Wethrin, vigiando a planície. Desenho do Atlas.
Uso: python3 perto_barad_eithel.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
FX, FY, FR = 285.0, 185.5, 3.0          # o terraço da fortaleza
NX, NY = 289.4, 187.6                   # a nascente, ao pé do terraço
def relevo(L, xs, ys, base, w, h):
    H0 = float(L.amostra(cv2.GaussianBlur(L.hgt, (0, 0), 2), np.array([[FX]]), np.array([[FY]]))[0, 0])
    d = np.hypot(xs-FX, (ys-FY)*1.05)
    t = suave((FR+0.8-d)/1.2)
    hh = base*(1-t)+H0*t
    # a fonte: uma pequena bacia de pedra onde a água brota
    dn = np.hypot(xs-NX, ys-NY)
    hh = hh-suave((1.1-dn)/0.6)*0.012
    return hh
def pinta(L, T):
    xs, ys, n2 = T['xs'], T['ys'], T['n2']
    d = np.hypot(xs-FX, (ys-FY)*1.05)
    pat = suave((FR-d)/0.4)
    T['col'] = T['col']*(1-pat[..., None]*0.8)+C(168, 162, 150)*(1+n2*0.06)*pat[..., None]*0.8
    dn = np.hypot(xs-NX, ys-NY)
    fonte = suave((0.9-dn)/0.35)
    esp = np.clip(fonte*(0.7+0.5*n2[..., 0]), 0, 1)
    T['agua'] = np.maximum(T['agua'], fonte)
    T['col'] = T['col']*(1-fonte[..., None])+(C(64, 120, 140)*(1-esp[..., None])+C(220, 230, 234)*esp[..., None])*fonte[..., None]
    T['agua_propria'] = fonte; T['proprio'] = pat
def modelos(L):
    ST, ST2, TE = '#b5afa3', '#968f84', '#4b5566'
    MOD = []; TOPS = []; z = L.gz(FX, FY)
    anel = [[round(FX+np.cos(a)*FR*0.85, 2), round(FY+np.sin(a)*FR*0.85/1.05, 2)] for a in np.linspace(0, 2*np.pi, 25)]
    MOD.append(['wall', anel, 0.7, ST2, 0.2])
    for a in np.linspace(0, 2*np.pi, 6)[:-1]+0.3:
        MOD.append(['cylA', round(FX+np.cos(a)*FR*0.85, 2), round(FY+np.sin(a)*FR*0.85/1.05, 2), z-0.2, z+1.1, 0.26, 0.24, 8, ST])
    MOD.append(['cylA', round(FX-0.3, 2), round(FY-0.2, 2), z-0.2, z+3.4, 0.55, 0.48, 10, ST])
    MOD.append(['cylA', round(FX-0.3, 2), round(FY-0.2, 2), z+3.4, z+3.7, 0.6, 0.6, 10, ST2])
    MOD.append(['cylA', round(FX-0.3, 2), round(FY-0.2, 2), z+3.7, z+4.5, 0.5, 0.03, 10, TE])
    MOD.append(['boxA', round(FX+0.9, 2), round(FY+0.6, 2), 1.0, 0.6, z-0.2, z+1.0, 0.4, ST, TE])
    TOPS.append([round(FX, 2), round(FY, 2), 4.6, 4.8])
    return MOD, TOPS, [FX, FY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'barad-eithel', 'Barad Eithel', (258, 168, 296, 206))
    L.fazer(relevo, pinta, modelos)
