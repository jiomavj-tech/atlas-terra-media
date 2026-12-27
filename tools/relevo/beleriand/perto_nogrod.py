"""Nogrod de perto, em Beleriand: o portão dos anões cavado na encosta leste das Montanhas Azuis. Um paredão de rocha
cortado a prumo, com a porta escura aberta na pedra, duas colunas altas, o lintel, duas estátuas de guarda, o pátio
lajeado e a escadaria que desce para a estrada. Nogrod e Belegost ficavam no lado leste das Ered Luin, como no Silmarillion.
O desenho do portão é do Atlas. Uso: python3 perto_nogrod.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, suave, C
def portao(slug, nome, rect, G, seed):
    gx, gy = G['porta']; ang = G.get('ang', 0.0)   # ang 0: a porta olha para o leste (x crescente)
    ux, uy = np.cos(ang), np.sin(ang)
    LARG = G.get('larg', 4.2)          # meia largura do paredão cortado
    ALT = G.get('alt', 0.12)           # altura do paredão acima do pátio, em unidades de relevo
    def local(xs, ys):
        dx, dy = xs-gx, ys-gy
        return dx*ux+dy*uy, -dx*uy+dy*ux     # u para fora da porta, v ao longo da face
    _H = {}
    def h0(L):
        if 'h' not in _H:
            _H['h'] = float(L.amostra(cv2.GaussianBlur(L.hgt, (0, 0), 2), np.array([[gx+1.5*ux]]), np.array([[gy+1.5*uy]]))[0, 0])
        return _H['h']
    def relevo(L, xs, ys, base, w, h):
        u, v = local(xs, ys)
        H0 = h0(L)
        # um contraforte arredondado da montanha, mais alto que o pátio, que se funde na encosta atrás e dos lados
        f = np.clip(1-(v/(LARG+3.5))**2, 0, 1)**0.7
        g = np.where(u <= 0, np.exp(-np.maximum(-u-2.0, 0)**2/16.0), np.exp(-(u/2.2)**2))
        morro = H0+ALT*f*g
        hh = np.maximum(base, base*(1-f*g)+morro*f*g)
        # o recorte: um nicho de paredes a prumo cavado no contraforte, com o pátio plano no fundo
        nicho = suave((LARG-np.abs(v))/0.12)*suave((u+0.02)/0.12)
        # o chão do nicho é plano até perto da boca e depois desce junto com a encosta, sem degrau de laje
        piso = np.where(u < 2.0, H0, np.minimum(H0, hh))
        boca = suave((4.6-u)/2.6)
        return hh*(1-nicho*boca)+piso*nicho*boca
    def pinta(L, T):
        xs, ys, n1 = T['xs'], T['ys'], T['n1']
        u, v = local(xs, ys)
        patio = suave((LARG-0.4-np.abs(v))/0.4)*suave((u+0.05)/0.1)*suave((3.0-u)/0.8)
        # lajes do pátio em quadrados
        laje = ((np.floor(u*2.2)+np.floor(v*2.2)) % 2).astype(np.float32)
        cp = C(158, 150, 136)*(1+laje[..., None]*0.06)
        # a estrada que desce do pátio, serpenteando um pouco
        vs = v-0.6*np.sin(u*0.35)
        estrada = suave((0.55-np.abs(vs))/0.2)*suave((u-3.6)/0.5)*suave((G['estrada']-u)/2.0)
        # a face cortada, pedra lisa e clara, e as bordas do corte
        face = suave((LARG+0.6-np.abs(v))/0.6)*suave((0.3-u)/0.3)*suave((u+1.6)/0.6)
        m = np.maximum(np.maximum(patio, estrada), face)*(1-T['agua'])
        T['col'] = T['col']*(1-patio[..., None]*0.8)+cp*(1+n1*0.05)*patio[..., None]*0.8
        T['col'] = T['col']*(1-estrada[..., None]*0.65)+C(146, 138, 124)*estrada[..., None]*0.65
        T['col'] = T['col']*(1-face[..., None]*0.75)+C(136, 132, 124)*(1+n1*0.08)*face[..., None]*0.75
        T['pedra'] = np.maximum(T['pedra'], face)
        T['proprio'] = m
    def modelos(L):
        PE, PE2, ESC, OURO = '#8e887e', '#aaa496', '#0e0c0c', '#a08850'
        MOD = []; TOPS = []
        H0 = h0(L)
        z = L.gz(gx+1.0*ux, gy+1.0*uy)
        rot = float(ang)
        def P(du, dv): return gx+du*ux-dv*uy, gy+du*uy+dv*ux
        # a porta escura aberta na rocha (só um palmo para fora da face) e a moldura
        # moldura clara em volta da porta, para ela aparecer mesmo com a face na sombra
        x, y = P(0.22, 0)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.05, 1.05, z-0.05, z+2.95, round(rot, 2), PE2])
        x, y = P(0.3, 0)      # a porta escura um pouco mais para fora, para não sumir na rocha vista de lado (12.187)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.06, 0.82, z-0.05, z+2.7, round(rot, 2), ESC])
        x, y = P(0.31, 0)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.06, 1.05, z+2.6, z+3.0, round(rot, 2), PE2])
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.07, 1.35, z+3.0, z+3.15, round(rot, 2), OURO])
        # (12.193) verga larga de pedra apoiada em cima das duas colunas, com faixa de ouro
        x, y = P(0.16, 0)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.34, 1.45, z+3.25, z+3.55, round(rot, 2), PE2, None])
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.36, 1.5, z+3.55, z+3.6, round(rot, 2), OURO, None])
        # duas colunas altas, meio embutidas na rocha
        for k in (-1.15, 1.15):
            x, y = P(0.12, k)
            MOD.append(['cylA', round(x, 2), round(y, 2), z-0.1, z+0.25, 0.3, 0.3, 8, PE2])
            MOD.append(['cylA', round(x, 2), round(y, 2), z+0.25, z+3.0, 0.2, 0.18, 10, PE2])
            MOD.append(['cylA', round(x, 2), round(y, 2), z+3.0, z+3.25, 0.28, 0.28, 8, PE2])
        # duas estátuas de guarda, anões de pedra com elmo, dos dois lados do pátio
        for k in (-2.7, 2.7):
            x, y = P(0.6, k)
            MOD.append(['boxA', round(x, 2), round(y, 2), 0.32, 0.32, z-0.05, z+0.45, round(rot, 2), PE])
            MOD.append(['blobA', round(x, 2), round(y, 2), z+0.45, [[0.3, 0], [0.32, 0.5], [0.26, 1.0], [0.18, 1.2], [0.2, 1.35], [0.14, 1.6], [0.0, 1.72]], 8, PE2])
        # dois braseiros acesos no pátio, dos lados da porta (12.187)
        for k in (-1.75, 1.75):
            x, y = P(1.3, k)
            MOD.append(['cylA', round(x, 2), round(y, 2), z-0.05, z+0.6, 0.12, 0.1, 8, PE])
            MOD.append(['cylA', round(x, 2), round(y, 2), z+0.6, z+0.78, 0.14, 0.24, 10, '#5a4a38'])
            MOD.append(['blobA', round(x, 2), round(y, 2), z+0.74, [[0.18, 0], [0.14, 0.18], [0.07, 0.36], [0.0, 0.5]], 8, '#ff8a2a'])
            MOD.append(['capA', round(x, 2), round(y, 2), z+0.79, 0, 0.22, 10, [1.0, 0.62, 0.2, 1.0]])
        # degraus largos descendo do pátio para a estrada
        for i in range(4):
            x, y = P(2.4+i*0.35, 0); zz = L.gz(x, y)
            MOD.append(['boxA', round(x, 2), round(y, 2), 0.15, 1.3-i*0.15, zz-0.12, zz+0.03, round(rot, 2), PE2])
        TOPS.append([round(gx, 2), round(gy, 2), 3.3, 3.5])
        return MOD, TOPS, [round(gx+1.8*ux, 2), round(gy+1.8*uy, 2)]
    L = Lugar(sys.argv[1], sys.argv[2], slug, nome, rect)
    return L.fazer(relevo, pinta, modelos, {'seed': seed, 'arv': [60, 9.0, 24.0], 'tipos': [0]})
if __name__ == '__main__':
    portao('nogrod', 'Nogrod', (746, 338, 794, 386), {'porta': (774.0, 361.0), 'ang': 0.0, 'estrada': 16.0}, 97)
