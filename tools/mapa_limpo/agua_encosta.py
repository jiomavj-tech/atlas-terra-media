"""v12.71: a cor de água não sobe as encostas. A máscara de água do mapa de fundo tem 1 ponto por unidade e vaza um pouco
para os lados do rio; onde o rio corre num vale fundo (o Lhûn entre as Montanhas Azuis) essa cor caía na encosta e parecia
uma faixa de água inclinada. Agora a cor de água, o brilho e a neblina de vale diminuem nas encostas íngremes, no mapa de
fora e nos lugares de perto. Uso: python3 tools/mapa_limpo/agua_encosta.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.find('<script id="atlas-v86-relevo">'); b = s.find('</script>', a); e = s[a:b]
def troca(e, velho, novo, n=1):
    assert e.count(velho) == n, (velho[:60], e.count(velho)); return e.replace(velho, novo)
# mapa de fora (FT)
e = troca(e, " vec2 wp=uv*vec2(984.0,877.0);float gn=1.0-smoothstep(90.0,420.0,zc);\n#ifdef GL_OES_standard_derivatives\n {vec3 Pw=vec3(wp,hz);vec3 N=normalize(cross(dFdx(Pw),dFdy(Pw)));if(N.z<0.0)N=-N;float st=smoothstep(0.5,0.82,1.0-N.z);",
             " vec2 wp=uv*vec2(984.0,877.0);float gn=1.0-smoothstep(90.0,420.0,zc);float fl=1.0;\n#ifdef GL_OES_standard_derivatives\n {vec3 Pw=vec3(wp,hz);vec3 N=normalize(cross(dFdx(Pw),dFdy(Pw)));if(N.z<0.0)N=-N;float st=smoothstep(0.5,0.82,1.0-N.z);fl=1.0-smoothstep(0.25,0.55,1.0-N.z);")
e = troca(e, "lit=mix(lit,wcol,lm.b*0.8);", "float wb=lm.b*fl;lit=mix(lit,wcol,wb*0.8);")
e = troca(e, "lit=mix(lit,sky*0.95+vec3(0.02,0.04,0.06),lm.b*fres*0.45)+vec3(1.0,0.96,0.86)*sp*lm.b*0.7;", "lit=mix(lit,sky*0.95+vec3(0.02,0.04,0.06),wb*fres*0.45)+vec3(1.0,0.96,0.86)*sp*wb*0.7;")
e = troca(e, "lit=mix(lit,vec3(0.86,0.89,0.92),mz);", "lit=mix(lit,vec3(0.86,0.89,0.92),mz*mix(0.25,1.0,fl));")
# lugares de perto (FD)
e = troca(e, "void main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;\n#ifdef GL_OES_standard_derivatives\n {vec3 Pw=vec3(wp,wz);vec3 N=normalize(cross(dFdx(Pw),dFdy(Pw)));if(N.z<0.0)N=-N;float st=smoothstep(0.5,0.82,1.0-N.z);",
             "void main(){vec3 sky=vec3(0.62,0.70,0.76);vec3 col=texture2D(tDet,uv).rgb;float fl=1.0;\n#ifdef GL_OES_standard_derivatives\n {vec3 Pw=vec3(wp,wz);vec3 N=normalize(cross(dFdx(Pw),dFdy(Pw)));if(N.z<0.0)N=-N;float st=smoothstep(0.5,0.82,1.0-N.z);fl=1.0-smoothstep(0.25,0.55,1.0-N.z);")
e = troca(e, "wat=smoothstep(0.02,0.12,col.b-max(col.r,col.g)*0.95);", "wat=smoothstep(0.02,0.12,col.b-max(col.r,col.g)*0.95)*fl;")
e = troca(e, "col=mix(col,vec3(0.86,0.89,0.92),mz);", "col=mix(col,vec3(0.86,0.89,0.92),mz*mix(0.25,1.0,fl));")
s = s[:a] + e + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('água e neblina: menos nas encostas')
