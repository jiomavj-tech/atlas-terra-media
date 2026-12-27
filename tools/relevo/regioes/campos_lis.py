import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# Os Campos de Lis (A Sociedade do Anel, livro I, cap. 2, "A sombra do passado"; livro II, cap. 2, "O Conselho
# de Elrond"): brejos de lírios-amarelos e juncos onde o rio de Lis, vindo das Montanhas Sombrias, entra no Anduin.
# Ali Isildur, atacado por orcs, tentou fugir pelo rio; o Anel escorregou do dedo dele na água e as flechas o
# mataram. Muito tempo depois, Déagol, pescando de barco com Sméagol, caiu na água e achou o Anel no fundo.
R=Region('lis',478,278,512,306,PX=40,GR=5,seed=301,out='/tmp/claude-0/b7')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
water=R.base_water(0.5,0.1);wg=R.base_water_grid()
def river_x(y):
    row=water[min(R.TH-1,max(0,R.tp(0,y)[1]))];c=np.where(row>0.5)[0];return R.X0+c.min()/R.PX if len(c) else 498.0
CONF=(river_x(292.6),292.6)             # onde o Lis entra no Anduin (margem oeste)
LIS0=[(R.X0-1,289.2),(481.5,289.6),(484.2,288.6),(487.0,289.8),(489.6,291.2),(492.0,290.6),(494.2,291.8),(496.2,292.4),(CONF[0]+0.4,CONF[1])]
# o Lis serpenteia: curvas pequenas em cima do traçado
_p,_s=dense(LIS0,0.25);_t=np.gradient(_p,axis=0);_n=np.stack([-_t[:,1],_t[:,0]],1);_n/=np.linalg.norm(_n,axis=1,keepdims=True)+1e-9
LIS=[tuple(p) for p in (_p+_n*(0.35*np.sin(_s*1.7)+0.18*np.sin(_s*3.9+1.0))[:,None]*np.clip(_s[:,None]/3,0,1)*np.clip((_s[-1]-_s[:,None])/2,0,1))]
ISILDUR=(river_x(295.6)+0.9,295.6)      # no Anduin, perto da margem oeste
DEAGOL=(river_x(290.2)+1.4,290.2)       # o barquinho de pesca de Déagol e Sméagol
LP,LS=dense(LIS)
from scipy.spatial import cKDTree
LT=cKDTree(LP)
def linfo(X,Y):
    d,i=LT.query(np.stack([X.ravel(),Y.ravel()],1));return d.reshape(X.shape),LS[i].reshape(X.shape)
# ---------- relevo ----------
hbs=cv2.GaussianBlur(R.hb,(0,0),3);nz=R.noise(8,4,3,True)
dl,sl=linfo(GX,GY)
marsh=np.clip(np.exp(-((GX-494.0)**2/(2*5.5**2)+(GY-292.5)**2/(2*4.6**2)))*1.3+0.25*R.noise(5,3,12,True)-0.1,0,1)
low=float(np.percentile(hbs[wg>0.5],50)) if (wg>0.5).any() else float(hbs.min())
hd=hbs+0.006*nz
hd=hd+(low+0.006-hd)*marsh*0.85                        # o brejo: chão baixo e chato
w_l=0.10+0.06*sstep(0,20,sl)
hd=np.where(dl<w_l+1.6,np.minimum(hd,low-0.003+(hd-low)*sstep(w_l,w_l+1.6,dl)),hd)
riv=cv2.GaussianBlur((wg>0.45).astype(np.float32),(0,0),0.6)
hd=hd-0.01*riv
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(220,3,6)[...,None]
gr=C(104,130,70)*(1-np.clip(n1+0.5,0,1))+C(86,112,60)*np.clip(n1+0.5,0,1)
img+=(gr*0.55+R.base_tex(8)*1.1*0.45)*(1+n2*0.08)
DL,SL=linfo(UX,UY)
mT=cv2.resize(marsh.astype(np.float32),(R.TW,R.TH),interpolation=cv2.INTER_LINEAR)
# o brejo: capim alto verde-amarelado, poças escuras, e os lírios amarelos que dão nome ao lugar
img=R.paint(img,mT,C(116,128,74)*(1+R.noise(300,3,7)[...,None]*0.12),0.6)
pools=np.clip((R.noise(40,3,8)-0.32)/0.06,0,1)*sstep(0.45,0.8,mT)
lis_w=np.clip((0.08+0.05*sstep(0,20,SL)-DL)/0.025+0.5,0,1)
wat=np.maximum(water,np.maximum(lis_w,pools))
img=R.paint(img,np.clip(cv2.dilate(wat,np.ones((5,5),np.uint8))-wat,0,1),C(84,96,60),0.5)
img=R.paint(img,wat,C(64,96,100)*(1+R.noise(120,3,9)[...,None]*0.05))
# manchas grandes de lírios amarelos, bem mais visíveis de longe (12.166)
fl=((R.noise(900,1,10)>1.1).astype(np.float32)*0.7+0.3)*sstep(0.4,0.7,R.noise(70,3,12))*sstep(0.25,0.6,mT)*(1-wat)
img=R.paint(img,np.clip(cv2.GaussianBlur(fl,(0,0),0.8)*1.0,0,0.6),C(236,198,44),1.0)
reed=np.clip(1-np.abs(R.noise(500,2,11)*3),0,1)**6*sstep(0.3,0.7,mT)*(1-wat)
img=R.paint(img,reed,C(150,146,92),0.5)
fin=R.light(img)
R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(3010)
# touceiras de juncos e lírios pelas margens do brejo
n_=0
for _ in range(20000):
    x,y=rr.uniform(R.X0+2,R.X1-2),rr.uniform(R.Y0+2,R.Y1-2)
    m_=R.at(mT,x,y);w_=R.at(wat,x,y)
    if m_<0.4 or w_>0.3 or rr.random()>0.12: continue
    z=gz(x,y)
    if rr.random()<0.55: M.append(['cylA',round(x,3),round(y,3),z-0.01,z+rr.uniform(0.08,0.16),0.04,0.014,5,'#7e8a48'])
    else: M.append(['capA',round(x,3),round(y,3),z+0.02,0.035,'#e8c42e'])
    n_+=1
    if n_>=520: break
# o barquinho de Déagol e Sméagol, pescando no Anduin
M.append(['boat',DEAGOL[0],DEAGOL[1],1.5,'#8a6a46','#6a4e34'])
zb=gz(*DEAGOL)
for dy,c in ((-0.08,'#6a5a3a'),(0.1,'#5a4e36')):
    M.append(['cylA',DEAGOL[0],DEAGOL[1]+dy,zb+0.03,zb+0.1,0.02,0.016,6,c]);M.append(['capA',DEAGOL[0],DEAGOL[1]+dy,zb+0.1,0.018,'#c8a888'])
M.append(['boxA',DEAGOL[0]+0.12,DEAGOL[1]-0.08,0.003,0.003,zb+0.08,zb+0.3,0,'#4a3a2a',None])     # a vara de pesca
# onde Isildur caiu: um brilho de ouro debaixo da água
zi=gz(*ISILDUR)
M.append(['discA',ISILDUR[0],ISILDUR[1],zi+0.004,0,0,0.05,[1.0,0.84,0.3,0.9]]);M.append(['discA',ISILDUR[0],ISILDUR[1],zi+0.003,0,0,0.11,[1.0,0.84,0.3,0.25]])
# salgueiros e amieiros nas margens mais secas
for _ in range(20000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(wat,x,y)>0.05: continue
    m_=R.at(mT,x,y)
    if m_<0.25 and R.rng.random()<0.02: R.tree(x,y,R.rng.uniform(0.5,0.85),1,C(70,104,54)*R.rng.uniform(0.85,1.1))
    elif 0.25<m_<0.5 and R.rng.random()<0.01: R.tree(x,y,R.rng.uniform(0.4,0.6),1,C(96,124,66)*R.rng.uniform(0.85,1.1))
R.TOPS=[[CONF[0],CONF[1],1.0,0.3]]
R.PL={'FozLis':CONF,'IsildurCaiu':ISILDUR,'DeagolAchou':DEAGOL,'LiriosLis':(493.0,294.4),'RioLis':(484.2,288.6)}
R.save_json()
