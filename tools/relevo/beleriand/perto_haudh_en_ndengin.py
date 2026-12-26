"""Haudh-en-Ndengin de perto, em Beleriand: o Monte dos Mortos no meio de Anfauglith, onde os orcs amontoaram os
mortos da Nirnaeth Arnoediad. Só ali a grama voltou a crescer, alta e verde, no meio do pó do deserto. Desenho do Atlas.
Uso: python3 perto_haudh_en_ndengin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (378, 100, 424, 146)
MX, MY, MR = 400.0, 122.0, 4.2
def relevo(L, xs, ys, base, w, h):
    d = np.hypot(xs-MX, (ys-MY)*1.15)
    t = np.clip(1-d/MR, 0, 1)
    return base+0.05*(t*t*(3-2*t))
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    d = np.hypot(xs-MX, (ys-MY)*1.15)
    # o pó cinzento de Anfauglith em volta, e a grama verde só no monte
    po = suave((d-MR)/2.0)*(1-T['agua'])
    T['col'] = T['col']*(1-po[..., None]*0.35)+C(122, 116, 104)*(1+n1*0.1)*po[..., None]*0.35
    grama = suave((MR+0.2-d)/0.5)
    T['col'] = T['col']*(1-grama[..., None]*0.8)+C(84, 150, 60)*(1+n2*0.1)*grama[..., None]*0.8
    T['proprio'] = np.maximum(grama, po)
def modelos(L):
    return [], [[MX, MY, 3.4, 3.6]], [MX, MY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'haudh-en-ndengin', 'Haudh-en-Ndengin', RECT)
    L.fazer(relevo, pinta, modelos)
