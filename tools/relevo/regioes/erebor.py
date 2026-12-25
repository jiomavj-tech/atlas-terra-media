import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
from scipy.spatial import cKDTree
R=Region('erebor',650,98,690,138,PX=40,GR=6,seed=121,out='/tmp/claude-0/b4')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
PK=(669.4,115.6)                 # o pico
GATE=(669.6,125.4)               # Portão da Frente (sul)
DALE=(671.2,129.6)               # Valle
RAVEN=(666.0,129.6)              # Colina do Corvo
DOOR=(664.7,117.9)               # porta secreta (enseada alta do flanco oeste)
RIVER=[GATE,(669.8,126.6),(670.6,127.6),(672.0,128.2),(672.9,129.4),(672.6,130.8),(671.2,131.6),(669.8,132.2),(669.0,133.2),(668.6,134.4),(668.4,136.5)]
RP,RS=dense(RIVER);RT=cKDTree(RP)
def rinfo(X,Y):
    d,i=RT.query(np.stack([X.ravel(),Y.ravel()],1));return d.reshape(X.shape),RS[i].reshape(X.shape)
# ---------- relevo ----------
# A Montanha Solitária redesenhada (12.60): antes era um cone liso e muito íngreme por igual (o morro do mapa
# de fora, só ampliado), que de perto virava uma parede. Agora: um pico rochoso, um ombro largo e sete braços
# (esporões) que descem devagar para a planície, com vales entre eles. O Portão da Frente fica no fundo do vale
# do sul, entre os dois braços do sul, num paredão; a Colina do Corvo é a ponta do braço sudoeste; a porta
# secreta fica numa enseada alta do flanco oeste. Ravinas descem do alto pelos flancos.
hbs=cv2.GaussianBlur(R.hb,(0,0),3)
ang=np.arctan2(GY-PK[1],GX-PK[0]);r=np.hypot(GX-PK[0],GY-PK[1])
def adiff(a,b): return np.abs(((a-b+math.pi)%(2*math.pi))-math.pi)
def polar_noise(seed,X,Y,na=900,nr=160,sa=1.2,sr=9.0,warp=26.0):
    # ruído esticado na direção do raio (morro abaixo): vira sulcos e riscos que descem do pico, sem a régua de um pente
    g=np.random.default_rng(seed).standard_normal((nr,na)).astype(np.float32)
    g=cv2.GaussianBlur(np.hstack([g,g,g]),(0,0),sigmaX=sa,sigmaY=sr,borderType=cv2.BORDER_REFLECT)[:,na:2*na].copy();g/=g.std()+1e-6
    wq=np.random.default_rng(seed+1).standard_normal((9,9)).astype(np.float32)
    ww=cv2.resize(wq,(X.shape[1],X.shape[0]),interpolation=cv2.INTER_CUBIC)   # torce os sulcos: eles curvam e se juntam
    a_=((np.arctan2(Y-PK[1],X-PK[0])%(2*math.pi))/(2*math.pi)*na+warp*ww*na/900)%na;r_=np.clip(np.hypot(X-PK[0],Y-PK[1])/20*nr,0,nr-1)
    return cv2.remap(g,a_.astype(np.float32),r_.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
plain=np.clip(cv2.GaussianBlur(R.hb,(0,0),8*R.GR),0.2,0.29)
# perfil da crista: pico, ombro e braços
crest=np.where(r<2.5,0.60-0.04*r,np.where(r<6.5,0.50-0.022*(r-2.5),0.412-0.0125*(r-6.5)))
crest=np.maximum(crest,plain+0.02)
SPURS=[(15,11.5),(72,12.5),(104,14.6),(130,10.5),(185,12.0),(245,11.0),(300,12.0)]   # (direção em graus, comprimento)
wn=R.noise(6,3,31,True)
spur=np.zeros_like(r)
for a_,L in SPURS:
    curva=math.radians(a_)+0.12*np.sin(r*0.45+a_)+0.06*wn
    d_lat=r*adiff(ang,curva)
    w=0.9+0.11*r
    spur=np.maximum(spur,np.exp(-(d_lat/w)**1.4)*sstep(L+1.6,L-0.6,r))
mass=sstep(6.6,4.4,r+0.8*wn)
# o paredão do Portão: o maciço avança até o portão no vale do sul
face=sstep(9.7,8.9,r)*np.exp(-(adiff(ang,math.radians(89))/math.radians(9))**2)
# a enseada da porta secreta: um degrau alto no flanco oeste
DOOR=(664.7,117.9)
bay=np.exp(-((GX-DOOR[0])**2+(GY-DOOR[1])**2)/(2*0.5**2))
valley=plain+(0.37-plain)*np.exp(-(r/5.0)**2)+0.03*sstep(14,6,r)
body=np.maximum.reduce([mass,spur,face])
hm=valley+(np.maximum(crest,valley)-valley)*body
# a Colina do Corvo: o morro na ponta do braço sudoeste
# cristas e grotas secundárias, largas, que quebram os braços retos em um relevo de montanha de verdade
pb=polar_noise(51,GX,GY,na=900,nr=160,sa=11.0,sr=14.0)
hm+=0.016*pb*sstep(3,6,r)*sstep(14,9,r)
hm+=0.035*np.exp(-((GX-RAVEN[0])**2+(GY-RAVEN[1])**2)/(2*0.9**2))
# ravinas: sulcos que descem do alto, mais fundos onde a encosta é forte
gul=cv2.GaussianBlur((np.clip(1-np.abs(polar_noise(33,GX,GY,sa=4.0)),0,1)**2.2).astype(np.float32),(0,0),0.8)
steep=np.clip(np.hypot(*np.gradient(hm,1/R.GR))*62.1/1.2,0,1)
hm-=0.014*gul*steep*sstep(12,3,r)
nz=R.noise(14,4,35,True);rid=(1-np.abs(R.noise(22,4,37,True)))**2
hm+=(0.006*nz+0.008*rid)*sstep(0.28,0.42,hm)
hm-=0.03*bay*sstep(0.36,0.42,hm)
# longe da Montanha volta o relevo de antes (a Desolação e o vale de Valle)
far=sstep(16,19.5,r)
hd=hm*(1-far)+hbs*far
dr,sr=rinfo(GX,GY)
fl=0.27-0.08*sstep(0,11,sr)
wf=0.32+0.7*sstep(1,5,sr)
fl=cv2.GaussianBlur(fl.astype(np.float32),(0,0),3);wf=cv2.GaussianBlur(wf.astype(np.float32),(0,0),3)
pr=fl+(hd-fl)*sstep(wf,wf+1.4,dr)
hd=np.where(dr<wf+1.4,np.minimum(hd,pr),hd)
hd=hd-0.005*sstep(0.2,0.0,dr)
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
DR,SR=rinfo(UX,UY)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
# a Desolação de Smaug: terra queimada, clareando para longe da Montanha
des=C(120,108,86)*(1-np.clip(n1+0.5,0,1))+C(98,90,74)*np.clip(n1+0.5,0,1)
img+=(des*0.65+R.base_tex(10)*1.1*0.35)*(1+n2*0.08)
# a rocha da Montanha: granito cinza-pardo, com riscos que descem do alto (ravinas), camadas finas nos
# paredões, cascalho claro no pé das encostas e neve só no alto e dentro das ravinas
rk=np.clip(sstep(0.8,2.0,R.slope)+sstep(0.40,0.47,R.HT),0,1)
st_=polar_noise(41,UX,UY,na=900,nr=420,sa=2.5,sr=12.0)*sstep(15,12,np.hypot(UX-PK[0],UY-PK[1]))
rT=np.hypot(UX-PK[0],UY-PK[1])
gt=cv2.GaussianBlur((np.clip(1-np.abs(polar_noise(33,UX,UY,sa=4.0)),0,1)**2.2).astype(np.float32),(0,0),5)*sstep(1.5,3.5,rT)*sstep(14,11,rT)
mo=R.noise(30,4,43)[...,None]
rock=C(118,110,100)*(1-np.clip(mo+0.5,0,1))+C(92,86,80)*np.clip(mo+0.5,0,1)
rock=rock*(1+0.07*(st_*sstep(1.5,4.5,np.hypot(UX-PK[0],UY-PK[1])))[...,None]+0.05*R.noise(260,3,44)[...,None])
sw=R.noise(60,3,45)
strata=sstep(0.86,1.0,np.sin(R.HT*62.1*1.1+sw*1.4))*sstep(1.5,2.6,R.slope)
rock=rock*(1+0.09*strata[...,None])*(1-0.22*gt[...,None]*sstep(0.6,1.4,R.slope)[...,None])
scree=sstep(0.45,0.9,R.slope)*(1-sstep(1.3,2.0,R.slope))*sstep(0.27,0.33,R.HT)
img=R.paint(img,scree,C(142,132,116)*(1+R.noise(320,2,46)[...,None]*0.18),0.75)
img=R.paint(img,rk,rock,0.95)
snow=np.clip(sstep(0.555,0.585,R.HT+0.02*R.noise(50,3,9))+gt*sstep(0.50,0.56,R.HT),0,1)
img=R.paint(img,snow,C(232,236,242)*(1+0.04*st_[...,None]),0.92)
# vale de Valle: verde e cultivado de novo
dd=np.hypot(UX-DALE[0],UY-DALE[1])
img=R.paint(img,(1-sstep(1.2,2.6,dd))*(1-rk),C(112,140,66),0.7)
water=np.clip((0.09+0.03*sstep(2,8,SR)-DR)/0.03+0.5,0,1)
lake=R.base_water()
water=np.maximum(water,lake)
img=R.paint(img,np.clip(cv2.dilate(water,np.ones((5,5),np.uint8))-water,0,1),C(90,96,72),0.4)
img=R.paint(img,water,C(62,98,124))
ROAD=[(GATE[0],GATE[1]+0.15),(669.9,126.9),(670.4,128.2),(DALE[0]-0.3,DALE[1]-0.5),(670.4,131.2),(669.4,132.6),(667.6,133.4),(662.0,134.0),(656.0,136.0)]
img,roadm=R.road(img,ROAD,0.12,C(170,158,130),C(96,88,70))
PATHR=[(669.3,126.8),(668.0,127.8),(667.0,128.8),RAVEN]
img,_=R.road(img,PATHR,0.06,C(150,140,118),C(96,88,70))
PATHD=[(665.0,129.4),(663.4,126.0),(662.5,122.6),(662.9,120.0),(663.9,118.6),DOOR]
img,_=R.road(img,PATHD,0.05,C(150,140,118),C(96,88,70))
fin=R.light(img)
R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;zg=gz(GATE[0],GATE[1]+0.2)
STONE='#8e8a86';GOLD=[1.0,0.78,0.3,0.7]
# o Portão da Frente (O Hobbit, cap. 11 e 13): uma porta escura e alta, em arco, aberta no paredão do fundo do
# vale do sul, de onde sai o Rio Corrente; em volta, pilares e ameias de pedra lavrada. Na frente, o muro de
# pedra que Thorin e os anões ergueram atravessando a entrada quando souberam que vinha um exército (cap. 15),
# deixando só uma passagem estreita.
M.append(['boxA',GATE[0],GATE[1]-0.04,0.52,0.07,zg-0.15,zg+1.75,0,'#7a7672','#6a6662'])        # a face lavrada no paredão
M.append(['boxA',GATE[0],GATE[1]+0.04,0.2,0.02,zg,zg+0.98,0,'#0b0a0b',None])                   # a porta escura
M.append(['discA',GATE[0],GATE[1]+0.065,zg+0.98,0,1,0.2,'#0b0a0b'])                             # o arco
M.append(['discA',GATE[0],GATE[1]+0.07,zg+0.45,0,1,0.06,GOLD])                                 # um brilho de ouro lá dentro
for s_ in (-1,1):
    M.append(['boxA',GATE[0]+s_*0.36,GATE[1]+0.07,0.06,0.06,zg-0.05,zg+1.3,0,STONE,STONE])     # pilares
    M.append(['cylA',GATE[0]+s_*0.36,GATE[1]+0.07,zg+1.3,zg+1.46,0.06,0.03,6,STONE])
for k in range(11): M.append(['boxA',GATE[0]-0.5+k*0.1,GATE[1]-0.04,0.03,0.07,zg+1.75,zg+1.84,0,'#7a7672',None])   # ameias
# o muro dos anões atravessando a entrada
for s_ in (-1,1): M.append(['boxA',GATE[0]+s_*0.17,GATE[1]+0.2,0.13,0.05,zg-0.05,zg+0.36,0,'#857e74','#8e877c'])
M.append(['boxA',GATE[0],GATE[1]+0.2,0.04,0.05,zg+0.12,zg+0.36,0,'#857e74','#8e877c'])
# Valle: a cidade reconstruída, com muralha, torres e telhados coloridos
zd=gz(*DALE)
ROOFS=['#a8482e','#b86a2e','#8a3a2a','#c08a3a','#4a6a8a'];WALLS=['#e2d6ba','#d6c8a6','#eadfc8']
HP=[]
for q in range(3000):
    a=R.rng.uniform(0,6.28);rr=math.sqrt(R.rng.uniform(0,1))*0.7;x,y=DALE[0]+math.cos(a)*rr,DALE[1]+math.sin(a)*rr*0.85
    if any(math.hypot(x-px,y-py)<0.14 for px,py in HP) or R.at(water,x,y)>0.1: continue
    HP.append((x,y))
    if len(HP)>75: break
    M.append(['house',round(x,3),round(y,3),0.15,0.11,round(R.rng.uniform(0,3.1),2),WALLS[R.rng.integers(3)],ROOFS[R.rng.integers(5)],round(R.rng.uniform(0.16,0.28),3)])
M.append(['cyl',DALE[0],DALE[1],-0.05,0.75,0.06,0.05,8,'#e2d6ba']);M.append(['cyl',DALE[0],DALE[1],0.75,0.98,0.075,0.0,8,'#a8482e'])   # torre dos sinos
wallp=[[round(DALE[0]+math.cos(a)*0.85,3),round(DALE[1]+math.sin(a)*0.74,3)] for a in np.linspace(0.5,2*math.pi-0.5+0.5,48) if R.at(water,DALE[0]+math.cos(a)*0.85,DALE[1]+math.sin(a)*0.74)<0.1]
if len(wallp)>3: M.append(['wall',wallp,0.2,'#b8ae98',0.06])
# Colina do Corvo: o antigo posto de guarda
zr=gz(*RAVEN)
M.append(['boxA',RAVEN[0],RAVEN[1],0.12,0.1,zr-0.2,zr+0.3,0.3,STONE,'#7a7672']);M.append(['cylA',RAVEN[0]+0.12,RAVEN[1]-0.05,zr-0.1,zr+0.55,0.05,0.04,6,STONE])
# a porta secreta: o degrau na rocha e o brilho da fechadura no Dia de Durin
zs=gz(*DOOR)
M.append(['boxA',DOOR[0]+0.06,DOOR[1],0.01,0.07,zs,zs+0.28,0,'#6a6662',None])
M.append(['discA',DOOR[0]+0.045,DOOR[1],zs+0.14,-1,0,0.012,[1.0,0.9,0.5,1.0]])
M.append(['stone',DOOR[0]-0.12,DOOR[1]+0.1])
# árvores queimadas na Desolação; verdes no vale de Valle
for _ in range(9000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(water,x,y)>0.05 or R.at(roadm,x,y)>0.05 or R.at(rk,x,y)>0.4 or any(math.hypot(x-px,y-py)<0.2 for px,py in HP): continue
    d_=math.hypot(x-DALE[0],y-DALE[1])
    if d_<2.4 and R.rng.random()<0.05: R.tree(x,y,R.rng.uniform(0.4,0.6),1,C(76,116,50)*R.rng.uniform(0.85,1.1))
    elif R.rng.random()<0.008: M.append(['cyl',x,y,-0.03,R.rng.uniform(0.2,0.4),0.022,0.006,4,'#3a302a'])
R.TOPS=[[GATE[0],GATE[1],1.5,0.4],[DALE[0],DALE[1],1.1,0.3]]
R.PL={'PortaoErebor':GATE,'ValleCidade':DALE,'ColinaCorvo':RAVEN,'PortaSecreta':DOOR,'RioCorrente':(669.3,132.8),'DesolacaoSmaug':(658.5,131.0),'CampoCincoExercitos':(670.5,127.4),'PicoErebor':PK}
R.save_json()
