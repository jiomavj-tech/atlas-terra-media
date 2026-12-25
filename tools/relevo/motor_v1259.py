"""Mudanças no motor do relevo 3D, versão 12.59.

1. Montanha no zoom máximo (Erebor, Caradhras, Moria): quando o terreno em volta do ponto olhado sobe muito
   perto da câmera, a câmera inclina menos (olha mais de cima), em vez de mostrar só uma parede de rocha.
   Não muda a inclinação que a pessoa escolheu: só o desenho, enquanto a encosta estiver tapando a vista.
2. Faróis de Gondor acesos: fogueira no alto dos sete morros, no mapa de fora.

Rodar uma vez sobre o index.html (confere cada trecho antes de trocar).
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(REPO, 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert 'function tiltEff(' not in s and 'faróis de Gondor acesos' not in s, 'já aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


rep("function camera(cam,W,H){const f=(H/2)/Math.tan(FOV/2),dist=f/cam.z,hr=cam.h*Math.PI/180,tr=cam.t*Math.PI/180;",
    "/* encosta perto do alvo: quanto mais o terreno em volta sobe em relação à distância da câmera, mais de cima ela olha */\n"
    "function tiltEff(cam,dist){if(cam.t<=24||dist>120)return cam.t;const h0=height(cam.x,cam.y);let up=0;\n"
    "  for(const f of [0.1,0.2,0.32])for(let k=0;k<12;k++){const a=k/12*Math.PI*2,r=dist*f,v=height(cam.x+Math.cos(a)*r,cam.y+Math.sin(a)*r)-h0;if(v>up)up=v}\n"
    "  const q=up*EX/dist,m=Math.min(1,Math.max(0,(q-0.12)/0.33)),w=m*m*(3-2*m);return cam.t+(Math.min(cam.t,24)-cam.t)*w}\n"
    "function camera(cam,W,H){const f=(H/2)/Math.tan(FOV/2),dist=f/cam.z,hr=cam.h*Math.PI/180,tr=tiltEff(cam,dist)*Math.PI/180;")

# 2. Faróis de Gondor acesos (O Retorno do Rei, livro V, cap. 1): base de pedra e fogueira no alto de cada um
#    dos sete morros, no mapa de fora
rep("  // árvores (buffer separado: somem quando a câmera está bem perto de uma região de detalhe)",
    "  // faróis de Gondor acesos, de Amon Dîn a Halifirien\n"
    "  for(const k of ['AmonDin','Eilenach','Nardol','Erelas','MinRimmon','Calenhad','Halifirien']){if(!P[k])continue;const [x,y]=P[k],z=g(x,y);mark0=M.length;\n"
    "    cyl(x,y,z-0.6,z+1.6,2.4,2.0,7,[0.62,0.60,0.56]);cyl(x,y,z+1.6,z+2.1,2.2,1.6,7,[0.30,0.22,0.14]);cyl(x,y,z+2.0,z+6.4,1.5,0,7,FIRE);cyl(x,y,z+3.2,z+7.6,0.8,0,5,[1.0,0.85,0.35,1]);land(k,7.6)}\n"
    "  // árvores (buffer separado: somem quando a câmera está bem perto de uma região de detalhe)")

open(INDEX, 'w', encoding='utf-8').write(s)
print('motor 12.59 aplicado')
