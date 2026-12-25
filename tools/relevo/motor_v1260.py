"""Mudanças no mapa 3D, versão 12.60.

1. Erebor abre de frente para o Portão da Frente, vindo do sul: a câmera mira o vale do Portão, com a
   Montanha subindo atrás, em vez de mirar um ponto no meio da encosta (que de perto virava parede).
2. Brilho na água: rios, lagos e mar refletem o céu quando vistos de lado e mostram o reflexo do sol em
   ondinhas, no mapa de fora e nos lugares de perto (antes a água era uma cor chapada).
3. Neblina nos vales: uma névoa clara e em fiapos nos fundos de vale e nas baixadas (onde o chão fica abaixo
   da média dos arredores), mais visível de média distância; some no mapa inteiro e fica rala bem de perto.
   O mapa da névoa é calculado uma vez, ao abrir, a partir do relevo de fora (textura tFog, unidade 5).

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
if 'function fogTex(' not in s:
 # 3. neblina nos vales
 rep("'sun','tMask','tGrain'", "'sun','tMask','tGrain','tFog'")
 rep("texGrain=null,hiBusy=false;", "texGrain=null,texFog=null,hiBusy=false;")
 rep("function grainTex(){",
     "/* neblina nos vales: fundo de vale = chão abaixo da média dos arredores (caixa de ~20 unidades), calculado do relevo de fora */\n"
     "function fogTex(){const w=GW,h=GH,a=new Float32Array(w*h),b=new Float32Array(w*h);for(let i=0;i<w*h;i++)a[i]=heights[i];\n"
     "  const box=(src,dst,R,hor)=>{for(let j=0;j<(hor?h:w);j++){let acc=0,n=0;const L=hor?w:h,at=k=>hor?src[j*w+k]:src[k*w+j];for(let k=0;k<Math.min(L,R);k++){acc+=at(k);n++}\n"
     "    for(let k=0;k<L;k++){if(k+R<L){acc+=at(k+R);n++}if(k-R-1>=0){acc-=at(k-R-1);n--}const v=acc/n;if(hor)dst[j*w+k]=v;else dst[k*w+j]=v}}};\n"
     "  const R=Math.max(4,Math.round(w/49));box(a,b,R,true);box(b,a,R,false);box(a,b,R,true);box(b,a,R,false);\n"
     "  const d=new Float32Array(w*h);let mx=0;for(let i=0;i<w*h;i++){d[i]=Math.max(0,a[i]-heights[i]);if(d[i]>mx)mx=d[i]}\n"
     "  const srt=Array.from(d).filter(v=>v>0).sort((x,y)=>x-y),p95=srt.length?srt[Math.floor(srt.length*0.95)]:1;\n"
     "  const u=new Uint8Array(w*h);for(let i=0;i<w*h;i++){const t=Math.min(1,d[i]/(p95||1));u[i]=Math.round(255*t*t*(3-2*t))}\n"
     "  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,w,h,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,u);\n"
     "  [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER].forEach(q=>gl.texParameteri(gl.TEXTURE_2D,q,gl.LINEAR));gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t}\n"
     "function grainTex(){")
 rep("texGrain=grainTex();", "texGrain=grainTex();try{texFog=fogTex()}catch(e){texFog=null}")
 rep("gl.bindTexture(gl.TEXTURE_2D,texGrain);gl.uniform1i(pT.u.tGrain,4);",
     "gl.bindTexture(gl.TEXTURE_2D,texGrain);gl.uniform1i(pT.u.tGrain,4);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,texFog||texGrain);gl.uniform1i(pT.u.tFog,5);")
 rep("gl.bindTexture(gl.TEXTURE_2D,texGrain);gl.uniform1i(pD.u.tGrain,4);",
     "gl.bindTexture(gl.TEXTURE_2D,texGrain);gl.uniform1i(pD.u.tGrain,4);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,texFog||texGrain);gl.uniform1i(pD.u.tFog,5);")
 rep("wz=p.z;vv=C-p;}`;", "wz=p.z;vv=C-p;mu=vec2(p.x/${MW}.0,p.y/${MH}.0);}`;")
 rep("varying float wz;varying vec3 vv;", "varying float wz;varying vec3 vv;varying vec2 mu;")
 rep("varying vec3 vv;void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)", "varying vec3 vv;varying vec2 mu;void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)")
 rep("uniform float fog0,fog1;uniform vec3 sun;uniform sampler2D tMask;", "uniform float fog0,fog1;uniform vec3 sun;uniform sampler2D tMask,tFog;")
 rep("uniform sampler2D tDet,tGrain;uniform float fog0,fog1;", "uniform sampler2D tDet,tGrain,tFog;uniform float fog0,fog1;")
 NEV = ("{float fv=texture2D(tFog,MU).r;float wi=0.55+0.9*texture2D(tGrain,WP*0.035+vec2(0.13,0.71)).r*texture2D(tGrain,WP*0.011+vec2(0.6,0.2)).r*1.6;"
        "float mz=clamp(fv*wi,0.0,1.0)*FORCA*smoothstep(8.0,45.0,zc)*(1.0-smoothstep(700.0,1500.0,zc));OUT=mix(OUT,vec3(0.86,0.89,0.92),mz);}")
 rep("float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(lit", NEV.replace('MU','uv').replace('WP','wp').replace('OUT','lit').replace('FORCA','0.32') + "float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(lit")
 rep("float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(col", NEV.replace('MU','mu').replace('WP','(mu*vec2(984.0,877.0))').replace('OUT','col').replace('FORCA','0.12') + "float fg=smoothstep(fog0,fog1,zc);gl_FragColor=vec4(mix(col")
open(INDEX, 'w', encoding='utf-8').write(s)
print('ok')
