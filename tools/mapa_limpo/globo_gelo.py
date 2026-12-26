"""Gelo dos polos do globo de Arda (troca a conta do gelo no sombreador; pode rodar de novo sobre si mesmo).
v12.72: borda em placas soltas no mar, translúcido onde é fino, relevo leve.
v12.73: sem o disco redondo: a borda varia em grandes recortes, desce pelo Helcaraxë (o Gelo Atritante, entre Araman
e a Terra-média) e não chega a Angband; o gelo é translúcido e deixa ver o mar embaixo, mais apagado.
Uso: python3 tools/mapa_limpo/globo_gelo.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('id="atlas-arda-script"'); b = s.index('</script>', a); seg = s[a:b]
i = seg.index('float nz=vn(g*7.0)'); j = seg.index('c=mix(c,ic,', i); j = seg.index(');', j) + 2
novo = ('float nz=vn(g*7.0)*0.5+vn(g*17.0)*0.3+vn(g*41.0)*0.2;'
        'float lw=vn(g*2.2)*0.6+vn(g*5.0)*0.4;float hel=1.0-smoothstep(0.06,0.20,distance(g,vec3(-0.143,-0.9085,0.393)));'
        'float thr=67.5+(lw-0.5)*7.0-5.0*hel;'
        'float ice=clamp((abs(lat)-thr)/6.0+(nz-0.5)*1.2,0.0,1.0);'
        'float fn=vn(g*70.0)*0.55+vn(g*170.0)*0.3+vn(g*420.0)*0.15;'
        'float pk=smoothstep(0.36,0.64,fn+(ice-0.5)*1.6);'
        'float f=vn(g*12.0)*0.45+vn(g*29.0)*0.3+vn(g*71.0)*0.15+vn(g*160.0)*0.1;'
        'float bh=vn(g*26.0)*0.6+vn(g*63.0)*0.4;float bx=vn(g*26.0+vec3(0.025,0.018,0.0))*0.6+vn(g*63.0+vec3(0.025,0.018,0.0))*0.4;'
        'float sh=clamp(0.92+(bh-bx)*3.5,0.75,1.08);'
        'float rg=pow(1.0-abs(2.0*vn(g*38.0)-1.0),8.0);float ld=1.0-smoothstep(0.015,0.04,abs(vn(g*14.0)-0.5));'
        'vec3 ic=mix(vec3(0.62,0.70,0.77),vec3(0.82,0.86,0.89),smoothstep(0.25,0.75,f))*sh+vec3(0.06)*rg;'
        'c=mix(c,ic,pk*(0.25+0.6*ice)*(1.0-0.65*ld)*(0.8+0.2*lw));')
seg = seg[:i] + novo + seg[j:]
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('gelo do globo: borda em placas')
