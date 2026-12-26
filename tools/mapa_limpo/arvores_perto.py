"""Mapa 3D: a mata continua além da borda dos lugares de perto (v12.83).
De perto de um lugar, as árvores grandes do mapa de fora somem (são do tamanho de um bosque inteiro e ficariam
gigantes ao lado das casas). Sem elas, a mata de um lugar como Dol Guldur aparecia como um tapete de árvores num
campo liso. Agora, perto dos lugares carregados, cada árvore do mapa de fora vira um bosque miúdo de árvores do
tamanho das dos lugares, que aparece justamente quando as grandes somem; e as grandes passam a sumir um pouco
mais longe (distância 120 em vez de 90), para não aparecerem gigantes ao lado dos lugares.
Uso: python3 tools/mapa_limpo/arvores_perto.py (uma vez; confere se já existe)."""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('<script id="atlas-v86-relevo">'); b = s.index('</script>', a); seg = s[a:b]
if 'NTREES' in seg:
    print('já aplicado'); raise SystemExit
def rep(x, y):
    global seg
    assert seg.count(x) == 1, (seg.count(x), x[:80]); seg = seg.replace(x, y)
rep('BTREES=null,bufBT=null,nBT=0;', 'BTREES=null,bufBT=null,nBT=0,NTREES=null,bufNT=null,nNT=0;')
rep('BTREES=new Float32Array(M.slice(t0));M.length=t0;',
    'BTREES=new Float32Array(M.slice(t0));M.length=t0;'
    # bosque miúdo em volta de cada árvore grande, numa faixa de 22 unidades em volta dos lugares carregados
    'const t1=M.length;for(const D of DETS){for(let k=0;k<n;k++){const t=TREES[k],x=t[0],y=t[1];'
    'if(x<D.x0-22||x>D.x1+22||y<D.y0-22||y>D.y1+22)continue;const col=[t[2]+0.02,t[3]+0.05,t[4]],trunk=[0.30,0.21,0.13];'
    'for(let q=0;q<16;q++){const h=(Math.imul(k+1,73856093)^Math.imul(q+1,19349663))>>>0;const an=(h%6283)/1000,r=0.2+Math.sqrt(((h>>>12)%1000)/1000)*2.3;'
    'const xx=x+Math.cos(an)*r,yy=y+Math.sin(an)*r;if(inDet(xx,yy))continue;const z=g(xx,yy);if(z>HS*EX*0.45)continue;'
    'const sz=(0.6+((h>>>5)%100)/250)*0.8,cv=0.85+((h>>>9)%30)/100,c2=[col[0]*cv,col[1]*cv,col[2]*cv];'
        # só a copa (o tronco quase não aparece de cima e dobraria o desenho)
    'if((h>>>3)%3)ring(xx,yy,z-0.02,z+0.95*sz,0.26*sz,0,6,c2);else ring(xx,yy,z-0.02,z+0.72*sz,0.3*sz,0,6,c2)}}}'
    'NTREES=M.length>t1?new Float32Array(M.slice(t1)):null;M.length=t1;')
rep('if(bufBT){gl.deleteBuffer(bufBT);bufBT=null}', 'if(bufBT){gl.deleteBuffer(bufBT);bufBT=null}if(bufNT){gl.deleteBuffer(bufNT);bufNT=null;nNT=0}')
rep('if(BTREES){bufBT=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bufBT);gl.bufferData(gl.ARRAY_BUFFER,BTREES,gl.STATIC_DRAW);nBT=BTREES.length/10}',
    'if(BTREES){bufBT=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bufBT);gl.bufferData(gl.ARRAY_BUFFER,BTREES,gl.STATIC_DRAW);nBT=BTREES.length/10}'
    'if(NTREES){bufNT=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bufNT);gl.bufferData(gl.ARRAY_BUFFER,NTREES,gl.STATIC_DRAW);nNT=NTREES.length/10}')
old = 'if(bufBT&&!(k.dist<90&&DEFS.some(D=>cam.x>D.x0-25&&cam.x<D.x1+25&&cam.y>D.y0-25&&cam.y<D.y1+25))){gl.bindBuffer(gl.ARRAY_BUFFER,bufBT);gl.vertexAttribPointer(L[0],3,gl.FLOAT,false,40,0);gl.vertexAttribPointer(L[1],3,gl.FLOAT,false,40,12);gl.vertexAttribPointer(L[2],4,gl.FLOAT,false,40,24);gl.drawArrays(gl.TRIANGLES,0,nBT)}'
new = ('{const perto=k.dist<120&&DEFS.some(D=>cam.x>D.x0-25&&cam.x<D.x1+25&&cam.y>D.y0-25&&cam.y<D.y1+25);const bb=perto?bufNT:bufBT,nn=perto?nNT:nBT;'
       'if(bb&&nn){gl.bindBuffer(gl.ARRAY_BUFFER,bb);gl.vertexAttribPointer(L[0],3,gl.FLOAT,false,40,0);gl.vertexAttribPointer(L[1],3,gl.FLOAT,false,40,12);gl.vertexAttribPointer(L[2],4,gl.FLOAT,false,40,24);gl.drawArrays(gl.TRIANGLES,0,nn)}}')
rep(old, new)
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('árvores de perto em volta dos lugares')
