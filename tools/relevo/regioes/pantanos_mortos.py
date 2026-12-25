import sys;sys.path.insert(0,'/tmp/claude-0/lib')
from reg import *
# Os Pântanos Mortos (As Duas Torres, livro IV, cap. 2, "A travessia dos pântanos"): charcos e lodo entre as
# Emyn Muil e o Morannon; Gollum guia Frodo e Sam por um caminho de touceiras; luzes pálidas como velas
# sobre a água, e os rostos dos mortos da antiga batalha lá embaixo; um Nazgûl alado passa no céu.
R=Region('pantanos',588,468,618,496,PX=40,GR=5,seed=271,out='/tmp/claude-0/b7')
GX,GY,UX,UY=R.GX,R.GY,R.UX,R.UY
MID=(602.2,482.4)
TRAIL=[(588.6,471.2),(591.0,472.6),(593.2,474.9),(595.0,476.4),(597.6,477.6),(599.4,479.8),(601.0,481.4),(602.8,482.0),
       (604.6,483.9),(606.8,485.2),(608.4,487.6),(610.8,489.0),(613.0,490.8),(615.4,492.6),(617.6,494.6)]
# ---------- relevo: chão baixo e chato, um pouco abaixo do mapa em volta, com charcos ----------
hbs=cv2.GaussianBlur(R.hb,(0,0),6)
lvl=float(np.percentile(hbs,25))-0.006
nz=R.noise(10,5,3,True)
pool=np.clip(R.noise(26,4,11,True)*2.4+0.05,0,1)          # 1 = charco (muitos, pequenos, ligados por canais)
# o brejo tem forma irregular (nada de quadrado): uma mancha comprida no sentido do caminho, de borda recortada
eu=((GX-MID[0])*0.78+(GY-MID[1])*0.62)/12.5;ev=(-(GX-MID[0])*0.62+(GY-MID[1])*0.78)/8.0
marsh=1-sstep(0.55,1.0,np.hypot(eu,ev)+0.22*R.noise(6,3,17,True))
hd=hbs*(1-marsh)+(lvl+0.006+0.006*nz-0.007*pool)*marsh
# o caminho de Gollum: uma fita de touceiras um pouco mais alta
pts,_=dense(TRAIL,0.1)
tr=np.zeros_like(hd)
for x,y in pts: tr=np.maximum(tr,np.exp(-((GX-x)**2+(GY-y)**2)/(2*0.35**2)))
hd=hd+0.004*tr*marsh
R.set_height(hd);gz=R.gz
# ---------- textura ----------
img=np.zeros((R.TH,R.TW,3),np.float32)
n1=R.noise(40,4,5)[...,None];n2=R.noise(200,3,6)[...,None]
mud=C(92,90,64)*(1-np.clip(n1+0.5,0,1))+C(70,74,52)*np.clip(n1+0.5,0,1)
img+=(mud*0.65+R.base_tex(10)*1.0*0.35)*(1+n2*0.1)
poolT=cv2.resize(pool,(R.TW,R.TH),interpolation=cv2.INTER_LINEAR)*cv2.resize(marsh.astype(np.float32),(R.TW,R.TH))
trT=cv2.resize(tr.astype(np.float32),(R.TW,R.TH))
wat=np.clip((poolT-0.45)*6,0,1)*(1-np.clip(trT*1.6,0,1))
reeds=np.clip(1-np.abs(poolT-0.42)*5,0,1)*np.clip(R.noise(90,3,14)+0.6,0,1)
img=R.paint(img,reeds,C(108,112,66),0.7)                     # juncos nas beiradas
img=R.paint(img,wat,C(38,50,44)*(1+R.noise(120,3,13)[...,None]*0.08))   # água escura e parada
img=R.paint(img,np.clip(trT-0.35,0,1)*1.4,C(98,92,62),0.5)  # touceiras do caminho
fin=R.light(img,amb=0.58,tint=[0.92,0.95,0.9])
R.save_tex(fin)
# ================= MODELOS =================
M=R.MOD;rr=np.random.default_rng(2710)
def wet(x,y): return R.at(wat,x,y)>0.5
# as luzes dos mortos: chamas pálidas sobre os charcos, "como velas"
CAND=[]
for _ in range(4000):
    x,y=rr.uniform(R.X0+5,R.X1-5),rr.uniform(R.Y0+5,R.Y1-5)
    if not wet(x,y) or any(math.hypot(x-a,y-b)<0.9 for a,b in CAND): continue
    CAND.append((x,y));z=gz(x,y)
    M.append(['capA',x,y,z+0.16+rr.uniform(0,0.1),0,0.03,6,[0.75,0.95,0.85,1.0]])
    M.append(['discA',x,y,z+0.012,0,0,0.05,[0.55,0.75,0.68,0.6]])        # o reflexo na água
    if len(CAND)>=34: break
# juncos em touceiras na beira dos charcos
for _ in range(9000):
    x,y=rr.uniform(R.X0+3,R.X1-3),rr.uniform(R.Y0+3,R.Y1-3)
    if R.at(reeds,x,y)<0.45 or wet(x,y): continue
    z=gz(x,y)
    for k in range(4):
        a=k*1.57+rr.uniform(0,1.5);r_=0.03;M.append(['cylA',x+math.cos(a)*r_,y+math.sin(a)*r_,z-0.01,z+rr.uniform(0.1,0.18),0.006,0.002,3,'#8a8a52'])
    if len(M)>260: break
# árvores mortas, troncos nus e cinzentos
for _ in range(2000):
    x,y=rr.uniform(R.X0+4,R.X1-4),rr.uniform(R.Y0+4,R.Y1-4)
    if wet(x,y): continue
    z=gz(x,y);h=rr.uniform(0.35,0.6)
    M.append(['cylA',x,y,z-0.02,z+h,0.025,0.012,5,'#6a645a'])
    for k in range(3):
        a=rr.uniform(0,6.28);M.append(['boxA',x+math.cos(a)*0.06,y+math.sin(a)*0.06,0.07,0.006,z+h*rr.uniform(0.5,0.85),z+h*rr.uniform(0.5,0.85)+0.012,a,'#6a645a',None])
    if sum(1 for m in M if m[0]=='cylA' and m[8]=='#6a645a')>=18: break
# Gollum, Frodo e Sam no caminho de touceiras
for i,(dx,col,h) in enumerate([(0.0,'#8a8470',0.045),(-0.22,'#5a6a4a',0.07),(-0.42,'#6a5a3a',0.075)]):
    x,y=TRAIL[6][0]+dx*0.8,TRAIL[6][1]+dx*0.75;z=gz(x,y)
    M.append(['cylA',x,y,z,z+h,0.014,0.011,6,col]);M.append(['capA',x,y,z+h+0.012,0,0.012,6,'#d8c0a0' if i else '#a89a80'])
# a sombra alada de um Nazgûl passando bem alto
NZ=(609.5,478.0);zn=gz(*NZ)+7.0
M.append(['blobA',NZ[0],NZ[1],zn,[[0.08,0],[0.12,0.1],[0.06,0.25],[0,0.3]],6,'#121014'])
for s_ in (-1,1): M.append(['boxA',NZ[0]+s_*0.5,NZ[1]+0.05,0.48,0.14,zn+0.12+0.04*s_*0,zn+0.15,0.15*s_,'#16131a',None])
R.TOPS=[[NZ[0],NZ[1],7.4,0.6]]
R.PL={'VelasMortos':CAND[len(CAND)//2],'TrilhaGollum':TRAIL[6],'SombraAlada':NZ}
R.save_json()
