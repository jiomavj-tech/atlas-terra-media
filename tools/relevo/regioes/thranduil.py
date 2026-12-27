import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
R=Region('thranduil',606,112,646,146,PX=40,GR=5,seed=231,out='/tmp/claude-0/b6')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
water=R.base_water(0.5,0.1)
# o rio da Floresta, tirado do mapa-base; os salões ficam numa colina à beira dele
ys,xs=np.where(water>0.6);pts=np.stack([R.X0+xs/R.PX,R.Y0+ys/R.PX],1)
c=pts[np.argmin(np.hypot(pts[:,0]-629,pts[:,1]-130))]
GATE=(float(c[0]),float(c[1])-0.35);HALL=(GATE[0]+0.2,GATE[1]-1.2)
hbs=cv2.GaussianBlur(R.hb,(0,0),3);nz=R.noise(8,5,3,True)
# v12.67: os salões ficam DENTRO de uma colina (O Hobbit, cap. 8 e 9): a colina cresce e ganha um paredão de pedra
# do lado do rio, onde ficam os portões e, rio abaixo, a comporta por onde saem os barris
down0=pts[np.argmin(np.hypot(pts[:,0]-(GATE[0]+2.2),pts[:,1]-(GATE[1]+0.9)))]
WG=(float(down0[0])-0.15,float(down0[1])-0.42)
hd=hbs+0.012*nz+0.11*gauss(HALL[0],HALL[1]-0.2,2.6,GX,GY)+0.05*gauss((HALL[0]+WG[0])/2,(HALL[1]+WG[1])/2-0.2,1.8,GX,GY)   # a colina dos salões, maior desde a 12.155
from scipy.spatial import cKDTree
CL=[(GATE[0]-1.1,GATE[1]-0.05),(GATE[0],GATE[1]-0.02),(WG[0]+0.6,WG[1]-0.05)]
P_,S_=dense(CL);dc,ic=cKDTree(P_).query(np.stack([GX.ravel(),GY.ravel()],1));dc=dc.reshape(GX.shape)
nx_,ny_=0.0,-1.0
side=((GY-np.interp(GX,[c[0] for c in CL],[c[1] for c in CL]))<0)          # do lado da colina (norte da linha)
zb_=float(hbs[int((GATE[1]+0.4-R.Y0)*R.GR),int((GATE[0]-R.X0)*R.GR)])
cliff=side*np.exp(-(dc/0.9)**2)*sstep(GATE[0]-1.6,GATE[0]-0.9,GX)*(1-sstep(WG[0]+0.8,WG[0]+1.4,GX))
hd=hd+cliff*np.maximum(0,zb_+0.095-hd)
# v12.67: o rio passa DIANTE dos portões ("diante das grandes portas de pedra corria um rio", O Hobbit, cap. 8) e a
# ponte o atravessa; antes o rio do mapa-base nascia em cima dos portões
RUP=[(GATE[0]-4.0,GATE[1]-1.6),(GATE[0]-2.4,GATE[1]+0.1),(GATE[0]-1.0,GATE[1]+0.55),(GATE[0]+0.4,GATE[1]+0.62),(GATE[0]+1.3,GATE[1]+0.85)]
Pr,Sr=dense(RUP);drv=cKDTree(Pr).query(np.stack([GX.ravel(),GY.ravel()],1))[0].reshape(GX.shape)
zr_=float(hbs[int((GATE[1]+1.2-R.Y0)*R.GR),int((GATE[0]+1.6-R.X0)*R.GR)])
hd=np.where(drv<0.5,np.minimum(hd,zr_-0.004+(hd-zr_)*sstep(0.18,0.5,drv)),hd)
R.set_height(hd);gz=R.gz
wup=np.clip(R.line_mask(RUP,0.3,1.0)*1.5,0,1);water=np.maximum(water,wup)
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
fl=C(50,72,42)*(1-np.clip(n1+0.5,0,1))+C(38,56,36)*np.clip(n1+0.5,0,1)
img+=(fl*0.6+R.base_tex(10)*1.0*0.4)*(1+n2*0.08)
img=R.paint(img,np.clip(sstep(1.0,2.4,R.slope),0,1),C(104,100,92),0.7)
img=R.paint(img,np.clip(cv2.dilate(water,np.ones((5,5),np.uint8))-water,0,1),C(70,84,56),0.4)
img=R.paint(img,water,C(40,58,62))                           # rio escuro e rápido
PATH=[(R.X0-1,GATE[1]+3.5),(612,GATE[1]+2.8),(618,GATE[1]+2.0),(624,GATE[1]+1.3),(GATE[0]-0.4,GATE[1]+1.15),(GATE[0],GATE[1]+1.05)]
img,roadm=R.road(img,PATH,0.07,C(120,116,90),C(60,58,46))
fin=R.light(img,amb=0.56)
R.save_tex(fin)
M=R.MOD;zg=gz(*GATE)
ST='#8e8a7e'
# a ponte sobre o rio e os grandes portões de pedra na encosta
M.append(['bridge',GATE[0],GATE[1]+1.05,GATE[0],GATE[1]+0.15,0.3,1,'#9a968a'])
zg=gz(GATE[0],GATE[1]+0.12)
M.append(['boxA',GATE[0],GATE[1]+0.0,0.62,0.05,zg-0.05,zg+1.45,0,'#8a8578',None])          # a face talhada em volta das portas (12.155)
M.append(['boxA',GATE[0],GATE[1]+0.03,0.42,0.03,zg-0.05,zg+1.05,0,'#141812',None])          # vão escuro das portas abertas
for s_ in (-1,1): M.append(['boxA',GATE[0]+s_*0.5,GATE[1]+0.06,0.07,0.07,zg-0.05,zg+1.2,0,'#6e6a62',None])   # ombreiras talhadas
M.append(['boxA',GATE[0],GATE[1]+0.06,0.6,0.07,zg+1.05,zg+1.28,0,'#6e6a62',None])          # verga
for s_ in (-1,1): M.append(['boxA',GATE[0]+s_*0.28,GATE[1]+0.2,0.04,0.22,zg-0.05,zg+1.0,s_*0.5,'#5e5a52',None])  # folhas de pedra abertas
# a comporta: arco baixo no paredão, com a grade levantada, por onde o riacho de baixo dos salões sai para o rio
zw_=gz(WG[0],WG[1]+0.1)
M.append(['boxA',WG[0],WG[1]+0.01,0.16,0.02,zw_-0.08,zw_+0.2,0.15,'#141614',None])
for q in range(5): M.append(['boxA',WG[0]-0.12+q*0.06,WG[1]+0.03,0.006,0.006,zw_+0.14,zw_+0.3,0.15,'#3a3630',None])
# lanternas na floresta e o salão do rei (clarabóias no alto da colina)
# o alçapão dos barris: a saída do riacho subterrâneo, rio abaixo
down=pts[np.argmin(np.hypot(pts[:,0]-(GATE[0]+2.2),pts[:,1]-(GATE[1]+0.9)))]
TRAP=(WG[0],WG[1]+0.25);zt=gz(*TRAP)
for k in range(7):
    q=pts[np.argmin(np.hypot(pts[:,0]-(TRAP[0]+0.5+k*0.45),pts[:,1]-(TRAP[1]+0.3+k*0.25)))]
    M.append(['cylA',float(q[0]),float(q[1]),gz(q[0],q[1])-0.01,gz(q[0],q[1])+0.045,0.03,0.03,7,'#9a7448'])
# a clareira das festas dos elfos, com fogueira
FEAST=(GATE[0]-5.0,GATE[1]+4.2);zf=gz(*FEAST)
M.append(['capA',FEAST[0],FEAST[1],zf+0.02,0,0.06,8,[1.0,0.6,0.2,1.0]])
for k in range(10):
    a=k/10*6.28;M.append(['cylA',FEAST[0]+math.cos(a)*0.3,FEAST[1]+math.sin(a)*0.3,zf,zf+0.1,0.02,0.02,5,'#6a5a40'])
# teias das aranhas mais ao sul
WEB=(GATE[0]-8.5,GATE[1]+9.0);zw=gz(*WEB)
for k in range(8):
    a=k*0.8;M.append(['boxA',WEB[0]+math.cos(a)*0.4,WEB[1]+math.sin(a)*0.4,0.35,0.003,zw+0.2,zw+0.9,a+1.2,[0.85,0.85,0.8,0.1],None])
for _ in range(34000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(water,x,y)>0.05 or R.at(roadm,x,y)>0.1: continue
    if math.hypot(x-GATE[0],y-GATE[1])<0.9 or math.hypot(x-FEAST[0],y-FEAST[1])<0.45: continue
    if R.rng.random()<0.12: R.tree(x,y,R.rng.uniform(0.75,1.2),1 if R.rng.random()<0.6 else 0,(C(34,56,34) if y>GATE[1]+5 else C(46,76,40))*R.rng.uniform(0.8,1.2))
# ===== v12.58: mais detalhe (O Hobbit, cap. 8 "Moscas e aranhas" e cap. 9 "Barris soltos") =====
rr=np.random.default_rng(23101)
# guardas élficos nos portões e lanternas ao longo da trilha até a ponte
for s_ in (-1,1):
    x,y=GATE[0]+s_*0.72,GATE[1]+0.3;z=gz(x,y)
    M.append(['cylA',x,y,z-0.02,z+0.11,0.018,0.014,6,'#4a6a3a']);M.append(['cylA',x+0.025*s_,y,z,z+0.17,0.003,0.003,3,'#c8c8c0'])
for (x,y) in PATH[2:5]:
    for dd in (0.25,0.6):
        px,py=x+dd,y-0.12;z=gz(px,py);M.append(['cylA',px,py,z,z+0.18,0.006,0.006,4,'#5a4a34']);M.append(['capA',px,py,z+0.19,0,0.022,6,[1.0,0.85,0.5,0.9]])
# a festa na clareira: "tochas presas nas árvores em volta" e os elfos sentados ao redor do fogo
for k in range(9):
    a=k/9*6.28+0.2;x,y=FEAST[0]+math.cos(a)*0.62,FEAST[1]+math.sin(a)*0.55;z=gz(x,y)
    M.append(['cylA',x,y,z,z+0.24,0.008,0.008,4,'#4a3a28']);M.append(['capA',x,y,z+0.25,0,0.03,6,[1.0,0.6,0.2,1.0]])
for k in range(12):
    a=k/12*6.28+0.1;x,y=FEAST[0]+math.cos(a)*0.4,FEAST[1]+math.sin(a)*0.36;z=gz(x,y)
    M.append(['cylA',x,y,z,z+0.07,0.016,0.012,5,['#6a8a4a','#8a9a6a','#5a7a5a'][k%3]])
# mais barris descendo o rio depois da fuga, e barris vazios junto do alçapão
for k in range(8):
    q=pts[np.argmin(np.hypot(pts[:,0]-(TRAP[0]+3.6+k*0.55),pts[:,1]-(TRAP[1]+2.0+k*0.3)))]
    M.append(['cylA',float(q[0]),float(q[1]),gz(q[0],q[1])-0.01,gz(q[0],q[1])+0.045,0.03,0.03,7,'#9a7448'])
for k in range(4):
    x,y=TRAP[0]-0.25+k*0.07,TRAP[1]-0.18;z=gz(x,y);M.append(['cylA',x,y,z,z+0.07,0.028,0.028,7,'#8a6438'])
R.TREES=[t for t in R.TREES if math.hypot(t[0]-FEAST[0],t[1]-FEAST[1])>0.75]
# o alto da colina dos salões fica de gramado ralo, com poucas faias, para a colina aparecer no meio da mata
R.TREES=[t for t in R.TREES if math.hypot(t[0]-HALL[0],t[1]-HALL[1]+0.2)>1.9 or rr.random()<0.12]
# no paredão e na frente dos portões não nascem árvores
R.TREES=[t for t in R.TREES if not (gz(t[0],t[1])>gz(GATE[0],GATE[1]+0.4)+1.5 and math.hypot(t[0]-GATE[0],t[1]-GATE[1])<1.2) and math.hypot(t[0]-GATE[0],t[1]-GATE[1]-0.3)>0.55 and math.hypot(t[0]-WG[0],t[1]-WG[1])>0.4]
R.TOPS=[[GATE[0],GATE[1],1.5,0.7]]
R.PL={'PortoesThranduil':GATE,'SalaoThranduil':HALL,'AlcapaoBarris':TRAP,'ClareiraElfos':FEAST,'TeiasAranhas':WEB,'RioFlorestaAlto':(float(down[0])+3.0,float(down[1])+1.6)}
R.save_json()
