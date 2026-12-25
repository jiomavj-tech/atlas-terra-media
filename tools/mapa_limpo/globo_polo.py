"""v12.70: globo de Arda sem a mancha branca no polo e mais nítido de perto.
- A cor sai da direção de cada ponto do globo (latitude e longitude calculadas no próprio ponto), e não dos cantos dos
  triângulos: no polo os triângulos se espremem e a imagem saía em riscos.
- A textura cobre só a faixa com mapa (longitude -104 a 104, latitude -72 a 72, ver desenhar_arda.py); fora dela o globo
  pinta a Ekkaia e o gelo dos polos com ruído em 3D, que não estica.
- Precisão alta nas contas da cor quando o aparelho tem (em precisão média a coordenada da textura de 4096 pontos
  perdia casas e a imagem borrava); tela até 2x (era 1,5x).
Uso: python3 tools/mapa_limpo/globo_polo.py"""
import os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDX = os.path.join(REPO, 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('id="atlas-arda-script"'); b = s.index('</script>', a); seg = s[a:b]
VS0 = 'const VS=`attribute vec3 p;attribute vec2 t;uniform mat3 R;uniform float s,asp;varying vec2 uv;varying vec3 n;\nvoid main(){vec3 q=R*p;n=normalize(R*normalize(p));uv=t;gl_Position=vec4(q.x*s/asp,-q.y*s,-q.z*0.5,1.0);}`;'
FS0 = 'const FS=`precision mediump float;uniform sampler2D tex;varying vec2 uv;varying vec3 n;\nvoid main(){vec3 c=texture2D(tex,uv).rgb;'
assert seg.count(VS0) == 1 and seg.count(FS0) == 1
VS1 = 'const VS=`attribute vec3 p;attribute vec2 t;uniform mat3 R;uniform float s,asp;varying vec2 uv;varying vec3 n;varying vec3 o;\nvoid main(){vec3 q=R*p;n=normalize(R*normalize(p));uv=t;o=p;gl_Position=vec4(q.x*s/asp,-q.y*s,-q.z*0.5,1.0);}`;'
FS1 = ('const FS=`#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n'
       'uniform sampler2D tex;varying vec2 uv;varying vec3 n;varying vec3 o;\n'
       'float h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}\n'
       'float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(mix(h3(i),h3(i+vec3(1.0,0.0,0.0)),f.x),mix(h3(i+vec3(0.0,1.0,0.0)),h3(i+vec3(1.0,1.0,0.0)),f.x),f.y),mix(mix(h3(i+vec3(0.0,0.0,1.0)),h3(i+vec3(1.0,0.0,1.0)),f.x),mix(h3(i+vec3(0.0,1.0,1.0)),h3(i+vec3(1.0,1.0,1.0)),f.x),f.y),f.z);}\n'
       'void main(){vec3 g=normalize(o);float lat=degrees(asin(clamp(-g.y,-1.0,1.0))),lon=degrees(atan(g.x,g.z));'
       'vec2 tu=vec2((lon+104.0)/208.0,(72.0-lat)/144.0);float cl=cos(radians(lat));vec3 ek=vec3(0.05+0.03*cl,0.13+0.04*cl,0.30);'
       'vec3 tc=texture2D(tex,clamp(tu,0.0,1.0)).rgb;float ins=step(0.0,tu.x)*step(tu.x,1.0)*step(0.0,tu.y)*step(tu.y,1.0);vec3 c=mix(ek,tc,ins);'
       'float nz=vn(g*7.0)*0.5+vn(g*17.0)*0.3+vn(g*41.0)*0.2;float ice=clamp((abs(lat)-65.5)/1.2+(nz-0.5)*4.0,0.0,1.0);ice=ice*ice*(3.0-2.0*ice);'
       'float f=vn(g*12.0)*0.45+vn(g*29.0)*0.3+vn(g*71.0)*0.15+vn(g*160.0)*0.1;float rg=pow(1.0-abs(2.0*vn(g*55.0)-1.0),10.0);'
       'vec3 ic=mix(vec3(0.74,0.81,0.88),vec3(0.92,0.94,0.96),smoothstep(0.2,0.8,f))*(1.0-0.10*rg);c=mix(c,ic,ice);')
seg = seg.replace(VS0, VS1).replace(FS0, FS1)
D0 = 'const d=Math.min(1.5,window.devicePixelRatio||1);'
assert seg.count(D0) == 1
seg = seg.replace(D0, 'const d=Math.min(2,window.devicePixelRatio||1);')
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('globo: polo e nitidez ajustados')
