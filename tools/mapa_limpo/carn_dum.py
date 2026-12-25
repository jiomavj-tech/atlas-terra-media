"""v12.65: a torre preta e lisa que ficava em cima do nome Angmar parecia um brinquedo posto em cima do mapa
(observação do usuário) e estava fora do lugar: é Carn Dûm, a fortaleza do Rei dos Bruxos. Agora fica no ponto de
Carn Dûm, como uma fortaleza de pedra escura no alto de um esporão, da cor da rocha das montanhas, em ruínas e no
tamanho de um lugar (não de um marco gigante). Fonte: O Retorno do Rei, Apêndice A. Uma vez só."""
import os
INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(INDEX, encoding='utf-8').read()
velho = ("  // Carn Dûm (Angmar)\n  {const [x,y]=P.Angmar,z=g(x,y)-1;cyl(x,y,z,z+8,9,8,8,DARK);cyl(x,y,z+8,z+34,3.4,2.4,6,BLACK);"
         "cyl(x,y,z+34,z+42,2.6,0,6,BLACK);land('Angmar',42)}")
assert s.count(velho) == 1, 'já trocado ou mudou'
novo = ("  // Carn Dûm: fortaleza do Rei dos Bruxos em ruínas, de pedra escura, num esporão das montanhas\n"
        "  {const p=P.CarnDum||P.Angmar,k=P.CarnDum?'CarnDum':'Angmar',[x,y]=p,z=g(x,y)-1.5,RK=[0.33,0.31,0.29],RD=[0.22,0.21,0.20];"
        "cyl(x,y,z,z+3.2,7.5,6.2,9,RK);"
        "for(let q=0;q<12;q++){if(q===3||q===4||q===9)continue;const a=q/12*Math.PI*2,b=(q+1)/12*Math.PI*2,r=5.6,h=z+3.2+(q%3?2.2:1.4);"
        "quad([x+Math.cos(a)*r,y+Math.sin(a)*r,z+3],[x+Math.cos(b)*r,y+Math.sin(b)*r,z+3],[x+Math.cos(b)*r,y+Math.sin(b)*r,h],[x+Math.cos(a)*r,y+Math.sin(a)*r,h],RD)}"
        "box(x-0.8,y+0.6,2.2,1.8,z+3,z+7.4,RD,0.4);cyl(x+2.4,y-1.8,z+3,z+11,1.3,1.0,7,RD);cyl(x+2.4,y-1.8,z+11,z+11.6,1.0,0.2,7,RD);"
        "cyl(x-3.6,y-2.2,z+3,z+6.2,0.9,0.8,6,RD);land(k,12)}")
s = s.replace(velho, novo)
open(INDEX, 'w', encoding='utf-8').write(s)
print('Carn Dûm trocado')
