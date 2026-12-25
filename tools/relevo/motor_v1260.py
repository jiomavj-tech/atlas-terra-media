"""Mudanças no mapa 3D, versão 12.60.

1. Erebor abre de frente para o Portão da Frente, vindo do sul: a câmera mira o vale do Portão, com a
   Montanha subindo atrás, em vez de mirar um ponto no meio da encosta (que de perto virava parede).

Rodar uma vez sobre o index.html (confere cada trecho antes de trocar).
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(REPO, 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert 'VISTA_ABRIR' not in s, 'já aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


rep("const tgt={x,y:y+(SUBK.has(key)?0.4:40/Math.max(1,deepZ)),z:deepZ,t:SUBK.has(key)?58:52};",
    "const tgt={x,y:y+(SUBK.has(key)?0.4:40/Math.max(1,deepZ)),z:deepZ,t:SUBK.has(key)?58:52};"
    "/* VISTA_ABRIR: lugares que abrem por outro ponto de vista (o Erebor, pelo vale do Portão da Frente) */"
    "const VA={Erebor:[669.6,127.4,20,50]}[key];if(VA){tgt.x=VA[0];tgt.y=VA[1];tgt.z=zFit*VA[2];tgt.t=VA[3]}")
open(INDEX, 'w', encoding='utf-8').write(s)
print('ok')
