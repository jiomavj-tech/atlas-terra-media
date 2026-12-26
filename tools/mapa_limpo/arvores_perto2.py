"""Mapa 3D: a mata miúda em volta dos lugares vai mais longe (v12.85).
Na 12.83 as árvores grandes do mapa de fora davam lugar ao bosque miúdo só até a distância 120 da câmera. Mas quando
se toca num lugar o mergulho para mais longe (de 160 a 230), e ali as árvores grandes ainda apareciam gigantes ao
lado das casas (Minas Tirith, Ithilien). Agora a troca vale até 240, numa faixa de 45 unidades em volta dos lugares
abertos (sem repetir árvores entre lugares vizinhos), com copas de 5 lados para o desenho continuar leve.
Uso: python3 tools/mapa_limpo/arvores_perto2.py (depois do arvores_perto.py; uma vez)."""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('<script id="atlas-v86-relevo">'); b = s.index('</script>', a); seg = s[a:b]
if 'const usados=new Set()' in seg:
    print('já aplicado'); raise SystemExit
def rep(x, y):
    global seg
    assert seg.count(x) == 1, (seg.count(x), x[:80]); seg = seg.replace(x, y)
rep('const t1=M.length;for(const D of DETS){for(let k=0;k<n;k++){const t=TREES[k],x=t[0],y=t[1];'
    'if(x<D.x0-22||x>D.x1+22||y<D.y0-22||y>D.y1+22)continue;',
    'const t1=M.length;const usados=new Set();for(const D of DETS){for(let k=0;k<n;k++){const t=TREES[k],x=t[0],y=t[1];'
    'if(x<D.x0-45||x>D.x1+45||y<D.y0-45||y>D.y1+45||usados.has(k))continue;usados.add(k);')
rep('for(let q=0;q<16;q++){', 'for(let q=0;q<10;q++){')
rep('r=0.2+Math.sqrt(((h>>>12)%1000)/1000)*2.3;', 'r=0.2+Math.sqrt(((h>>>12)%1000)/1000)*2.1;')
rep('if((h>>>3)%3)ring(xx,yy,z-0.02,z+0.95*sz,0.26*sz,0,6,c2);else ring(xx,yy,z-0.02,z+0.72*sz,0.3*sz,0,6,c2)',
    'if((h>>>3)%3)ring(xx,yy,z-0.02,z+0.95*sz,0.28*sz,0,5,c2);else ring(xx,yy,z-0.02,z+0.72*sz,0.32*sz,0,5,c2)')
rep('const perto=k.dist<120&&', 'const perto=k.dist<240&&')
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('mata miúda até 240, faixa de 45')
