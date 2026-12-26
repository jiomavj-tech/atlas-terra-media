"""Gelo dos polos do globo de Arda (troca a conta do gelo no sombreador; pode rodar de novo sobre si mesmo).
v12.72: borda em placas soltas no mar, translúcido onde é fino, relevo leve.
v12.73: sem o disco redondo: a borda varia em grandes recortes, desce pelo Helcaraxë (o Gelo Atritante, entre Araman
e a Terra-média) e não chega a Angband;
v12.91: o meio do gelo fica liso (as manchas fofas pareciam algodão), com cristas finas; o gelo é translúcido e deixa ver o mar embaixo, mais apagado; perto da
terra ele desce mais (gelo preso à costa) e, em cima da terra, vira só neve leve sobre o desenho.
Uso: python3 tools/mapa_limpo/globo_gelo.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('id="atlas-arda-script"'); b = s.index('</script>', a); seg = s[a:b]
i = seg.index('float nz=vn(g*7.0)'); j = seg.index('c=mix(c,', seg.index('vec3 ic=', i)); j = seg.index(');', j) + 2
novo = ('float nz=vn(g*7.0)*0.5+vn(g*17.0)*0.3+vn(g*41.0)*0.2;'
        'float lw=vn(g*4.0)*0.55+vn(g*9.0)*0.3+vn(g*19.0)*0.15;float hel=1.0-smoothstep(0.06,0.20,distance(g,vec3(-0.143,-0.9085,0.393)));'
        # terra perto: 8 amostras da textura em volta (o mar do desenho é azul); o gelo preso à costa desce mais
        'float sea=1.0-ins*smoothstep(0.02,0.10,tc.r-tc.b+0.08);float nl=0.0;'
        'for(int k=0;k<8;k++){float an=float(k)*0.7854;vec2 q=tu+vec2(cos(an)*0.018,sin(an)*0.025);'
        'vec3 t2=texture2D(tex,clamp(q,0.0,1.0)).rgb;float in2=step(0.0,q.x)*step(q.x,1.0)*step(0.0,q.y)*step(q.y,1.0);'
        'nl+=in2*smoothstep(0.02,0.10,t2.r-t2.b+0.08);}nl/=8.0;'
        'float thr=67.0+(lw-0.5)*15.0-6.0*hel-5.0*nl;'
        'float ice=clamp((abs(lat)-thr)/4.0+(nz-0.5)*0.9,0.0,1.0);'
        'float fn=vn(g*70.0)*0.55+vn(g*170.0)*0.3+vn(g*420.0)*0.15;'
        'float pk=smoothstep(0.47,0.53,fn+(ice-0.5)*1.8);'
        'float f=vn(g*12.0)*0.45+vn(g*29.0)*0.3+vn(g*71.0)*0.15+vn(g*160.0)*0.1;'
        'float bh=vn(g*26.0)*0.6+vn(g*63.0)*0.4;float bx=vn(g*26.0+vec3(0.025,0.018,0.0))*0.6+vn(g*63.0+vec3(0.025,0.018,0.0))*0.4;'
        'float sh=clamp(0.92+(bh-bx)*3.5,0.75,1.08);'
        'float rg=pow(1.0-abs(2.0*vn(g*38.0)-1.0),14.0);'
        # v12.91: no meio do gelo, sem as manchas fofas (parecia algodão): liso, só com cristas finas
        'float fl=smoothstep(0.45,1.0,ice);'
        'vec3 ic=mix(vec3(0.76,0.82,0.87),mix(vec3(0.70,0.77,0.83),vec3(0.82,0.86,0.90),smoothstep(0.3,0.7,f)),1.0-0.75*fl)*mix(1.0,sh,0.5-0.35*fl)+vec3(0.03)*rg*(1.0-0.5*fl);'
        # no mar, placas de gelo; na terra, neve leve por cima do desenho (deixa ver o relevo e a costa)
        'vec3 sn=mix(c,vec3(0.86,0.89,0.92),0.55)*sh;'
        'c=mix(c,mix(sn,ic,sea),pk*(0.45+0.45*ice));')
seg = seg[:i] + novo + seg[j:]
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('gelo do globo: borda em placas, presa à costa')
