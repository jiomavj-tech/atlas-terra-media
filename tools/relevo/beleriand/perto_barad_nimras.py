"""Barad Nimras de perto, em Beleriand: a torre alta que Finrod ergueu no cabo a oeste de Eglarest para vigiar o mar.
Desenho do Atlas. Uso: python3 perto_barad_nimras.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
TX, TY = 67.5, 516.0                 # a ponta do cabo, onde fica a torre
A0 = (77.0, 505.0)                   # a raiz do cabo, em terra
def seg(xs, ys):
    vx, vy = TX-A0[0], TY-A0[1]; t = np.clip(((xs-A0[0])*vx+(ys-A0[1])*vy)/(vx*vx+vy*vy), 0, 1)
    return np.hypot(xs-A0[0]-t*vx, ys-A0[1]-t*vy), t
def relevo(L, xs, ys, base, w, h):
    d, t = seg(xs, ys)
    d = d+ruido(w, h, 9, 3, 21)*0.7
    rid = (1-np.abs(ruido(w, h, 18, 3, 4)))**2
    larg = 2.3+1.6*(1-t)
    cabo = suave((larg-d)/1.4)
    alt = 0.045+0.02*(1-t)+rid*0.006
    return np.maximum(base, base*(1-cabo)+alt*cabo)
def pinta(L, T):
    xs, ys, n2 = T['xs'], T['ys'], T['n2']
    d, t = seg(xs, ys)
    d = d+ruido(L.TW, L.TH, 9, 3, 21)*0.7
    cabo = suave((2.3+1.6*(1-t)-d)/0.6)
    T['agua'] = T['agua']*(1-cabo)
    T['agua_propria'] = cabo
    marb = cv2.GaussianBlur(L.amostra(L.WAT, xs, ys).astype(np.float32), (0, 0), 30)
    pedra = cabo*suave((d-(1.1+1.4*(1-t)))/0.9)*np.clip(marb*1.5, 0, 1)
    verde = C(96, 116, 70)*(1+T['n1']*0.1)
    cv_ = cabo*np.clip(marb*2.0, 0, 1)
    T['col'] = T['col']*(1-cv_[..., None])+verde*cv_[..., None]
    T['col'] = T['col']*(1-pedra[..., None]*0.8)+C(126, 120, 110)*(1+n2*0.12)*pedra[..., None]*0.8
    mar = (L.amostra(L.WAT, xs, ys) > 0.5)
    esp = suave((d-(2.3+1.6*(1-t)))/0.25)*suave((3.2+1.6*(1-t)-d)/0.5)*(0.6+0.6*n2[..., 0])*mar
    T['col'] = T['col']*(1-np.clip(esp, 0, 1)[..., None]*0.6)+C(220, 230, 234)*np.clip(esp, 0, 1)[..., None]*0.6
    T['proprio'] = cabo
def modelos(L):
    ST, ST2, TE = '#d8d3c6', '#b3ad9f', '#4f5d6b'
    MOD = []; TOPS = []; z = L.gz(TX, TY)
    MOD.append(['cylA', TX, TY, z-0.3, z+5.0, 0.48, 0.38, 12, ST])
    MOD.append(['cylA', TX, TY, z+5.0, z+5.3, 0.46, 0.46, 12, ST2])
    MOD.append(['cylA', TX, TY, z+5.3, z+5.9, 0.3, 0.3, 12, '#e8e0b8'])
    MOD.append(['cylA', TX, TY, z+5.9, z+6.6, 0.36, 0.03, 12, TE])
    MOD.append(['boxA', round(TX+1.4, 2), round(TY-1.1, 2), 0.6, 0.4, L.gz(TX+1.4, TY-1.1)-0.15, L.gz(TX+1.4, TY-1.1)+0.7, 0.8, ST, TE])
    TOPS.append([TX, TY, 6.8, 7.0])
    return MOD, TOPS, [TX, TY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'barad-nimras', 'Barad Nimras', (54, 497, 96, 533))
    L.fazer(relevo, pinta, modelos)
