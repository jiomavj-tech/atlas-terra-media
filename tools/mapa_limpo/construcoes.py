"""v12.66: lugares do mapa de fora que eram só um nome passam a ter o que os livros dizem que existe ali, desenhado
pequeno e na cor da pedra e da madeira, para fazer parte do terreno e não parecer um brinquedo posto em cima
(observação do usuário em 25/12). Só aparecem fora dos lugares de perto, como os outros marcos. Uma vez só.
- Pedra de Erech: a pedra negra, redonda, meio enterrada no alto da colina (O Retorno do Rei, livro V, cap. 2).
- Cair Andros: a ilha fortificada no meio do Anduin (O Retorno do Rei, livro V, cap. 4).
- Tharbad: a cidade em ruínas e a ponte quebrada sobre o Griságua (A Sociedade do Anel, livro II, cap. 3).
- Annúminas: as ruínas da capital de Arnor à beira do lago Evendim (A Sociedade do Anel, livro II, cap. 2).
- Rhosgobel: a morada de Radagast na borda da floresta (A Sociedade do Anel, livro II, cap. 2).
- Linhir e Calembel: a cidade na foz do Gilrain e a vila junto ao Ciril (O Retorno do Rei, livro V, cap. 9 e cap. 2).
A aparência das casas e ruínas é a de lugares desse tipo; os livros só dizem o que existe ali."""
import os
INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert '// lugares que eram só nome' not in s, 'já integrado'
ancora = '  // Cirith Ungol\n'
assert s.count(ancora) == 1
JS = r"""  // lugares que eram só nome: o que os livros dizem que existe ali, pequeno e na cor do terreno
  {const ST=[0.56,0.54,0.50],SD=[0.42,0.40,0.37],RF=[0.40,0.28,0.21],WD=[0.38,0.27,0.17],TH=[0.50,0.43,0.28],BK=[0.09,0.09,0.10];
   const casa=(x,y,r,sx,sy,h,wall,roof)=>{const z=g(x,y);box(x,y,sx,sy,z-0.3,z+h,wall,r,roof)};
   let p=P.PedraErech;if(p){const [x,y]=p,z=g(x,y)-0.6;mark0=M.length;cyl(x,y,z,z+1.4,1.5,1.75,9,BK);cyl(x,y,z+1.4,z+2.4,1.75,1.2,9,BK);cyl(x,y,z+2.4,z+2.9,1.2,0,9,BK);land('PedraErech',2.9,1.2)}
   p=P.CairAndros;if(p){const [x,y]=p,z=g(x,y)-0.4;mark0=M.length;cyl(x,y,z,z+1.0,4.2,3.8,10,[0.40,0.42,0.34]);
     for(let q=0;q<10;q++){const a=q/10*Math.PI*2,b=(q+1)/10*Math.PI*2,r=3.4,h=z+2.4;quad([x+Math.cos(a)*r,y+Math.sin(a)*r,z+0.9],[x+Math.cos(b)*r,y+Math.sin(b)*r,z+0.9],[x+Math.cos(b)*r,y+Math.sin(b)*r,h],[x+Math.cos(a)*r,y+Math.sin(a)*r,h],ST)}
     cyl(x+0.6,y-0.4,z+0.9,z+5.2,0.9,0.75,8,ST);cyl(x+0.6,y-0.4,z+5.2,z+6.2,0.85,0,8,SD);land('CairAndros',6.2,1.2)}
   p=P.Tharbad;if(p){const [x,y]=p;mark0=M.length;const ux=0.76,uy=0.64;
<<<<<<< HEAD
     for(const t of [-4.2,-2.4,-0.6,1.2,3.0,4.8]){if(t===1.2)continue;const xx=x+ux*t,yy=y+uy*t,z=g(xx,yy);box(xx,yy,0.45,0.7,z-0.6,z+1.5,SD,Math.atan2(uy,ux))}
     for(const [dx,dy,h] of [[-6.5,-3.0,2.2],[-7.4,-1.0,1.4],[-5.6,-4.6,1.0],[6.8,3.6,1.8],[7.6,1.8,1.1]]){const xx=x+dx,yy=y+dy,z=g(xx,yy);box(xx,yy,0.9,0.35,z-0.3,z+h,ST,dx*0.3)}
=======
     const cx=317.2,cy=432.6;for(const t of [-2.0,-1.0,0.0,1.0,2.0]){const xx=cx+ux*t,yy=cy+uy*t,z=g(xx,yy);box(xx,yy,0.32,0.55,z-0.6,z+(t===0?0.4:1.3),SD,Math.atan2(uy,ux))}{const za=g(cx+ux*-2.6,cy+uy*-2.6);box(cx+ux*-1.5,cy+uy*-1.5,1.3,0.5,za+1.1,za+1.45,SD,Math.atan2(uy,ux))}
     for(const [dx,dy,h] of [[-4.6,-2.4,1.4],[-5.4,-0.8,0.9],[4.8,2.6,1.2],[5.6,1.2,0.7]]){const xx=x+dx,yy=y+dy,z=g(xx,yy);box(xx,yy,0.9,0.35,z-0.3,z+h,ST,dx*0.3)}
>>>>>>> main
     land('Tharbad',2.2,1.2)}
   p=P.Annuminas;if(p){const [x,y]=p;mark0=M.length;
     for(const [dx,dy,h] of [[0,0,4.6],[-2.6,0.8,2.6],[2.4,1.2,3.2],[0.8,2.6,1.6]]){const xx=x+dx,yy=y+dy,z=g(xx,yy);cyl(xx,yy,z-0.4,z+h,0.8,0.65,8,[0.66,0.64,0.58])}
     for(const [dx,dy,r] of [[-1.4,-1.6,0.2],[1.6,-1.2,-0.4],[-3.2,2.4,1.2],[3.6,2.8,0.9]]){const xx=x+dx,yy=y+dy,z=g(xx,yy);box(xx,yy,1.2,0.25,z-0.3,z+0.9,ST,r)}
     land('Annuminas',4.6,1.2)}
   p=P.Rhosgobel;if(p){const [x,y]=p;mark0=M.length;casa(x,y,0.5,1.3,0.9,1.3,WD,TH);casa(x+2.2,y+0.8,1.1,0.7,0.5,0.8,WD,TH);
     for(let q=0;q<14;q++){const a=q/14*Math.PI*2,xx=x+Math.cos(a)*3.2,yy=y+Math.sin(a)*2.6,z=g(xx,yy);box(xx,yy,0.08,0.08,z-0.2,z+0.6,WD,0)}land('Rhosgobel',2.2,1.2)}
   p=P.Linhir;if(p){const [x,y]=p;mark0=M.length;[[0,0,0.2],[1.8,0.6,0.3],[-1.6,0.9,0.1],[0.6,-1.7,0.4],[-0.9,-1.4,1.3],[2.4,-1.2,1.1]].forEach(([dx,dy,r])=>casa(x+dx,y+dy,r,0.75,0.5,0.8,ST,RF));
<<<<<<< HEAD
     const z=g(x+1.4,y+3.2);box(x+1.4,y+3.2,2.4,0.35,z-0.4,z+0.3,SD,0.2);land('Linhir',1.8,1.2)}
=======
     land('Linhir',1.8,1.2)}
>>>>>>> main
   p=P.Calembel;if(p){const [x,y]=p;mark0=M.length;[[0,0,0.6],[1.5,0.9,0.2],[-1.4,0.7,1.1],[0.4,-1.5,0.9],[-1.1,-1.2,0.3]].forEach(([dx,dy,r])=>casa(x+dx,y+dy,r,0.65,0.45,0.7,[0.62,0.56,0.46],TH));land('Calembel',1.6,1.2)}}
"""
s = s.replace(ancora, JS + ancora)
open(INDEX, 'w', encoding='utf-8').write(s)
print('construções nos lugares que eram só nome')
