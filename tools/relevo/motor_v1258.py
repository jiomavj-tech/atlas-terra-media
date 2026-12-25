"""Mudanças no motor do relevo 3D (script atlas-v86-relevo) e no mapa 3D, versão 12.58.

1. Grão fino de perto: uma textura de ruído de 256x256, que se repete, é misturada ao chão quando a câmera
   chega perto (no mapa de fora e nos 28 lugares). Some sozinha de longe (mipmap) e é mais fraca na água.
   Substitui o ruído quadriculado antigo, que aparecia como quadradinhos no zoom alto.
2. Textura em resolução dobrada: o lugar mais perto da câmera troca a textura leve (embutida) pela dobrada
   (imagens/relevo/...), só quando se chega perto; só um lugar por vez fica com ela, para poupar memória do
   celular. Se a imagem não abrir (por exemplo, arquivo aberto sem servidor), fica a leve.
3. Câmera: quando o relevo tapa a vista (encosta de montanha no zoom máximo), a câmera sobe mais e olha de
   cima, em vez de encostar na parede da montanha.
4. Zoom fora dos 28 lugares: de 7x para 14x.
5. A ajuda "1 dedo: mover..." some depois do primeiro toque e não volta nas próximas aberturas.

Rodar uma vez sobre o index.html (confere cada trecho antes de trocar).
"""
import os, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(REPO, 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert 'tGrain' not in s, 'já aplicado'


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


PREC = "#ifdef GL_FRAGMENT_PRECISION_HIGH\\nprecision highp float;\\n#else\\nprecision mediump float;\\n#endif\\n"

# --- 1. grão fino -------------------------------------------------------------------------------------
rep("p.u={};['T','R','Up','F','C','f','W','H','A','B','fog0','fog1','tMap','tLight','sun','tMask']",
    "p.u={};['T','R','Up','F','C','f','W','H','A','B','fog0','fog1','tMap','tLight','sun','tMask','tGrain']")
rep("const FT=`precision mediump float;uniform sampler2D tMap,tLight;",
    "const PREC=`" + PREC.replace('\\n', '\n') + "`;\nconst FT=`${PREC}uniform sampler2D tMap,tLight,tGrain;")
rep("float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\n", "")
rep(" float g=hash(floor(uv*vec2(1600.0,1426.0)))*0.06-0.03;col+=g;\n",
    " vec2 wp=uv*vec2(984.0,877.0);float gn=1.0-smoothstep(90.0,420.0,zc);\n"
    " float g=(texture2D(tGrain,wp*0.11).r-0.5)*0.22+(texture2D(tGrain,wp*0.47+0.31).r-0.5)*0.16;col*=1.0+g*gn*(1.0-0.75*lm.b);\n")
rep("const VD=`attribute vec3 p;${CAMV}uniform vec4 rect;varying vec2 uv;varying float zc;\n"
    "void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);}`;",
    "const VD=`attribute vec3 p;${CAMV}uniform vec4 rect;varying vec2 uv;varying vec2 wp;varying float zc;\n"
    "void main(){float z;gl_Position=proj(p,z);zc=z;uv=(p.xy-rect.xy)/(rect.zw-rect.xy);wp=p.xy-rect.xy;}`;")
rep("const FD=`precision mediump float;uniform sampler2D tDet;uniform float fog0,fog1;varying vec2 uv;varying float zc;\n"
    "void main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;",
    "const FD=`${PREC}uniform sampler2D tDet,tGrain;uniform float fog0,fog1;varying vec2 uv;varying vec2 wp;varying float zc;\n"
    "void main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;"
    "float gn=1.0-smoothstep(30.0,170.0,zc),wat=smoothstep(0.02,0.12,col.b-max(col.r,col.g)*0.95);"
    "float g=(texture2D(tGrain,wp*0.31).r-0.5)*0.14+(texture2D(tGrain,wp*1.37+0.17).r-0.5)*0.11;col*=1.0+g*gn*(1.0-0.75*wat);")
rep("texMap=null,texLight=null;", "texMap=null,texLight=null,texGrain=null,hiBusy=false;")
GRAIN = (
    "/* grão fino: ruído suave de 256x256 que se repete sem emenda (5 oitavas); dá textura ao chão de perto */\n"
    "function grainTex(){const N=256,f=new Float32Array(N*N);let sd=20261225;const rnd=()=>(sd=(sd*1103515245+12345)&0x7fffffff)/0x7fffffff;let amp=1;\n"
    "  for(const c of [8,16,32,64,128]){const g=new Float32Array(c*c);for(let i=0;i<c*c;i++)g[i]=rnd();\n"
    "    for(let y=0;y<N;y++)for(let x=0;x<N;x++){const fx=x*c/N,fy=y*c/N,i=fx|0,j=fy|0,u=fx-i,v=fy-j,su=u*u*(3-2*u),sv=v*v*(3-2*v),i1=(i+1)%c,j1=(j+1)%c;\n"
    "      f[y*N+x]+=amp*((g[j*c+i]*(1-su)+g[j*c+i1]*su)*(1-sv)+(g[j1*c+i]*(1-su)+g[j1*c+i1]*su)*sv)}amp*=0.62}\n"
    "  let lo=1e9,hi=-1e9;for(const v of f){if(v<lo)lo=v;if(v>hi)hi=v}const a=new Uint8Array(N*N);for(let i=0;i<N*N;i++)a[i]=Math.round((f[i]-lo)/(hi-lo)*255);\n"
    "  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,N,N,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,a);gl.generateMipmap(gl.TEXTURE_2D);\n"
    "  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);\n"
    "  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);\n"
    "  const ext=gl.getExtension('EXT_texture_filter_anisotropic')||gl.getExtension('WEBKIT_EXT_texture_filter_anisotropic');if(ext)gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(8,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));return t}\n")
rep("texMap=tex(img,Math.min(2048,maxT));texLight=tex(lm,Math.min(1024,maxT));",
    "texMap=tex(img,Math.min(2048,maxT));texLight=tex(lm,Math.min(1024,maxT));texGrain=grainTex();")
rep("function setModels(P){if(!ok)return;", GRAIN + "function setModels(P){if(!ok)return;")
rep("gl.drawElements(gl.TRIANGLES,nIdx,uintOK?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT,0);",
    "gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,texGrain);gl.uniform1i(pT.u.tGrain,4);"
    "gl.drawElements(gl.TRIANGLES,nIdx,uintOK?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT,0);")
rep("gl.uniform1i(pD.u.tDet,2);gl.bindBuffer(gl.ARRAY_BUFFER,DET.buf);",
    "gl.uniform1i(pD.u.tDet,2);gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,texGrain);gl.uniform1i(pD.u.tGrain,4);gl.bindBuffer(gl.ARRAY_BUFFER,DET.buf);")

# --- 2. textura em resolução dobrada no lugar mais perto ----------------------------------------------
HI = (
    "/* textura dobrada (imagens/relevo/): só no lugar onde a câmera está, quando chega perto; um lugar por vez */\n"
    "function potHi(im){const cap=Math.min(4096,gl.getParameter(gl.MAX_TEXTURE_SIZE)),p2=n=>Math.pow(2,Math.ceil(Math.log2(n)));let tw=Math.min(cap,p2(im.width)),th=Math.min(cap,p2(im.height));\n"
    "  while(tw*th>8388608){if(tw/im.width>=th/im.height)tw/=2;else th/=2}return [tw,th]}\n"
    "function upTex(t,im,tw,th){const c=document.createElement('canvas');c.width=tw;c.height=th;c.getContext('2d').drawImage(im,0,0,tw,th);\n"
    "  gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D)}\n"
    "async function upHi(D){if(hiBusy||D.hi||D.hiFail||!D.def.texHi)return;hiBusy=true;try{const im=await load(D.def.texHi);if(!D.tex)return;\n"
    "  const [tw,th]=potHi(im);upTex(D.tex,im,tw,th);D.hi=true;for(const O of DETS)if(O!==D&&O.hi)downHi(O);document.dispatchEvent(new Event('atlas:relevo-detalhe'))}\n"
    "  catch(e){D.hiFail=true}finally{hiBusy=false}}\n"
    "async function downHi(D){D.hi=false;try{const im=await load(D.def.tex);if(!D.tex||D.hi)return;const maxT=gl.getParameter(gl.MAX_TEXTURE_SIZE);upTex(D.tex,im,Math.min(2048,maxT),Math.min(1024,maxT))}catch(e){}}\n")
rep("function gpuFree(D){if(!D.buf)return;gl.deleteBuffer(D.buf);gl.deleteBuffer(D.ib);gl.deleteTexture(D.tex);D.buf=D.ib=D.tex=null}",
    "function gpuFree(D){if(!D.buf)return;gl.deleteBuffer(D.buf);gl.deleteBuffer(D.ib);gl.deleteTexture(D.tex);D.buf=D.ib=D.tex=null;D.hi=false}\n" + HI.rstrip('\n'))
rep("{const w=wantDets(cam,k);if(w.length!==DETS.length||w.some(D=>!D.buf))syncDets(w)}",
    "{const w=wantDets(cam,k);if(w.length!==DETS.length||w.some(D=>!D.buf))syncDets(w);if(k.dist<95){const D=inDet(cam.x,cam.y);if(D&&D.buf&&!D.hi)upHi(D)}}")

# --- 3. câmera não encosta na parede da montanha --------------------------------------------------------
rep("need=Math.min(need,T[2]+dist*1.3);", "need=Math.min(need,T[2]+dist*2.4);")

# --- 4. zoom fora dos lugares ---------------------------------------------------------------------------
rep("return zFit*110;return zFit*7}", "return zFit*110;return zFit*14}")

# --- 5. ajuda dos dedos some depois do primeiro toque ---------------------------------------------------
rep('<p class="m3-help">1 dedo: mover • 2 dedos: aproximar e girar • 2 dedos para cima/baixo: inclinar</p>\n',
    '<p class="m3-help" id="m3Help">1 dedo: mover • 2 dedos: aproximar e girar • 2 dedos para cima/baixo: inclinar</p>\n'
    '<script id="atlas-m3-ajuda">(()=>{const h=document.getElementById(\'m3Help\');if(!h)return;const K=\'atlas-m3-ajuda-vista\';'
    'let vista=false;try{vista=localStorage.getItem(K)===\'1\'}catch(e){}if(vista){h.hidden=true;return}'
    'const st=h.parentNode;const off=()=>{h.hidden=true;try{localStorage.setItem(K,\'1\')}catch(e){}st.removeEventListener(\'pointerdown\',off,true)};'
    'st.addEventListener(\'pointerdown\',off,true)})();</script>\n')

open(INDEX, 'w', encoding='utf-8').write(s)
print('motor 12.58 aplicado')
