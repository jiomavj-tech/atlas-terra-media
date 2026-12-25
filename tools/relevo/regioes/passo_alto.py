import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# O Passo Alto (O Hobbit, cap. 4 a 6):
# a trilha sobe de Valfenda até a sela entre os picos; numa tempestade, com os gigantes de pedra atirando rochas uns
# nos outros, Thorin e companhia se abrigam numa caverna e os gobelins os levam pela fenda do fundo para os túneis.
# Bilbo sai pela porta dos fundos, mais abaixo do lado leste; a companhia desce uma encosta de pedras soltas até o
# pinhal e cai na clareira onde os wargs se reúnem; sobem nas árvores, os gobelins põem fogo e as águias os salvam.
R=Region('passo',447,214,483,250,PX=40,GR=5,seed=331,out='/tmp/claude-0/b10')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
PATH=[(445.0,232.8),(448.0,232.4),(450.0,231.9),(452.2,231.4),(454.5,231.5),(456.5,232.2),(458.5,233.4),(460.5,234.6),
      (463.0,235.8),(466.0,237.2),(469.5,238.4),(473.0,239.6),(477.0,240.6),(483.0,241.6)]
CAVE=(452.7,230.55)                 # a caverna da tempestade, no paredão norte da trilha
BACK=(460.3,228.7)                  # a porta dos fundos dos gobelins, no flanco leste
SCREE=[(461.0,229.0),(462.4,229.6),(463.8,230.2),(465.0,230.6)]
GLADE=(468.3,230.7)                 # a clareira dos wargs, no pinhal
GIANT=(450.2,226.4)                 # a ravina dos gigantes de pedra, ao norte do passo
# ---------- relevo ----------
from scipy.spatial import cKDTree
hbs=cv2.GaussianBlur(R.hb,(0,0),3)
nz=R.noise(8,5,3,True);nzf=R.noise(30,3,33,True);rid=(1-np.abs(R.noise(14,4,9,True)))**2
hd=hbs+0.015*nz+0.022*rid*sstep(0.5,0.7,hbs)
def dist(path):
    P,S=dense(path);T=cKDTree(P);d,i=T.query(np.stack([GX.ravel(),GY.ravel()],1));return d.reshape(GX.shape)
# a sela do passo: a crista baixa um pouco onde a trilha cruza, e a trilha vira um caminho em plataforma
dp=dist(PATH)
hs=cv2.GaussianBlur(hd,(0,0),2.5)
hd=np.where(dp<1.6,hd+(hs-hd)*(1-sstep(0.25,1.6,dp))*0.85,hd)
# paredão da caverna, ao norte da trilha
cl=sstep(CAVE[1]+0.1,CAVE[1]-0.25,GY)*np.exp(-((GX-CAVE[0])/0.9)**2)*np.exp(-((GY-CAVE[1]+0.4)/0.8)**2)
zc0=float(hd[int((CAVE[1]+0.3-R.Y0)*5),int((CAVE[0]-R.X0)*5)])
hd=hd+cl*np.maximum(0,zc0+0.014-hd)
# paredão da porta dos fundos, voltado para o leste
cb=sstep(BACK[0]+0.1,BACK[0]-0.3,GX)*np.exp(-((GY-BACK[1])/0.8)**2)*np.exp(-((GX-BACK[0]+0.4)/0.7)**2)
zb0=float(hd[int((BACK[1]-R.Y0)*5),int((BACK[0]+0.4-R.X0)*5)])
hd=hd+cb*np.maximum(0,zb0+0.01-hd)
# ravina dos gigantes
hd=hd-0.05*np.exp(-(((GX-GIANT[0])/2.6)**2+((GY-GIANT[1])/0.7)**2))
# a clareira: chão mais plano
hd=hd+(cv2.GaussianBlur(hd,(0,0),4)-hd)*np.exp(-((GX-GLADE[0])**2+(GY-GLADE[1])**2)/(2*0.9**2))
hd=R.soften(hd,0.7,6)
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
grass=C(120,134,80)*(1-np.clip(n1+0.5,0,1))+C(98,114,66)*np.clip(n1+0.5,0,1)
img+=(grass*0.5+R.base_tex(10)*1.1*0.5)*(1+n2*0.08)
alp=sstep(0.42,0.55,R.HT);img=R.paint(img,alp,C(146,140,108)*(1+R.noise(60,3,17)[...,None]*0.1),0.5)
rk=np.clip(sstep(0.9,3.2,R.slope)+sstep(0.6,0.7,R.HT),0,1)
img=R.paint(img,rk,C(130,126,120)*(1+R.noise(80,4,8)[...,None]*0.14),0.92)
snow=sstep(0.76,0.84,R.HT+0.03*R.noise(50,3,9));img=R.paint(img,snow,C(232,236,242))
def fan(pts,w0,w1):
    P=np.array(pts,np.float32);L=[];Rr=[]
    for i,(x,y) in enumerate(P):
        a=P[min(i+1,len(P)-1)]-P[max(i-1,0)];a=a/np.linalg.norm(a);n=np.array([-a[1],a[0]]);w=w0+(w1-w0)*i/(len(P)-1)
        L.append(R.tp(*(P[i]+n*w)));Rr.append(R.tp(*(P[i]-n*w)))
    m=np.zeros((R.TH,R.TW),np.float32);cv2.fillPoly(m,[np.array(L+Rr[::-1],np.int32)],1.0)
    return m
scree=fan(SCREE,0.15,0.75);scree=cv2.GaussianBlur(scree,(0,0),0.35*R.PX)
scree=np.clip((scree+0.35*R.noise(60,3,23))*1.6-0.4,0,1)
img=R.paint(img,scree,C(140,136,128)*(1+R.noise(300,2,21)[...,None]*0.22),0.7)
gm=1-sstep(0.55,1.0,np.hypot(UX-GLADE[0],UY-GLADE[1]))
img=R.paint(img,gm,C(108,112,70),0.7)
burn=(1-sstep(0.7,1.25,np.hypot((UX-GLADE[0])/1.1,(UY-GLADE[1])/0.95)))*sstep(0.45,0.7,np.hypot(UX-GLADE[0],UY-GLADE[1]))
img=R.paint(img,burn,C(46,40,34),0.55)
img=R.paint(img,np.clip(R.line_mask([(GIANT[0]-2.2,GIANT[1]+0.1),(GIANT[0],GIANT[1]),(GIANT[0]+2.2,GIANT[1]-0.1)],0.35,1.0)*1.2,0,1),C(124,120,112),0.6)
img,pm=R.road(img,PATH,0.07,C(150,140,118),C(98,90,74))
BPATH=[(BACK[0]+0.15,BACK[1]),(460.9,229.0)]
img,_=R.road(img,BPATH,0.04,C(120,112,96),C(88,80,66))
fin=R.light(img,amb=0.74,dif=0.5)
R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(3310)
# a caverna: boca escura no paredão, com a rocha por cima, e os pôneis presos lá dentro na entrada
zc=gz(CAVE[0],CAVE[1]+0.25)
M.append(['blobA',CAVE[0],CAVE[1]-0.3,zc-0.05,[[0.6,0],[0.55,0.3],[0.4,0.55],[0,0.65]],9,'#7e7a74'])
M.append(['boxA',CAVE[0],CAVE[1]+0.31,0.17,0.015,zc-0.02,zc+0.27,0,'#0a0908',None])
for s_ in (-1,1): M.append(['boxA',CAVE[0]+s_*0.21,CAVE[1]+0.3,0.045,0.04,zc-0.03,zc+0.31,0,'#6e6a64',None])
for k,(dx,col) in enumerate([(-0.12,'#6a4a2e'),(0.04,'#8a6a46'),(0.18,'#5a3e26')]):
    x,y=CAVE[0]+dx,CAVE[1]+0.45;z=gz(x,y)
    M.append(['boxA',x,y,0.045,0.016,z+0.03,z+0.07,0.2,col,None]);M.append(['boxA',x+0.04,y,0.012,0.01,z+0.05,z+0.1,0.2,col,None])
# a fenda no fundo da caverna, por onde saíram os gobelins, e a luz da espada de Gandalf
# os gigantes de pedra: rochas grandes jogadas pela ravina e lascas espalhadas
for k in range(14):
    x,y=GIANT[0]+rr.uniform(-2.0,2.0),GIANT[1]+rr.uniform(-0.6,0.6);z=gz(x,y);s=rr.uniform(0.08,0.22)
    M.append(['blobA',x,y,z-0.03,[[s,0],[s*1.1,s*0.5],[s*0.7,s*1.0],[0,s*1.2]],7,'#8a867e'])
for k,(x,y) in enumerate([(GIANT[0]-1.4,GIANT[1]-1.6),(GIANT[0]+1.6,GIANT[1]+1.4)]):
    z=gz(x,y);M.append(['blobA',x,y,z-0.1,[[0.3,0],[0.28,0.4],[0.18,0.75],[0.22,0.9],[0.12,1.05],[0,1.12]],8,'#7a766e'])
# a porta dos fundos: abertura baixa no paredão, a porta de pedra entreaberta e dois gobelins de guarda
zb=gz(BACK[0]+0.2,BACK[1])
M.append(['boxA',BACK[0]+0.03,BACK[1],0.02,0.13,zb-0.02,zb+0.26,0,'#0c0b0a',None])
M.append(['blobA',BACK[0]-0.25,BACK[1],zb-0.05,[[0.4,0],[0.36,0.22],[0.25,0.4],[0,0.48]],8,'#7a766e'])
M.append(['boxA',BACK[0]+0.1,BACK[1]+0.16,0.012,0.08,zb-0.02,zb+0.24,0.9,'#5a5650',None])
for dy in (-0.22,0.22):
    x,y=BACK[0]+0.3,BACK[1]+dy;z=gz(x,y)
    M.append(['cylA',x,y,z,z+0.05,0.012,0.01,6,'#3a3e2a']);M.append(['capA',x,y,z+0.06,0,0.011,6,'#4a4e36'])
# a encosta de pedras soltas que escorregou com a companhia
for k in range(240):
    t=rr.uniform(0,1);i=min(int(t*(len(SCREE)-1)),len(SCREE)-2);u=t*(len(SCREE)-1)-i
    w=0.12+0.5*t;x=SCREE[i][0]+(SCREE[i+1][0]-SCREE[i][0])*u+rr.normal(0,w*0.5);y=SCREE[i][1]+(SCREE[i+1][1]-SCREE[i][1])*u+rr.normal(0,w)
    z=gz(x,y);s=rr.uniform(0.012,0.04);M.append(['capA',x,y,z-s*0.3,0,s,5,['#9a968c','#86827a','#aaa69c'][k%3]])
# a clareira dos wargs: wargs em roda, fogo nos pinheiros da borda e as águias descendo
G0,G1=GLADE
for k in range(11):
    a=k/11*6.28+0.2;r=rr.uniform(0.25,0.5);x,y=G0+math.cos(a)*r,G1+math.sin(a)*r;z=gz(x,y)
    M.append(['boxA',x,y,0.05,0.016,z+0.02,z+0.05,a+1.57,['#5a5046','#3e3832','#6a6052'][k%3],None])
    M.append(['capA',x+math.cos(a+1.57)*0.05,y+math.sin(a+1.57)*0.05,z+0.05,0,0.018,6,'#4a423a'])
for k in range(9):
    a=k/9*6.28;x,y=G0+math.cos(a)*1.0,G1+math.sin(a)*0.85;z=gz(x,y)
    M.append(['cylA',x,y,z-0.02,z+0.55,0.035,0.02,6,'#3a2a1c']);M.append(['blobA',x,y,z+0.2,[[0.15,0],[0.13,0.15],[0.08,0.35],[0,0.5]],7,'#24402a'])
    if k%2==0:
        M.append(['blobA',x,y,z-0.01,[[0.09,0],[0.07,0.08],[0.03,0.16],[0,0.2]],6,[1.0,0.55,0.15,1.0]])
        M.append(['blobA',x,y,z+0.05,[[0.04,0],[0.03,0.06],[0,0.12]],6,[1.0,0.85,0.4,1.0]])
for k,(dx,dy,h) in enumerate([(-0.4,-0.7,1.4),(0.5,-0.4,1.7),(0.1,0.6,1.25),(-0.8,0.3,1.9)]):
    x,y=G0+dx,G1+dy;zn=gz(x,y)+h
    M.append(['capA',x,y,zn,0,0.06,6,'#5a3e22']);M.append(['capA',x,y-0.09,zn+0.01,0,0.035,6,'#d8c8a8'])
    for s_ in (-1,1): M.append(['boxA',x+s_*0.3,y+0.02,0.27,0.07,zn+0.02,zn+0.04,0.12*s_,'#4a321c',None])
    M.append(['boxA',x,y+0.12,0.04,0.06,zn+0.01,zn+0.03,0,'#4a321c',None])
# pinheiros: pinhal fechado no flanco leste, mais ralo no alto, nenhum na rocha nem na neve
for _ in range(40000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(rk,x,y)>0.45 or R.at(snow,x,y)>0.05 or R.at(pm,x,y)>0.05 or R.at(scree,x,y)>0.2: continue
    if math.hypot(x-G0,y-G1)<1.25 or math.hypot(x-CAVE[0],y-CAVE[1])<0.7 or math.hypot(x-BACK[0],y-BACK[1])<0.6: continue
    h=R.at(R.HT,x,y)
    p=0.11 if (x>463.5 and h<0.42) else (0.03 if h<0.5 else 0.004)
    if R.rng.random()<p: R.tree(x,y,R.rng.uniform(0.55,0.95),0,C(34,62,42)*R.rng.uniform(0.85,1.12))
R.TOPS=[[G0-0.8,G1+0.3,1.9,0.4],[CAVE[0],CAVE[1],0.5,0.3]]
R.PL={'CavernaTempestade':CAVE,'GigantesPedra':GIANT,'PortaFundos':BACK,'PedrasSoltas':SCREE[2],'ClareiraWargs':GLADE,'TrilhaPassoAlto':PATH[6]}
R.save_json()
