"""v12.72: gelo dos polos do globo de Arda que se mistura ao mar. Na 12.71 o gelo era um disco liso com borda firme;
agora ele afina na borda em placas soltas no mar, fica um pouco translúcido onde é fino e tem relevo leve (sombra das
cristas). Roda sobre o globo da 12.71 (globo_polo.py). Uso: python3 tools/mapa_limpo/globo_gelo.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('id="atlas-arda-script"'); b = s.index('</script>', a); seg = s[a:b]
i = seg.index('float nz=vn(g*7.0)'); j = seg.index('c=mix(c,ic,ice);', i) + len('c=mix(c,ic,ice);')
novo = ('float nz=vn(g*7.0)*0.5+vn(g*17.0)*0.3+vn(g*41.0)*0.2;'
        'float ice=clamp((abs(lat)-61.0)/9.0+(nz-0.5)*1.6,0.0,1.0);'
        'float fn=vn(g*70.0)*0.55+vn(g*170.0)*0.3+vn(g*420.0)*0.15;'
        'float pk=smoothstep(0.46,0.54,fn+(ice-0.55)*1.3);'
        'float f=vn(g*12.0)*0.45+vn(g*29.0)*0.3+vn(g*71.0)*0.15+vn(g*160.0)*0.1;'
        'float bh=vn(g*26.0)*0.6+vn(g*63.0)*0.4;float bx=vn(g*26.0+vec3(0.025,0.018,0.0))*0.6+vn(g*63.0+vec3(0.025,0.018,0.0))*0.4;'
        'float sh=clamp(0.92+(bh-bx)*3.5,0.75,1.08);'
        'vec3 ic=mix(vec3(0.70,0.78,0.85),vec3(0.90,0.93,0.95),smoothstep(0.2,0.8,f))*sh;'
        'c=mix(c,ic,pk*(0.35+0.65*ice));')
seg = seg[:i] + novo + seg[j:]
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('gelo do globo: borda em placas')
