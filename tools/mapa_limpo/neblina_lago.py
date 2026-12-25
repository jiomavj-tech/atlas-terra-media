"""v12.66: a neblina dos vales é calculada do relevo do mapa-base, e o buraco quadrado do lago Vesperturvo
(Evendim) virava um 'lago de neblina' clara, com bordas retas, mesmo depois de o lago ser refeito em 3D. Aqui o
buraco é nivelado só para a conta da neblina (o relevo do mapa não muda). Uma vez só."""
import os
INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert 'FOGFIX' not in s, 'já integrado'
a = 'function fogTex(){const w=GW,h=GH,a=new Float32Array(w*h),b=new Float32Array(w*h);for(let i=0;i<w*h;i++)a[i]=heights[i];'
assert s.count(a) == 1
novo = ('function fogTex(){const w=GW,h=GH,a=new Float32Array(w*h),b=new Float32Array(w*h);const hh=heights.slice();'
        'const FOGFIX=[[224,144,249,169]];for(const [x0,y0,x1,y1] of FOGFIX){const i0=Math.round(x0/MW*(w-1)),i1=Math.round(x1/MW*(w-1)),'
        'j0=Math.round(y0/MH*(h-1)),j1=Math.round(y1/MH*(h-1)),ring=[];for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++)if(j===j0||j===j1||i===i0||i===i1)ring.push(hh[j*w+i]);'
        'ring.sort((p,q)=>p-q);const lv=ring[Math.floor(ring.length*0.2)];for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const k=j*w+i;if(hh[k]<lv)hh[k]=lv}}'
        'for(let i=0;i<w*h;i++)a[i]=hh[i];')
s = s.replace(a, novo)
b = 'd[i]=Math.max(0,a[i]-heights[i])'
assert s.count(b) == 1
s = s.replace(b, 'd[i]=Math.max(0,a[i]-hh[i])')
open(INDEX, 'w', encoding='utf-8').write(s)
print('neblina sem o buraco do lago')
