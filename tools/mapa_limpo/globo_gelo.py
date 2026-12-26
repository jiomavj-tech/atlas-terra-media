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
        # v12.96: gelo de mar visto do alto, e não uma tampa branca: menor, cinza-azulado, com fendas escuras (canais de água)
        # e uma faixa larga de placas soltas na borda, cada vez mais raras até o mar aberto
        'float thr=71.0+(lw-0.5)*20.0+(vn(g*2.0)-0.5)*8.0-7.0*hel-5.0*nl;'
        'float ice=clamp((abs(lat)-thr)/12.0+0.35+(nz-0.5)*0.5,0.0,1.0);'
        'float fn=vn(g*90.0)*0.5+vn(g*210.0)*0.3+vn(g*480.0)*0.2;'
        'float pk=smoothstep(fn-0.025,fn+0.025,ice*1.25-0.12);'
        'float big=vn(g*6.0)*0.6+vn(g*13.0)*0.4;'
        'float l1=1.0-abs(2.0*vn(g*22.0)-1.0),l2=1.0-abs(2.0*vn(g*57.0+vec3(3.1))-1.0);'
        'float lead=max(smoothstep(0.975,0.995,l1),0.6*smoothstep(0.982,0.997,l2))*smoothstep(0.55,0.85,ice);'
        'float rg=pow(1.0-abs(2.0*vn(g*38.0)-1.0),16.0);'
        'vec3 ic=mix(vec3(0.66,0.74,0.81),vec3(0.82,0.86,0.90),smoothstep(0.35,0.75,big))+vec3(0.025)*rg;'
        'ic=mix(ic,vec3(0.14,0.26,0.38),lead*0.45);'
        'ic=mix(mix(c,vec3(0.62,0.72,0.80),0.6),ic,smoothstep(0.3,0.75,ice));'
        # na terra: neve leve por cima do desenho (deixa ver o relevo e a costa)
        'vec3 sn=mix(c,vec3(0.84,0.87,0.90),0.5);'
        'c=mix(c,mix(sn,ic,sea),pk*(0.45+0.5*ice));')
seg = seg[:i] + novo + seg[j:]
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('gelo do globo: gelo de mar com fendas e placas soltas')
