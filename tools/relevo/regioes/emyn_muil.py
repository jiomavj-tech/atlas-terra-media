import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# Emyn Muil e Sarn Gebir (A Sociedade do Anel, livro II, cap. 9, "O Grande Rio"; As Duas Torres, livro IV,
# cap. 1, "A domesticação de Sméagol"): o Anduin desce do norte entre margens altas e corre pelas corredeiras de
# Sarn Gebir, cheias de pedras pontudas; a Sociedade desembarcou acima delas e levou os barcos por uma trilha na
# margem oeste. A leste do rio, as colinas de Emyn Muil: um nó de cristas de rocha, ravinas e paredões, onde
# Frodo e Sam se perderam; na borda leste, o penhasco que eles desceram com a corda élfica e onde pegaram Gollum.
R=Region('emynmuil',528,426,588,462,PX=32,GR=5,seed=291,out='/tmp/claude-0/b7')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
water=R.base_water(0.5,0.1);wg=R.base_water_grid()
def river_x(y):
    row=water[min(R.TH-1,max(0,R.tp(0,y)[1]))];c=np.where(row>0.5)[0];return R.X0+c.mean()/R.PX if len(c) else 538.0
SG0,SG1=443.0,457.0                     # trecho das corredeiras
SG=(river_x(450),450.0)
LANDING=(river_x(441.5)-2.0,441.5)      # onde os barcos foram tirados da água (margem oeste)
PORT=[LANDING,(533.0,444.2),(533.4,447.6),(534.0,451.0),(534.8,454.2),(river_x(458)-1.6,458.0)]
CLIFF_X=577.5                           # a borda leste de Emyn Muil, o penhasco da corda
ROPE=(CLIFF_X+0.15,452.6)
GOLLUM=(CLIFF_X+0.5,449.4)
# ---------- relevo ----------
hbs=cv2.GaussianBlur(R.hb,(0,0),3)
def aniso(seed,ang,sl,sw,grid=True):
    # ruído alongado numa direção (as cristas de Emyn Muil correm de noroeste para sudeste)
    X,Y=(GX,GY) if grid else (UX,UY)
    u=(X-R.X0)*math.cos(ang)+(Y-R.Y0)*math.sin(ang);v=-(X-R.X0)*math.sin(ang)+(Y-R.Y0)*math.cos(ang)
    g=np.random.default_rng(seed).standard_normal((400,400)).astype(np.float32)
    g=cv2.GaussianBlur(g,(0,0),sigmaX=sl,sigmaY=sw);g/=g.std()+1e-6
    return cv2.remap(g,((u+60)*3).astype(np.float32),((v+60)*3).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
A=math.radians(55)
cw=7.0*R.noise(3,2,4,True)+1.2*R.noise(14,3,41,True)          # a borda leste ondula
ce=CLIFF_X+cw
hills=sstep(0.17,0.235,hbs+0.025*R.noise(5,3,3,True))*sstep(ce+0.2,ce-0.8,GX)*sstep(543,547,GX)
ridge=np.clip(1-np.abs(aniso(5,A,16,5.0)),0,1)**1.5
ridge2=np.clip(1-np.abs(aniso(6,A+0.5,10,3.2)),0,1)**2.0
ravine=cv2.GaussianBlur(np.clip(1-np.abs(aniso(7,A-0.15,20,3.0)),0,1)**2.5,(0,0),1.0)
plateau=0.30+0.03*R.noise(4,3,8,True)
hm=plateau+0.036*ridge+0.018*ridge2-0.045*ravine
# paredões: o planalto quebra em degraus
low=hbs*0.92
hd=low+(hm-low)*hills
# a leste do penhasco o chão cai para as terras baixas que levam aos Pântanos
hd=np.where(GX>ce,np.minimum(hd,0.2+0.02*R.noise(10,3,9,True)),hd)
# margens altas e corredeiras: o rio aperta entre barrancos de pedra em Sarn Gebir
dx=np.abs(GX-np.array([[river_x(y)] for y in GY[:,0]]))
bank=sstep(SG0-3,SG0,GY)*sstep(SG1+3,SG1,GY)*np.exp(-((dx-3.0)/1.4)**2)
hd=hd+0.05*bank
riv=cv2.GaussianBlur((wg>0.45).astype(np.float32),(0,0),0.6)
hd=hd-0.012*riv
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(36,4,15)[...,None];n2=R.noise(220,3,16)[...,None]
brown=C(132,118,86)*(1-np.clip(n1+0.5,0,1))+C(112,102,76)*np.clip(n1+0.5,0,1)
img+=(brown*0.6+R.base_tex(8)*1.1*0.4)*(1+n2*0.08)
hT=cv2.resize(hills.astype(np.float32),(R.TW,R.TH),interpolation=cv2.INTER_LINEAR)
rk=np.clip(sstep(0.7,1.8,R.slope),0,1)
rockc=C(124,118,108)*(1+R.noise(160,4,17)[...,None]*0.16)
strata=sstep(0.88,1.0,np.sin(R.HT*62.1*0.9+R.noise(40,3,18)*1.5))*sstep(1.8,2.8,R.slope)
img=R.paint(img,rk,rockc*(1+0.07*strata[...,None]),0.92)
# fundos de ravina: cascalho e capim seco; cristas: rocha nua
scree=sstep(0.3,0.7,R.slope)*(1-rk)*hT
img=R.paint(img,scree,C(150,138,112)*(1+R.noise(300,2,19)[...,None]*0.15),0.55)
# a margem do rio: pedra molhada
img=R.paint(img,np.clip(cv2.dilate(water,np.ones((7,7),np.uint8))-water,0,1),C(96,92,80),0.5)
wc=C(66,96,112)*(1+R.noise(120,3,20)[...,None]*0.05)
img=R.paint(img,water,wc)
# a espuma das corredeiras: riscos brancos ao longo do rio, mais fortes no meio de Sarn Gebir
fo=np.clip(1-np.abs(aniso(21,math.radians(72),10,1.6,grid=False)),0,1)**3*np.clip(0.6+R.noise(30,3,22),0,1)
foam=water*sstep(SG0-1,SG0+1.5,UY)*sstep(SG1+1,SG1-1.5,UY)*np.clip(0.35+fo,0,1)
img=R.paint(img,foam,C(232,236,234),0.85)
img,pm=R.road(img,PORT,0.09,C(160,146,116),C(104,94,72))
fin=R.light(img)
R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(2910)
RC='#7c776e'
# as pedras pontudas de Sarn Gebir ("espinhos de pedra"), espalhadas pelas corredeiras
n_=0
for _ in range(4000):
    y=rr.uniform(SG0,SG1);x=river_x(y)+rr.uniform(-1.6,1.6)
    if R.at(water,x,y)<0.6: continue
    z=gz(x,y);h=rr.uniform(0.08,0.3)
    M.append(['cylA',round(x,3),round(y,3),z-0.05,z+h,rr.uniform(0.04,0.09),0.004,5,RC]);n_+=1
    if n_>=70: break
# o desembarque na margem oeste e os três barcos élficos carregados pela trilha
for k in range(2): M.append(['boat',LANDING[0]+0.5,LANDING[1]-0.2+k*0.28,1.4,'#f0eee4','#d8d8d0'])
for k,(x,y) in enumerate([(533.3,446.0),(533.9,449.8)]):
    z=gz(x,y);M.append(['boat',x,y,1.45,'#f0eee4','#d8d8d0'])
# o penhasco da corda: a corda élfica cinza pendurada e o lugar onde Gollum foi pego, ao pé da rocha
zt=gz(CLIFF_X-0.3,ROPE[1]);zb=gz(CLIFF_X+0.7,ROPE[1])
M.append(['boxA',ROPE[0],ROPE[1],0.008,0.008,zb,zt,0,'#c8c4b8',None])
for k,(dx,dy,c) in enumerate([(0.35,-0.05,'#5a6a4a'),(0.45,0.12,'#6a5a40')]):
    x,y=ROPE[0]+dx,ROPE[1]+dy;z=gz(x,y)
    M.append(['cylA',x,y,z,z+0.09,0.025,0.02,6,c]);M.append(['capA',x,y,z+0.09,0.022,'#e0c8a8'])
zg=gz(*GOLLUM);M.append(['blobA',GOLLUM[0],GOLLUM[1],zg,[[0.03,0],[0.02,0.03],[0,0.04]],6,'#8a8070'])
# pedras soltas e blocos caídos no pé dos paredões
for _ in range(9000):
    x,y=R.rng.uniform(R.X0+2,R.X1-2),R.rng.uniform(R.Y0+2,R.Y1-2)
    if R.at(water,x,y)>0.05 or R.at(pm,x,y)>0.05: continue
    s_=R.at(R.slope,x,y)
    if 0.35<s_<0.9 and R.at(hT,x,y)>0.5 and R.rng.random()<0.03:
        z=gz(x,y);M.append(['blobA',round(x,3),round(y,3),z-0.03,[[0.08,0],[0.07,0.05],[0,0.08]],6,RC])
# árvores raras: só na margem oeste do rio, abaixo de Sarn Gebir e nos fundos das ravinas
for _ in range(20000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(water,x,y)>0.05 or R.at(pm,x,y)>0.1: continue
    if x<river_x(y)-1.2 and R.rng.random()<0.012: R.tree(x,y,R.rng.uniform(0.5,0.8),1,C(74,96,52)*R.rng.uniform(0.85,1.1))
    elif R.at(hT,x,y)>0.5 and R.at(R.slope,x,y)<0.25 and R.rng.random()<0.004: R.tree(x,y,R.rng.uniform(0.35,0.55),0,C(70,82,54)*R.rng.uniform(0.85,1.1))
R.TOPS=[[SG[0],SG[1],1.2,0.3],[ROPE[0],ROPE[1],0.8,0.3]]
R.PL={'SarnGebirCorredeiras':SG,'DesembarqueSarn':LANDING,'TrilhaBarcos':PORT[2],'PenhascoCorda':ROPE,'GollumCapturado':GOLLUM,'LabirintoEmynMuil':(562.0,444.0)}
R.save_json()
