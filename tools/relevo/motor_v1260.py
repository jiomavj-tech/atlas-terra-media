"""Mudanças no mapa 3D, versão 12.60.

1. Erebor abre de frente para o Portão da Frente, vindo do sul: a câmera mira o vale do Portão, com a
   Montanha subindo atrás, em vez de mirar um ponto no meio da encosta (que de perto virava parede).
2. Brilho na água: rios, lagos e mar refletem o céu quando vistos de lado e mostram o reflexo do sol em
   ondinhas, no mapa de fora e nos lugares de perto (antes a água era uma cor chapada).

Rodar uma vez sobre o index.html (confere cada trecho antes de trocar).
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(REPO, 'index.html')
s = open(INDEX, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


if 'VISTA_ABRIR' not in s:
  rep("const tgt={x,y:y+(SUBK.has(key)?0.4:40/Math.max(1,deepZ)),z:deepZ,t:SUBK.has(key)?58:52};",
    "const tgt={x,y:y+(SUBK.has(key)?0.4:40/Math.max(1,deepZ)),z:deepZ,t:SUBK.has(key)?58:52};"
    "/* VISTA_ABRIR: lugares que abrem por outro ponto de vista (o Erebor, pelo vale do Portão da Frente) */"
    "const VA={Erebor:[669.6,127.4,20,50]}[key];if(VA){tgt.x=VA[0];tgt.y=VA[1];tgt.z=zFit*VA[2];tgt.t=VA[3]}")
if 'varying vec3 vv;' not in s:
 # 2. brilho na água: a direção da câmera vai do vértice para o fragmento (varying, sem uniform repetido)
 rep("void main(){float z;gl_Position=proj(p,z);zc=z;uv=vec2(p.x/${MW}.0,p.y/${MH}.0);hz=p.z;}`;",
     "varying vec3 vv;void main(){float z;gl_Position=proj(p,z);zc=z;uv=vec2(p.x/${MW}.0,p.y/${MH}.0);hz=p.z;vv=C-p;}`;")
 rep("void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);wp=p.xy-rect.xy;wz=p.z;}`;",
     "varying vec3 vv;void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);wp=p.xy-rect.xy;wz=p.z;vv=C-p;}`;")
 BRILHO = ("{vec3 V=normalize(vv);vec2 rp=WP*2.3;float r1=texture2D(tGrain,rp*0.9).r-0.5,r2=texture2D(tGrain,rp*0.9+vec2(0.37,0.11)).r-0.5;"
           "vec3 Nw=normalize(vec3(r1*0.32,r2*0.32,1.0));float fres=pow(1.0-clamp(V.z,0.0,1.0),4.0);"
           "float sp=pow(max(dot(reflect(-sun,Nw),V),0.0),60.0)*(1.0-smoothstep(60.0,260.0,zc));"
           "OUT=mix(OUT,sky*0.95+vec3(0.02,0.04,0.06),WAT*fres*0.45)+vec3(1.0,0.96,0.86)*sp*WAT*0.7;}")
 rep("varying vec2 uv;varying float zc;varying float hz;\nvoid main(){if(texture2D(tMask,uv).r>0.5)discard;",
     "varying vec2 uv;varying float zc;varying float hz;varying vec3 vv;\nvoid main(){if(texture2D(tMask,uv).r>0.5)discard;")
 rep(" float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(lit,sky,fg*0.85),1.0);}`;",
     " " + BRILHO.replace('WP', 'wp').replace('OUT', 'lit').replace('WAT', 'lm.b') + "float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(lit,sky,fg*0.85),1.0);}`;")
 rep("varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;\nvoid main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;",
     "varying vec2 uv;varying vec2 wp;varying float zc;varying float wz;varying vec3 vv;\nvoid main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;")
 rep("col*=1.0+g*gn*(1.0-0.75*wat);float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(col,sky,fg*0.85),1.0);}`;",
     "col*=1.0+g*gn*(1.0-0.75*wat);" + BRILHO.replace('WP', 'wp').replace('OUT', 'col').replace('WAT', 'wat') + "float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(col,sky,fg*0.85),1.0);}`;")
open(INDEX, 'w', encoding='utf-8').write(s)
print('ok')
