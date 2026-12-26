"""Mapa 3D: sem linha reta na borda dos lugares de perto (v12.84).
Na borda de cada lugar, a textura dele termina igual à do mapa de fora, mas o mapa de fora ganha na tela um
granulado forte (manchas de umas 9 unidades) que a textura do lugar não tinha. Em terreno liso, como o sul dos
Portos Cinzentos, isso fazia uma linha reta de claro e escuro na borda. Agora, nas últimas 8 unidades até a borda,
o lugar troca o seu granulado pelo do mapa de fora, na mesma medida em que a textura dele vira a do mapa de fora; e
recebe também a neve que o mapa de fora põe na tela (nas montanhas a borda ficava escura ao lado da neve).
Uso: python3 tools/mapa_limpo/emenda_grao.py (uma vez; confere se já existe)."""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('<script id="atlas-v86-relevo">'); b = s.index('</script>', a); seg = s[a:b]
if 'varying float ed;' in seg:
    print('já aplicado'); raise SystemExit
def rep(x, y, n=1):
    global seg
    assert seg.count(x) == n, (seg.count(x), x[:80]); seg = seg.replace(x, y)
rep('varying vec3 vv;varying vec2 mu;void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);',
    'varying vec3 vv;varying vec2 mu;varying float ed;void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);'
    'ed=min(min(p.x-rect.x,rect.z-p.x),min(p.y-rect.y,rect.w-p.y));')
rep('${PREC}uniform sampler2D tDet,tGrain,tFog;uniform float fog0,fog1;uniform vec3 sun;varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;varying vec3 vv;varying vec2 mu;\nvoid main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;',
    '${PREC}uniform sampler2D tDet,tGrain,tFog,tLight;uniform float fog0,fog1;uniform vec3 sun;varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;varying vec3 vv;varying vec2 mu;varying float ed;\nvoid main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;')
rep('float g=(texture2D(tGrain,wp*0.31).r-0.5)*0.14+(texture2D(tGrain,wp*1.37+0.17).r-0.5)*0.11;col*=1.0+g*gn*(1.0-0.75*wat);',
    'float g=(texture2D(tGrain,wp*0.31).r-0.5)*0.14+(texture2D(tGrain,wp*1.37+0.17).r-0.5)*0.11;'
    'float eb=1.0-pow(clamp((ed-0.5)/8.0,0.0,1.0),1.5);vec2 wq=mu*vec2(984.0,877.0);'
    'float gF=(texture2D(tGrain,wq*0.11).r-0.5)*0.22+(texture2D(tGrain,wq*0.47+0.31).r-0.5)*0.16;'
    'col*=1.0+mix(g*gn,gF*(1.0-smoothstep(90.0,420.0,zc)),eb)*(1.0-0.75*wat);'
    # a neve do mapa de fora (ela é posta na tela, e a textura do lugar não a tinha na borda)
    'vec3 lmF=texture2D(tLight,mu).rgb;col=mix(col,vec3(0.94,0.96,1.0)*(0.55+0.65*lmF.r),lmF.g*0.75*eb);')
# a textura da luz já está na unidade 1 (o mapa de fora é desenhado antes); o lugar só precisa saber disso
rep('gl.uniform1i(pD.u.tFog,5);', 'gl.uniform1i(pD.u.tFog,5);gl.uniform1i(pD.u.tLight,1);')
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('borda dos lugares com o granulado do mapa de fora')
