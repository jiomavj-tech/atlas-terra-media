import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# Annúminas e o lago Evendim (A Sociedade do Anel, livro II, cap. 2; O Retorno do Rei, Apêndice A): a antiga capital
# de Arnor, abandonada havia muito tempo, na ponta sul do lago, de onde sai o Brandevin. No mapa-base o lago era um
# quadrado afundado de paredes retas (resto de um quadro apagado do mapa desenhado, com toda a água num nível
# baixo); aqui o quadrado vira terra de novo e o lago ganha a forma comprida do mapa dos livros, com a água no nível
# das margens, praias e o rio descendo aos poucos. As ruínas: muralha quebrada, torres partidas, colunas caídas e o
# cais, tomados pelo capim. A aparência das ruínas é a de uma cidade antiga abandonada; os livros só dizem que ela
# ficava ali e estava deserta.
R=Region('annuminas',214,134,249,174,PX=40,GR=5,seed=411,out='/tmp/claude-0/b11')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
from scipy import ndimage as nd
EAST=1.8   # a borda leste fica a 3 unidades do quadrado antigo: emenda curta desse lado
R.fade=np.minimum(sstep(0,6.0,np.minimum.reduce([GX-R.X0,GY-R.Y0,R.Y1-GY])),sstep(0,EAST,R.X1-GX))
# ---- o quadrado antigo vira terra: preenche o buraco com a altura das terras em volta
wg=R.base_water_grid()>0.45
lab,nl=nd.label(wg);sz=nd.sum(wg,lab,range(1,nl+1));sq=lab==(1+int(np.argmax(sz)))
streams=wg&~sq
pit=nd.binary_dilation(sq,iterations=17)|nd.binary_dilation(streams,iterations=3)
ok=(~pit).astype(np.float32);sig=5*R.GR
fill=cv2.GaussianBlur(R.hb*ok,(0,0),sig)/np.maximum(cv2.GaussianBlur(ok,(0,0),sig),1e-4)
for _ in range(3):
    f2=cv2.GaussianBlur(np.where(pit,fill,R.hb).astype(np.float32),(0,0),2*R.GR)
    fill=np.where(pit,f2,R.hb)
wpit=np.clip(cv2.GaussianBlur(nd.binary_dilation(sq,iterations=12).astype(np.float32),(0,0),1.0*R.GR)*1.6,0,1)
wpit=np.maximum(wpit,nd.binary_dilation(streams,iterations=2).astype(np.float32))
base=(R.hb*(1-wpit)+fill*wpit).astype(np.float32)
# a margem leste do quadrado antigo ficava num barranco quase em pé: suaviza essa faixa
bs_=cv2.GaussianBlur(base,(0,0),1.6*R.GR);wE=sstep(241.0,244.5,GX)*(1-sstep(247.5,248.8,GX))*sstep(143,147,GY)*(1-sstep(165,169,GY))
base=base*(1-wE)+bs_*wE
# ---- o lago comprido, de nordeste a sudoeste, e o rio que sai da ponta sul
C0=np.array([238.6,155.4]);U=np.array([0.5,-0.866]);V=np.array([0.866,0.5]);A,B=9.6,3.3
def lake_mask(X,Y):
    dx,dy=X-C0[0],Y-C0[1];u=dx*U[0]+dy*U[1];v=dx*V[0]+dy*V[1]
    w=B*(1+0.18*np.sin(u*0.9+1.3)+0.1*np.sin(u*2.1))*np.sqrt(np.clip(1-(u/A)**2,0,1))
    return np.abs(v)-w      # <0 dentro
RIV=[(234.3,163.9),(235.6,166.2),(237.6,168.4),(240.0,170.6),(241.7,172.6),(242.4,174.8)]
from scipy.spatial import cKDTree
P_,S_=dense(RIV);T_=cKDTree(P_)
dr,ir=T_.query(np.stack([GX.ravel(),GY.ravel()],1));dr=dr.reshape(GX.shape);tr=(S_[ir]/S_[-1]).reshape(GX.shape)
lm=lake_mask(GX,GY)
lake=lm<0
dlake=nd.distance_transform_edt(~lake)/R.GR
ring=(dlake>1.5)&(dlake<4.5)
L=float(np.percentile(base[ring],25))-0.012
nz=R.noise(10,4,5,True)
land=base+0.008*nz
shoreW=3.2
land=np.where((land<L+0.008)&(dlake<3.0),np.minimum(L+0.008+0.003*dlake,land+(L+0.008-land)*(1-sstep(1.5,3.0,dlake))),land)
bl=sstep(0.0,shoreW,dlake);land=L+0.006+(land-L-0.006)*bl
hd=np.where(lake,L-0.004*sstep(0,1.2,-lm),land)
# rio: leito do nível do lago até o nível da base na borda sul
zr=L+(R.hb[-1,int((242.4-R.X0)*R.GR)]-L)*sstep(0.15,1.0,tr)
rw=0.28
hd=np.where(dr<rw+0.5,np.minimum(hd,zr+(hd-zr)*sstep(rw*0.6,rw+0.5,dr)),hd)
R.set_height(hd);gz=R.gz
CITY=(232.9,165.4)
# ---------- textura ----------
bt=R.base_tex(0)
sqT=cv2.resize(pit.astype(np.float32),(R.TW,R.TH),interpolation=cv2.INTER_LINEAR)
okT=cv2.GaussianBlur(1-sqT,(0,0),0.5*R.PX);sg=4*R.PX
btf=cv2.GaussianBlur(bt*okT[...,None],(0,0),sg)/np.maximum(cv2.GaussianBlur(okT,(0,0),sg),1e-4)[...,None]
bt=bt*okT[...,None]+btf*(1-okT[...,None])
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
grass=C(112,132,74)*(1-np.clip(n1+0.5,0,1))+C(94,114,62)*np.clip(n1+0.5,0,1)
img+=(grass*0.72+cv2.GaussianBlur(bt,(0,0),6)*1.1*0.28)*(1+n2*0.08)
img=R.paint(img,np.clip(sstep(1.2,3.0,R.slope),0,1),C(122,118,104),0.6)
lmT=lake_mask(UX,UY)
wl=np.clip(-lmT*6+0.5,0,1)
dT=cv2.distanceTransform((wl<0.5).astype(np.uint8),cv2.DIST_L2,5)/R.PX
rv=np.clip((rw-np.asarray(T_.query(np.stack([UX.ravel(),UY.ravel()],1))[0]).reshape(UX.shape))*12+0.5,0,1)*sstep(0.02,0.12,np.asarray(S_[T_.query(np.stack([UX.ravel(),UY.ravel()],1))[1]]/S_[-1]).reshape(UX.shape))
wall_=np.maximum(wl,rv)
shore=np.clip(1-np.abs(dT-0.3)/0.5,0,1)*(wl<0.5)
img=R.paint(img,shore,C(156,146,110),0.55)
stT=cv2.resize(streams.astype(np.float32),(R.TW,R.TH),interpolation=cv2.INTER_LINEAR)
img=R.paint(img,np.clip(stT*1.4-0.4,0,1)*0.8,C(78,104,108))
img=R.paint(img,wall_,C(66,98,112)*(1+R.noise(120,3,13)[...,None]*0.05))
cm=1-sstep(1.2,3.2,np.hypot((UX-CITY[0])/1.5,(UY-CITY[1])/1.1))
img=R.paint(img,cm,C(132,132,96),0.4)
img,roadm=R.road(img,[(R.X0-1,170.5),(222,169.6),(227,168.2),(CITY[0]-1.4,166.6),(CITY[0],165.9)],0.07,C(150,142,118),C(100,94,74))
fin=R.light(img)
# gravação com a emenda leste curta (a do reg.py teria 5 unidades e traria o azul do quadrado antigo)
_,tex,lm_=base_maps()
def crop_up(a_,sc): return cv2.resize(a_[int(R.Y0*sc):int(R.Y1*sc),int(R.X0*sc):int(R.X1*sc)],(R.TW,R.TH),interpolation=cv2.INTER_CUBIC)
cool=np.array([0.55,0.62,0.82]);warm=np.array([1.10,1.02,0.88])
btx=crop_up(tex,2);bl_=crop_up(lm_,1);Lb=bl_[...,0]*1.3;mb=np.clip(Lb,0,1.2)[...,None]/1.2
bas=btx*(cool*(1-mb)+warm*mb)*Lb[...,None];wcb=bl_[...,2][...,None]*0.8;sky=np.array([0.62,0.70,0.76]);bas=bas*(1-wcb)+(btx*0.3+sky*0.38)*wcb
bw=np.minimum(np.clip((np.minimum.reduce([UX-R.X0,UY-R.Y0,R.Y1-UY])-0.5)/5.0,0,1)**1.5,np.clip((R.X1-UX-0.2)/1.2,0,1))[...,None]
out=np.clip(fin*bw+bas*(1-bw),0,1)
cv2.imwrite(os.path.join(R.out,R.name+'_tex.webp'),cv2.cvtColor((out*255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,88])
Image.fromarray((out*255).astype(np.uint8)).resize((R.TW//2,R.TH//2)).save(os.path.join(R.out,'prev.png'))
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(4110);ST='#a8a294';SD='#8e897c'
# muralha quebrada em arco, de costas para o lago
for k in range(26):
    if k in (5,6,13,19,20): continue
    a=0.15+k/26*math.pi*0.95;x,y=CITY[0]+math.cos(a)*2.0,CITY[1]+math.sin(a)*1.3+0.1;z=gz(x,y)
    M.append(['boxA',x,y,0.14,0.06,z-0.05,z+rr.uniform(0.15,0.45),a+1.57,SD,None])
# torres partidas, de alturas diferentes
for (dx,dy,h) in [(-1.9,0.6,1.1),(1.8,0.9,0.8),(0.0,1.35,1.3),(-0.9,0.1,0.6),(1.0,0.2,0.5)]:
    x,y=CITY[0]+dx,CITY[1]+dy;z=gz(x,y)
    M.append(['cylA',x,y,z-0.05,z+h,0.2,0.17,8,ST])
    for q in range(3): M.append(['boxA',x+rr.uniform(-0.25,0.25),y+rr.uniform(-0.25,0.25),0.05,0.03,z-0.02,z+0.04,rr.uniform(0,3),SD,None])
# colunata de pé e colunas caídas, perto do lago
for q in range(8):
    x,y=CITY[0]-0.7+q*0.2,CITY[1]-0.45;z=gz(x,y)
    if q in (2,5): M.append(['boxA',x,y-0.12,0.1,0.02,z,z+0.035,0.3,ST,None]);continue
    M.append(['cylA',x,y,z,z+rr.uniform(0.25,0.55),0.04,0.035,6,ST])
# a torre do rei no meio das ruínas, onde ficava a palantír de Annúminas, partida no alto (12.157)
tx,ty=CITY[0]+0.2,CITY[1]+0.55;zt_=gz(tx,ty)
M.append(['cylA',tx,ty,zt_-0.05,zt_+0.25,0.42,0.42,10,SD])
M.append(['cylA',tx,ty,zt_+0.25,zt_+2.1,0.3,0.26,10,ST])
for q in range(5):
    a=q/5*6.28;M.append(['boxA',tx+math.cos(a)*0.22,ty+math.sin(a)*0.22,0.07,0.05,zt_+2.1,zt_+2.1+rr.uniform(0.1,0.4),a,ST,None])
# restos de um cais de pedra na margem
qx,qy=CITY[0]+0.9,CITY[1]-1.1;zq=gz(qx,qy+0.4)
M.append(['boxA',qx,qy,0.08,0.4,zq-0.06,zq+0.03,-0.5,SD,None])
# árvores: salgueiros na margem e algumas nas colinas
for _ in range(14000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(wall_,x,y)>0.05 or R.at(roadm,x,y)>0.05 or math.hypot(x-CITY[0],(y-CITY[1])*1.4)<2.4: continue
    sh=R.at(shore,x,y)
    if sh>0.2 and R.rng.random()<0.1: R.tree(x,y,R.rng.uniform(0.5,0.7),2,C(96,128,64)*R.rng.uniform(0.85,1.1))
    elif R.rng.random()<0.006: R.tree(x,y,R.rng.uniform(0.55,0.85),1,C(70,100,50)*R.rng.uniform(0.85,1.1))
R.TOPS=[[CITY[0],CITY[1]+1.35,1.4,0.5],[CITY[0]+0.2,CITY[1]+0.55,2.6,0.6]]
R.PL={'RuinasAnnuminas':(CITY[0],CITY[1]+0.5),'LagoVesperturvo':(float(C0[0]),float(C0[1]))}
print('nível do lago',round(L,3))
R.save_json()
