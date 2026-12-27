import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# Erech e o vale do Morthond (O Retorno do Rei, livro V, cap. 2, "A Passagem da Companhia Cinzenta"): saindo das
# Sendas dos Mortos, Aragorn desce o vale do Morthond e chega à meia-noite à colina de Erech, onde está a Pedra: "uma
# pedra negra, redonda como um grande globo, da altura de um homem, embora metade estivesse enterrada", trazida de
# Númenor por Isildur. O povo do vale fugiu de medo. No dia seguinte a Companhia passou por Calembel, sobre o Ciril.
# A aparência da colina, das casas e de Calembel é desenho do Atlas; os livros dão só o que está citado acima.
R=Region('erech',488,566,526,602,PX=40,GR=5,seed=521,out='/tmp/claude-0/b12')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
water=None
STONE=(503.0,584.0);CAL=(517.0,592.0);EXIT=(515.2,571.4)
# o Morthond desce do alto do vale, onde saem as Sendas, para o sudoeste, passando a leste da colina
MOR=[(EXIT[0]+0.2,EXIT[1]+0.4),(514.2,574.0),(513.2,576.0),(511.8,577.5),(510.5,579.0),(509.5,581.0),(509.2,583.5),(508.6,586.0),(507.2,588.0),(506.6,590.5),(505.4,592.7),(504.6,595.5),(503.4,597.5),(501.6,600.0),(499.4,602.5)]
hbs=cv2.GaussianBlur(R.hb,(0,0),3);nz=R.noise(8,5,3,True)
hd=hbs+0.008*nz
# a colina de Erech: redonda, de topo largo e baixo
r=np.hypot((GX-STONE[0])/1.15,(GY-STONE[1]+0.1)/1.0)
hd=hd+0.05*(1-sstep(0.4,3.2,r))+0.006*(1-sstep(0,0.8,r))
# a colina de Calembel, menor
rc=np.hypot(GX-CAL[0],GY-CAL[1]);hd=hd+0.025*(1-sstep(0.3,2.4,rc))
# a saída das Sendas: uma ravina estreita que desce da montanha
RAV=[(EXIT[0]+0.9,EXIT[1]-3.6),(EXIT[0]+0.5,EXIT[1]-1.8),EXIT,(EXIT[0]+0.2,EXIT[1]+0.6)]
from scipy.spatial import cKDTree
Pr,Sr=dense(RAV);drv=cKDTree(Pr).query(np.stack([GX.ravel(),GY.ravel()],1))[0].reshape(GX.shape)
hd=hd-0.06*(1-sstep(0.2,0.9,drv))*sstep(566,568.5,GY)*(1-sstep(571.0,572.5,GY))
# o rio: leito próprio, descendo sempre
Pm,Sm=dense(MOR);dm,im_=cKDTree(Pm).query(np.stack([GX.ravel(),GY.ravel()],1));dm=dm.reshape(GX.shape);tm=(Sm[im_]/Sm[-1]).reshape(GX.shape)
z0=float(R.hb[int((MOR[0][1]-R.Y0)*R.GR),int((MOR[0][0]-R.X0)*R.GR)]);z1=float(R.hb[-1,max(0,int((MOR[-1][0]-R.X0)*R.GR))])
zr=np.minimum(z0-0.03,z1+0.12)*(1-tm)**1.6+z1*(1-(1-tm)**1.6)
zr=np.minimum(zr,cv2.GaussianBlur(hbs,(0,0),6))
vv=1-sstep(0.3,4.0,dm);cut=np.minimum(hd,zr+0.025*sstep(0.2,4.0,dm))
cut=np.maximum(cut,hd-0.035*(1-sstep(0.3,4.0,dm)))   # o vale não vira um corte fundo
hd=hd*(1-vv)+cut*vv
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
gr=C(104,124,66)*(1-np.clip(n1+0.5,0,1))+C(86,104,56)*np.clip(n1+0.5,0,1)
img+=(gr*0.6+R.base_tex(8)*1.1*0.4)*(1+n2*0.08)
hill=1-sstep(2.5,3.6,np.hypot(UX-STONE[0],UY-STONE[1]))
rk=np.clip(sstep(1.3,2.8,R.slope),0,1)*(1-hill);img=R.paint(img,rk,C(112,108,100)*(1+R.noise(80,4,8)[...,None]*0.14),0.85)
# a ravina escura das Sendas
ravT=R.line_mask(RAV,0.35,blur=2.0);img=R.paint(img,ravT,C(40,40,44),0.75)
# capim gasto no alto da colina, em volta da Pedra
st=1-sstep(0.35,0.9,np.hypot(UX-STONE[0],UY-STONE[1]));img=R.paint(img,st,C(122,118,92),0.6)
water=np.clip(R.line_mask(MOR,0.34,blur=1.2)*1.4,0,1)*(sstep(0.0,0.06,np.asarray(np.linspace(0,1,R.TH))[:,None]*0+1))
bank=np.clip(R.line_mask(MOR,0.9,blur=4.0)-water,0,1)
# campos lavrados perto das casas e de Calembel (o povo do vale fugiu; os campos ficaram)
fx=np.floor((UX*0.9+UY*0.4)/0.7);fy=np.floor((UY*0.9-UX*0.4)/0.5);fr=np.sin(fx*12.9898+fy*78.233)*43758.5453;fr=fr-np.floor(fr)
near=np.maximum.reduce([1-sstep(1.0,3.2,np.hypot(UX-cx,UY-cy)) for cx,cy in [(507.0,580.5),(500.5,590.0),(510.0,595.5),CAL]])
fld=(fr>0.45)*near*(1-sstep(1.0,1.8,R.slope))
img=R.paint(img,fld,C(140,132,80)*(1+R.noise(160,3,21)[...,None]*0.1),0.55)
img=R.paint(img,(fr>0.8)*near*(1-sstep(1.0,1.8,R.slope)),C(122,104,70),0.5)
img=R.paint(img,bank,C(98,112,70),0.45)
img=R.paint(img,water,C(46,62,70)*(1+R.noise(120,3,13)[...,None]*0.05))   # águas escuras do Morthond (Raiz Negra)
img,roadm=R.road(img,[(EXIT[0]-0.3,EXIT[1]+0.7),(512.8,574.5),(510.6,576.8),(508.4,578.6),(506.6,580.6),(504.6,582.0),(STONE[0]+0.3,STONE[1]-0.6)],0.09,C(140,130,104),C(96,90,70))
img,roadm2=R.road(img,[(STONE[0]+0.6,STONE[1]+0.6),(507.5,587.2),(511.5,589.6),(CAL[0]-0.6,CAL[1]-0.2),(CAL[0]+0.8,CAL[1]+0.4),(R.X1+1,593.6)],0.09,C(140,130,104),C(96,90,70))
roadm=np.maximum(roadm,roadm2)
fin=R.light(img);R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(5210)
z=gz(*STONE)
# a Pedra: um globo negro com a metade de cima à mostra (aumentada para se ver de longe: em escala, a altura de um
# homem seria um ponto)
M.append(['blobA',STONE[0],STONE[1],z-0.06,[[0.62,0],[0.6,0.15],[0.53,0.33],[0.4,0.48],[0.22,0.58],[0.01,0.62]],18,'#141418'])   # maior desde a 12.158
# o alto do morro em volta da Pedra fica limpo: um anel de terra batida
for k in range(14):
    a=k/14*6.28;x,y=STONE[0]+math.cos(a)*0.95,STONE[1]+math.sin(a)*0.95;zz=gz(x,y)
    M.append(['boxA',x,y,0.05,0.04,zz-0.03,zz+0.06,a,'#6a6458',None])
# a saída das Sendas: uma boca escura na encosta, entre duas pedras
ze=gz(EXIT[0],EXIT[1]-0.2)
M.append(['boxA',EXIT[0],EXIT[1]-0.25,0.34,0.06,ze-0.05,ze+0.6,0.2,'#0c0c0e',None])
for dx in (-0.45,0.45):
    x,y=EXIT[0]+dx*0.98,EXIT[1]-0.25+dx*0.2;zz=gz(x,y);M.append(['boxA',x,y,0.11,0.11,zz-0.05,zz+0.72,0.2,'#5e5a54',None])
M.append(['boxA',EXIT[0],EXIT[1]-0.2,0.58,0.1,ze+0.6,ze+0.78,0.2,'#5e5a54',None])
# casas abandonadas do vale, perto do rio
for cx,cy,n in [(507.0,580.5,5),(500.5,590.0,4),(510.0,595.5,4)]:
    for q in range(n):
        x,y=cx+rr.uniform(-0.9,0.9),cy+rr.uniform(-0.7,0.7)
        if R.at(water,x,y)>0.05 or R.at(bank,x,y)>0.5: continue
        zz=gz(x,y);M.append(['boxA',x,y,0.11,0.08,zz-0.03,zz+0.1,rr.uniform(0,3.1),'#8a7d68','#5a4a3c'])
# Calembel sobre a colina
for q in range(12):
    a=q/12*6.28;d=rr.uniform(0.3,0.95);x,y=CAL[0]+math.cos(a)*d,CAL[1]+math.sin(a)*d*0.8;zz=gz(x,y)
    M.append(['boxA',x,y,0.12,0.09,zz-0.03,zz+0.11,a,'#9a8e78','#6a4e3c'])
zz=gz(*CAL);M.append(['boxA',CAL[0],CAL[1],0.22,0.12,zz-0.03,zz+0.16,0.4,'#a09482','#5e4636'])
# árvores: pinheiros nas encostas da montanha, folhosas no vale, salgueiros no rio
wbank=np.clip(cv2.dilate(water,np.ones((15,15),np.uint8))-water,0,1)
for _ in range(16000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(water,x,y)>0.05 or R.at(roadm,x,y)>0.05 or math.hypot(x-STONE[0],y-STONE[1])<1.6 or math.hypot(x-CAL[0],y-CAL[1])<1.1: continue
    if R.at(rk,x,y)>0.5 or R.at(ravT,x,y)>0.2: continue
    sh=R.at(wbank,x,y)
    if sh>0.3 and R.rng.random()<0.06: R.tree(x,y,R.rng.uniform(0.45,0.65),2,C(84,112,58)*R.rng.uniform(0.85,1.1))
    elif y<575 and R.rng.random()<0.03: R.tree(x,y,R.rng.uniform(0.5,0.8),0,C(46,70,44)*R.rng.uniform(0.85,1.1))
    elif R.rng.random()<(0.03 if R.at(bank,x,y)>0.15 else 0.008): R.tree(x,y,R.rng.uniform(0.5,0.8),1,C(66,92,46)*R.rng.uniform(0.85,1.1))
R.TOPS=[[STONE[0],STONE[1],0.5,0.3]]
R.PL={'PedraErech':STONE,'ColinaErech':(STONE[0]+0.2,STONE[1]+1.3),'SaidaSendas':(EXIT[0],EXIT[1]-0.3),'ValeMorthond':(506.5,577.5),'Calembel':CAL}
R.save_json()
