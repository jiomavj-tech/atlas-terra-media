"""Mapa 3D: sem linha reta na borda dos lugares de perto (v12.84).
Na borda de cada lugar, a textura dele deveria terminar igual ao mapa de fora, mas o mapa de fora ganha na tela
coisas que a textura do lugar não tem (um granulado forte, de manchas de umas 9 unidades, e a neve), e em terreno liso,
como o sul dos Portos Cinzentos, ficava uma linha reta de claro e escuro na borda. Agora, nas últimas 8 unidades até a
borda, o lugar faz na tela a mesma conta de cor do mapa de fora, com as mesmas imagens, e passa aos poucos para ela.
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
    '${PREC}uniform sampler2D tDet,tGrain,tFog,tMap,tLight;uniform float fog0,fog1;uniform vec3 sun;varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;varying vec3 vv;varying vec2 mu;varying float ed;\nvoid main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;')
rep('float g=(texture2D(tGrain,wp*0.31).r-0.5)*0.14+(texture2D(tGrain,wp*1.37+0.17).r-0.5)*0.11;col*=1.0+g*gn*(1.0-0.75*wat);',
    'float g=(texture2D(tGrain,wp*0.31).r-0.5)*0.14+(texture2D(tGrain,wp*1.37+0.17).r-0.5)*0.11;'
    'float eb=1.0-pow(clamp((ed-0.5)/8.0,0.0,1.0),1.5);col*=1.0+g*gn*(1.0-0.75*wat)*(1.0-eb);'
    # perto da borda, a mesma conta de cor do mapa de fora, com as mesmas imagens (unidades 0 e 1)
    'if(eb>0.001){vec2 wq=mu*vec2(984.0,877.0);vec3 bc=texture2D(tMap,mu).rgb;vec3 lb=texture2D(tLight,mu).rgb;float LB=lb.r*1.3;'
    'float gF=(texture2D(tGrain,wq*0.11).r-0.5)*0.22+(texture2D(tGrain,wq*0.47+0.31).r-0.5)*0.16;bc*=1.0+gF*(1.0-smoothstep(90.0,420.0,zc))*(1.0-0.75*lb.b);'
    'vec3 bl2=bc*mix(vec3(0.55,0.62,0.82),vec3(1.10,1.02,0.88),clamp(LB,0.0,1.2))*LB;bl2=mix(bl2,vec3(0.94,0.96,1.0)*(0.55+0.5*LB),lb.g*0.75);'
    'vec3 wc=mix(bc*0.55,sky*0.85,0.45)+vec3(0.10,0.12,0.12)*smoothstep(0.75,1.1,LB);bl2=mix(bl2,wc,lb.b*0.8);col=mix(col,bl2,eb);}')
# as imagens do mapa de fora já estão nas unidades 0 e 1 (ele é desenhado antes); o lugar só precisa saber disso
rep('gl.uniform1i(pD.u.tFog,5);', 'gl.uniform1i(pD.u.tFog,5);gl.uniform1i(pD.u.tMap,0);gl.uniform1i(pD.u.tLight,1);')
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('borda dos lugares com o granulado do mapa de fora')
