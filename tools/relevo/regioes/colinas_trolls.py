import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# As Colinas dos Trolls (O Hobbit, cap. 2, "Carneiro assado"; A Sociedade do Anel, livro I, cap. 12, "Fuga para o
# Vau"): a Estrada Leste cruza o Fontegris na Última Ponte; ao norte, morros cobertos de mata, com restos de
# muros e torres antigas no alto; numa clareira, os três trolls que viraram pedra quando o sol nasceu, e perto
# a caverna deles, onde Bilbo e os anões enterraram um pote de ouro.
R=Region('trolls',360,240,392,272,PX=40,GR=5,seed=281,out='/tmp/claude-0/b7')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
water=R.base_water(0.5,0.1);wg=R.base_water_grid()
def river_x(y):
    row=water[R.tp(0,y)[1]];c=np.where(row>0.5)[0];return R.X0+c.mean()/R.PX if len(c) else 374.0
ROAD=[(R.X0-1,260.5),(364,261.2),(368,262.2),(371,263.0),(river_x(263.6),263.6),(377,264.4),(381,265.6),(385,266.8),(389,267.9),(R.X1+1,268.6)]
BR=(river_x(263.6),263.6)
CLEAR=(379.6,251.4)                 # a clareira dos trolls, ao norte da estrada, além do rio
CAVE=(380.9,249.6)
TOWERS=[(384.5,246.0),(388.2,253.4),(377.4,244.6)]
# ---------- relevo ----------
hbs=cv2.GaussianBlur(R.hb,(0,0),3);nz=R.noise(8,5,3,True)
hd=hbs+0.012*nz
for (x,y),a in zip(TOWERS+[(382.6,249.0),(386,258.5)],[0.05,0.045,0.04,0.035,0.03]): hd=hd+a*gauss(x,y,1.6,GX,GY)
hd=hd-0.012*gauss(*CLEAR,0.7,GX,GY)
riv=cv2.GaussianBlur((wg>0.45).astype(np.float32),(0,0),0.6)
hd=hd-0.01*riv
hd=R.soften(hd,0.75,5)
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
gr=C(104,128,66)*(1-np.clip(n1+0.5,0,1))+C(84,108,56)*np.clip(n1+0.5,0,1)
img+=(gr*0.55+R.base_tex(10)*1.1*0.45)*(1+n2*0.08)
img=R.paint(img,np.clip(sstep(1.1,2.5,R.slope),0,1),C(118,112,98),0.7)
img=R.paint(img,1-sstep(0.55,0.9,np.hypot(UX-CLEAR[0],UY-CLEAR[1])),C(120,120,84),0.6)
img=R.paint(img,np.clip(cv2.dilate(water,np.ones((7,7),np.uint8))-water,0,1),C(116,112,84),0.5)
img=R.paint(img,water,C(70,104,118)*(1+R.noise(120,3,13)[...,None]*0.05))
img,roadm=R.road(img,ROAD,0.26,C(170,152,116),C(104,92,70))
PATH=[(BR[0]+1.2,BR[1]+0.4),(377.2,259.0),(378.6,255.0),(379.2,252.4),CLEAR]
img,pathm=R.road(img,PATH,0.06,C(140,130,100),C(90,84,62))
fin=R.light(img)
R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(2810)
ST='#9a9488'
# a Última Ponte: três arcos de pedra sobre o Fontegris
M.append(['bridge',BR[0]-0.75,BR[1]-0.12,BR[0]+0.75,BR[1]+0.12,0.32,3,ST])
zb=max(gz(BR[0]-0.75,BR[1]),gz(BR[0]+0.75,BR[1]))+0.16
M.append(['discA',BR[0]+0.15,BR[1]+0.05,zb+0.005,0,0,0.025,[0.6,1.0,0.75,1.0]])    # a pedra élfica verde que Glorfindel deixou
# os três trolls de pedra na clareira, curvados como estavam quando o sol nasceu
for k,(dx,dy,a) in enumerate([(-0.32,0.1,0.4),(0.05,-0.22,1.9),(0.34,0.12,3.3)]):
    x,y=CLEAR[0]+dx,CLEAR[1]+dy;z=gz(x,y)
    M.append(['blobA',x,y,z-0.02,[[0.13,0],[0.15,0.12],[0.12,0.3],[0.06,0.4],[0,0.42]],8,'#7e7a70'])
    M.append(['blobA',x+math.cos(a)*0.06,y+math.sin(a)*0.06,z+0.36,[[0.07,0],[0.08,0.05],[0.05,0.11],[0,0.13]],7,'#86827a'])
    for s_ in (-1,1): M.append(['cylA',x+math.cos(a+1.6*s_)*0.13,y+math.sin(a+1.6*s_)*0.13,z+0.05,z+0.3,0.035,0.04,6,'#7a766c'])
# as cinzas da fogueira e o caldeirão dos trolls
M.append(['discA',CLEAR[0],CLEAR[1]+0.42,gz(CLEAR[0],CLEAR[1]+0.42)+0.01,0,0,0.12,'#2a2622'])
M.append(['cylA',CLEAR[0],CLEAR[1]+0.42,gz(CLEAR[0],CLEAR[1]+0.42),gz(CLEAR[0],CLEAR[1]+0.42)+0.07,0.05,0.06,8,'#222222'])
# a caverna dos trolls na encosta, com a porta de pedra, e o lugar do ouro enterrado
zc=gz(*CAVE)
M.append(['blobA',CAVE[0]+0.25,CAVE[1]-0.25,zc-0.1,[[0.5,0],[0.42,0.25],[0.25,0.45],[0,0.5]],9,'#8a867a'])
M.append(['discA',CAVE[0],CAVE[1]+0.02,zc+0.1,-0.4,0.9,0.1,'#0c0a08'])
M.append(['boxA',CAVE[0]-0.18,CAVE[1]+0.12,0.1,0.03,zc-0.02,zc+0.2,0.4,'#7a766c',None])
GOLD=(CAVE[0]-0.5,CAVE[1]+0.5);M.append(['stone',GOLD[0],GOLD[1]])
# restos de muros e de torres antigas no alto dos morros
for (x,y) in TOWERS:
    z=gz(x,y)
    M.append(['cylA',x,y,z-0.2,z+rr.uniform(0.35,0.55),0.16,0.14,8,'#8e8a7e'])
    for k in range(10):
        if rr.random()<0.35: continue
        a=k/10*6.28;M.append(['boxA',x+math.cos(a)*0.55,y+math.sin(a)*0.55,0.12,0.04,gz(x+math.cos(a)*0.55,y+math.sin(a)*0.55)-0.1,gz(x+math.cos(a)*0.55,y+math.sin(a)*0.55)+rr.uniform(0.04,0.14),a+1.57,'#8e8a7e',None])
# a mata das colinas: carvalhos e faias, mais fechada ao norte da estrada e do outro lado do rio
for _ in range(30000):
    x,y=R.rng.uniform(R.X0,R.X1),R.rng.uniform(R.Y0,R.Y1)
    if R.at(water,x,y)>0.05 or R.at(roadm,x,y)>0.05 or R.at(pathm,x,y)>0.1: continue
    if math.hypot(x-CLEAR[0],y-CLEAR[1])<1.0 or math.hypot(x-CAVE[0],y-CAVE[1])<0.6 or math.hypot(x-BR[0],y-BR[1])<1.0: continue
    if any(math.hypot(x-a,y-b)<0.8 for a,b in TOWERS): continue
    dense_=x>BR[0]+1 and y<266
    if R.rng.random()<(0.1 if dense_ else 0.018): R.tree(x,y,R.rng.uniform(0.6,0.95),1 if R.rng.random()<0.75 else 0,(C(48,78,40) if dense_ else C(70,104,50))*R.rng.uniform(0.85,1.12))
R.TOPS=[[x,y,0.6,0.5] for x,y in TOWERS]
R.PL={'UltimaPonte':BR,'TrollsPedra':CLEAR,'CavernaTrolls':CAVE,'OuroEnterrado':GOLD,'TorresTrolls':TOWERS[0],'Fontegris':(river_x(250),250.0)}
R.save_json()
