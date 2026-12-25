"""Mudança no motor do relevo 3D, versão 12.59 (parte 2): encostas íngremes viram rocha.

Num mapa visto de cima, a textura é esticada nas encostas muito íngremes e vira um borrão de riscos (era o que
aparecia no zoom máximo do Erebor, de Moria e do Caradhras). Agora, onde o chão fica quase em pé, o motor usa
a cor média da textura naquele ponto (sem os riscos), põe camadas de rocha pelo grão fino projetado de lado e
uma sombra pela direção do sol. Funciona no mapa de fora e nos lugares de perto. Em aparelhos sem a extensão
de derivadas do WebGL, fica como era.

Rodar uma vez sobre o index.html (depois de motor_v1259.py).
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(REPO, 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert 'function tiltEff(' in s, 'rode antes o motor_v1259.py'
assert 'GL_OES_standard_derivatives' not in s, 'já aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


EXT = "#extension GL_OES_standard_derivatives : enable\n"
# bloco comum: P = ponto no mundo; troca a cor nas encostas por rocha em camadas
ROCHA = ("#ifdef GL_OES_standard_derivatives\n"
         " {vec3 Pw=vec3(WP,HZ);vec3 N=normalize(cross(dFdx(Pw),dFdy(Pw)));if(N.z<0.0)N=-N;float st=smoothstep(0.5,0.82,1.0-N.z);\n"
         "  if(st>0.001){vec3 bl=texture2D(TX,TUV,3.5).rgb;float ax=abs(N.x)+1e-4,ay=abs(N.y)+1e-4;\n"
         "   float g=(texture2D(tGrain,vec2(WP.y,HZ)*0.42).r*ax+texture2D(tGrain,vec2(WP.x,HZ)*0.42).r*ay)/(ax+ay);\n"
         "   float g2=texture2D(tGrain,vec2(WP.x*0.6+WP.y*0.8,HZ*2.6)*0.8).r;float sh=0.7+0.5*max(dot(N,sun),0.0);\n"
         "   COL=mix(COL,bl*(0.72+0.56*g)*(0.86+0.28*g2)*sh,st*0.85);}}\n"
         "#endif\n")

# lugares de perto
rep("const VD=`attribute vec3 p;${CAMV}uniform vec4 rect;varying vec2 uv;varying vec2 wp;varying float zc;\n"
    "void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);wp=p.xy-rect.xy;}`;",
    "const VD=`attribute vec3 p;${CAMV}uniform vec4 rect;varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;\n"
    "void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);wp=p.xy-rect.xy;wz=p.z;}`;")
rep("const FD=`${PREC}uniform sampler2D tDet,tGrain;uniform float fog0,fog1;varying vec2 uv;varying vec2 wp;varying float zc;\n"
    "void main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;",
    "const FD=`" + EXT + "${PREC}uniform sampler2D tDet,tGrain;uniform float fog0,fog1;uniform vec3 sun;varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;\n"
    "void main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;\n"
    + ROCHA.replace('WP', 'wp').replace('HZ', 'wz').replace('TX', 'tDet').replace('TUV', 'uv').replace('COL', 'col'))
# mapa de fora (a cor fica antes da luz assada; a rocha entra antes dela)
rep("const FT=`${PREC}uniform sampler2D tMap,tLight,tGrain;uniform float fog0,fog1;",
    "const FT=`" + EXT + "${PREC}uniform sampler2D tMap,tLight,tGrain;uniform float fog0,fog1;uniform vec3 sun;")
rep(" vec2 wp=uv*vec2(984.0,877.0);float gn=1.0-smoothstep(90.0,420.0,zc);\n",
    " vec2 wp=uv*vec2(984.0,877.0);float gn=1.0-smoothstep(90.0,420.0,zc);\n"
    + ROCHA.replace('WP', 'wp').replace('HZ', 'hz').replace('TX', 'tMap').replace('TUV', 'uv').replace('COL', 'col'))
# a extensão precisa ser pedida antes de compilar; o sol vai para os dois sombreadores
rep("uintOK=!!gl.getExtension('OES_element_index_uint');",
    "uintOK=!!gl.getExtension('OES_element_index_uint');gl.getExtension('OES_standard_derivatives');")
rep("gl.useProgram(pT);uni(pT,k,W,H);", "gl.useProgram(pT);uni(pT,k,W,H);gl.uniform3fv(pT.u.sun,SUN);")
rep("gl.useProgram(pD);uni(pD,k,W,H);", "gl.useProgram(pD);uni(pD,k,W,H);gl.uniform3fv(pD.u.sun,SUN);")

open(INDEX, 'w', encoding='utf-8').write(s)
print('rocha nas encostas aplicada')
