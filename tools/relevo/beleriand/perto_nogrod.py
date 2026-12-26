"""Nogrod de perto, em Beleriand: o portão dos anões na encosta leste das Montanhas Azuis, com a face de pedra cortada,
as colunas, a grande porta e a estrada que desce. Nogrod e Belegost ficavam no lado leste das Ered Luin, como no Silmarillion.
O desenho do portão é do Atlas. Uso: python3 perto_nogrod.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, suave, C
def portao(slug, nome, rect, G, seed):
    gx, gy = G['porta']; ang = G.get('ang', 0.0)   # ang 0: a porta olha para o leste (x crescente)
    ux, uy = np.cos(ang), np.sin(ang)
    def local(xs, ys):
        dx, dy = xs-gx, ys-gy
        return dx*ux+dy*uy, -dx*uy+dy*ux     # u para fora da porta, v ao longo da face
    def relevo(L, xs, ys, base, w, h):
        u, v = local(xs, ys)
        H0 = float(L.amostra(cv2.GaussianBlur(L.hgt, (0, 0), 2), np.array([[gx]]), np.array([[gy]]))[0, 0])
        # um pátio plano diante da porta e a face cortada atrás dela
        patio = suave((2.6-np.abs(v))/0.8)*suave((u+0.2)/0.4)*suave((3.2-u)/1.2)
        face = suave((3.0-np.abs(v))/0.8)*suave((-u-0.1)/0.3)*suave((u+3.5)/1.2)
        hh = base*(1-patio)+H0*patio
        # a face cortada fica bem mais alta que a porta, para o portão parecer aberto na rocha
        hh = np.maximum(hh, (H0+0.085)*face+hh*(1-face))
        return hh
    def pinta(L, T):
        xs, ys, n1 = T['xs'], T['ys'], T['n1']
        u, v = local(xs, ys)
        patio = suave((2.4-np.abs(v))/0.5)*suave((u+0.2)/0.3)*suave((3.0-u)/0.8)
        # a estrada que desce do pátio, serpenteando um pouco
        vs = v-0.6*np.sin(u*0.35)
        estrada = suave((0.45-np.abs(vs))/0.2)*suave((u-2.5)/0.5)*suave((G['estrada']-u)/2.0)
        m = np.maximum(patio, estrada)*(1-T['agua'])
        T['col'] = T['col']*(1-m[..., None]*0.7)+C(150, 144, 132)*(1+n1*0.08)*m[..., None]*0.7
        T['proprio'] = m
    def modelos(L):
        PE, PE2, ESC = '#8e887e', '#a8a296', '#1c1a1a'
        MOD = []; TOPS = []
        z = L.gz(gx+0.8*ux, gy+0.8*uy)
        rot = float(ang)
        # a face de pedra lisa, a porta escura e o lintel
        fx, fy = gx-0.15*ux, gy-0.15*uy
        MOD.append(['boxA', round(fx, 2), round(fy, 2), 0.1, 2.4, z-0.2, z+1.8, round(rot, 2), PE])
        MOD.append(['boxA', round(gx+0.05*ux, 2), round(gy+0.05*uy, 2), 0.05, 0.7, z-0.05, z+1.25, round(rot, 2), ESC])
        MOD.append(['boxA', round(gx+0.12*ux, 2), round(gy+0.12*uy, 2), 0.12, 1.05, z+1.25, z+1.5, round(rot, 2), PE2])
        # colunas dos dois lados da porta, e mais duas nas pontas da face
        for k in (-1.0, 1.0, -1.9, 1.9):
            px, py = gx+0.25*ux-k*uy, gy+0.25*uy+k*ux
            MOD.append(['cylA', round(px, 2), round(py, 2), z-0.1, z+1.5, 0.16, 0.14, 8, PE2])
        # degraus largos descendo do pátio
        for i in range(3):
            sx, sy = gx+(2.6+i*0.25)*ux, gy+(2.6+i*0.25)*uy; zz = L.gz(sx, sy)
            MOD.append(['boxA', round(sx, 2), round(sy, 2), 0.12, 1.2-i*0.15, zz-0.1, zz+0.04, round(rot, 2), PE2])
        TOPS.append([round(gx, 2), round(gy, 2), 2.1, 2.3])
        return MOD, TOPS, [round(gx+1.5*ux, 2), round(gy+1.5*uy, 2)]
    L = Lugar(sys.argv[1], sys.argv[2], slug, nome, rect)
    return L.fazer(relevo, pinta, modelos, {'seed': seed, 'arv': [60, 9.0, 24.0], 'tipos': [0]})
if __name__ == '__main__':
    portao('nogrod', 'Nogrod', (746, 338, 794, 386), {'porta': (774.0, 361.0), 'ang': 0.0, 'estrada': 14.0}, 97)
