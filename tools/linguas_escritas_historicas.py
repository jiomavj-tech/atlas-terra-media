"""Aplica extensão histórica de escrita ao Atlas 12.52+, de modo localizado e idempotente."""
from pathlib import Path
import base64, hashlib, io, re, zipfile
p=Path('index.html')
html=p.read_bytes()
if b'const SARATI_DIRECOES =' in html:
    print('Escritas históricas já integradas.')
    raise SystemExit(0)
# A versão original da fonte permanece intacta, com o ZIP e a documentação já distribuídos.
archive=base64.b64decode(re.search(rb"const SARATI_ZIP='([^']+)'",html)[1])
assert hashlib.sha256(archive).hexdigest()=='59130f510777446a183bbd527be467d68594d51631a8688126ef24058f2873cf'
script=Path('tools/escritas_historicas.js').read_text()
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    for key, name in [('RTL_BAR','saraerb_.ttf'),('RTL_SEM','saraer__.ttf'),('VERT_BAR','saraevb_.ttf'),('VERT_SEM','saraev__.ttf')]:
        script=script.replace('__SARATI_'+key+'__',base64.b64encode(z.read(name)).decode())
def section(src, marker, transform):
    a=src.index(b'<script id="'+marker.encode()+b'">'); z=src.index(b'</script>',a)+len(b'</script>')
    old=src[a:z]
    new=transform(old.decode()).encode()
    return src[:a]+new+src[z:]
def one(s, old, new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)
def languages(s):
    # Additional Moria values attested expressly by notes 2/4/5 in source.
    s=one(s, "  daeron:['Angerthas Daeron'", "  'moria-alt':['Moria — variante h/s',Object.assign({},CIRTH,{h:54,s:34,\"'\":undefined}),'https://www.tolkiendil.com/langues/ecritures/cirth/angerthas_moria'],\n  daeron:['Angerthas Daeron'")
    # Remove apostrophe mapping (35 is s or glottal stop depending on tradition; choose s 34).
    s=one(s, "};\nfunction cirthModePanel(){","};\ndelete CIRTH_MODES['moria-alt'][1][\"'\"];\nCIRTH_DAERON['+h']=59;CIRTH_EREBOR['+h']=59;\nfunction cirthModePanel(){")
    s=one(s, 'Três tradições de escrita, conforme as tabelas do Apêndice E.', 'Três tradições de escrita e uma variante de Moria, conforme as tabelas e notas do Apêndice E.')
    # preserve existing functions/markup and augment Sarati rather than substituting the module.
    s=one(s,"return {text:out.join(''),unsupported:[...new Set(bad)]};","return {text:out.join(''),groups:out,unsupported:[...new Set(bad)]};")
    s=one(s,"Transcritor didático histórico, horizontal da esquerda para a direita, com e sem linha.","Transcritor didático histórico, com e sem linha, em direções horizontal e vertical e linhas alternadas. Escolha o alinhamento; não se misturam as valorações.")
    s=one(s,"const mode=node('select',undefined,a);mode.id='alSaratiModo';mode.setAttribute('aria-label','Estilo horizontal Sarati');","saratiDirecoesFontes();\n  const mode=node('select',undefined,a);mode.id='alSaratiModo';mode.setAttribute('aria-label','Direção e estilo Sarati');")
    s=one(s,"[['bar','Com linha'],['sem','Sem linha']]", "[['bar','Esquerda → direita, com linha'],['sem','Esquerda → direita, sem linha'],['rtlbar','Direita → esquerda, com linha'],['rtlsem','Direita → esquerda, sem linha'],['vertesqbar','Vertical, começa à esquerda, com linha'],['vertesqsem','Vertical, começa à esquerda, sem linha'],['vertdirbar','Vertical, começa à direita, com linha'],['vertdirsem','Vertical, começa à direita, sem linha'],['bustrobar','Linhas alternadas (bustrofédon), com linha'],['bustrosem','Linhas alternadas (bustrofédon), sem linha']]")
    s=one(s,"const r=sarati(input.value);result.style.fontFamily=mode.value==='sem'?'Atlas Sarati Sem':'Atlas Sarati';\n    result.textContent=r.text||'—';status.textContent=", "const r=sarati(input.value);saratiDesenharDirecao(result,r.groups,mode.value);status.textContent=")
    s=one(s,"  mode.onchange=input.oninput=renderSarati;renderSarati();","  mode.onchange=input.oninput=renderSarati;renderSarati();\n  node('p','As colunas verticais começam no lado escolhido; deslize horizontalmente se necessário. O bustrofédon inicia da direita e alterna o sentido por linha. A saída é uma composição visual didática, não um fac-símile.',a);")
    # Keep the existing Sarati and Cirth selectors where they were.
    s=one(s,"saratiPanel();\n}","saratiPanel();\ncirthHistorica();tengwarHistorica();saratiHistorica();\n}")
    s=one(s,"let current='Línguas';",script+"\nlet current='Línguas';")
    return s
def tengwar(s):
    s=one(s,"Transcritor de Tengwar (completo)", "Transcritor de Tengwar — modos implementados")
    # Three independent modes, existing general advanced options preserved.
    s=one(s,"const res=node('div','',a);",'''const classicalVariants=node('details',undefined,a);
  classicalVariants.id='alTwClassical';
  node('summary','Variantes do modo clássico (Quenya)',classicalVariants);
  node('p','Estas são opções do motor que ilustram diferenças descritas entre manuscritos; não equivalem a reconstruir todo o uso de uma época.',classicalVariants);
  const classicalOpts={};
  [['classicalR','Distribuição histórica de r (rómen/órë)'],['classicalH','Experimentar formas históricas de h'],['harma','Usar harma inicial com opção histórica de h'],['swapDotSlash','Trocar sinais de e/i'],['reverseCurls','Inverter voltas de o/u'],['duodecimal','Numerais em base 12']].forEach(([key,title])=>{
    const label=node('label',undefined,classicalVariants);label.style.cssText='display:flex;gap:8px;align-items:center';
    const c=node('input',undefined,label);c.type='checkbox';c.id='alTwClassical_'+key;c.style.cssText='width:22px;min-height:22px';classicalOpts[key]=c;label.append(title);c.onchange=()=>go();
  });
  const classicalRef=node('a','Comparar h e r nos manuscritos do modo clássico',classicalVariants);classicalRef.href='https://at.boktypografen.se/teng_quenya.htm';classicalRef.target='_blank';classicalRef.rel='noopener noreferrer';
  const bOptions=node('details',undefined,a);bOptions.id='alTwBeleriand';
  node('summary','Numerais no motor de Beleriand',bOptions);
  const bLabel=node('label',undefined,bOptions);bLabel.style.cssText='display:flex;align-items:center;gap:8px';
  const bBase=node('input',undefined,bLabel);bBase.id='alTwBeleriandBase';bBase.type='checkbox';bBase.style.cssText='width:22px;min-height:22px';bLabel.append('Numerais em base 12 (opção do motor)');bBase.onchange=()=>go();
  const res=node('div','',a);''')
    s=one(s,"if(modo==='general-use'&&lingua!=='black-speech')Object.entries(avancadas).forEach(([key,c])=>op[key]=c.checked);r=window.AtlasTengwar.transcrever","if(modo==='general-use'&&lingua!=='black-speech')Object.entries(avancadas).forEach(([key,c])=>op[key]=c.checked);if(modo==='classical'){Object.entries(classicalOpts).forEach(([key,c])=>op[key]=c.checked);op.harma=op.classicalH&&op.harma}if(modo==='beleriand')op.duodecimal=bBase.checked;r=window.AtlasTengwar.transcrever")
    s=one(s,"variants.hidden=sel.value.split('|')[0]!=='general-use'||sel.value.includes('black-speech');go()", "variants.hidden=sel.value.split('|')[0]!=='general-use'||sel.value.includes('black-speech');classicalVariants.hidden=sel.value!=='classical';bOptions.hidden=sel.value!=='beleriand';go()")
    s=one(s,"inp.value=t;sel.value=m;go()", "inp.value=t;sel.value=m;syncOptions()")
    s=one(s,"'No modo geral, a vogal vai em cima da consoante seguinte.'","'Nesta implementação do modo geral, a vogal vai acima da consoante seguinte. Há outras convenções documentadas.'")
    return s
out=section(html,'atlas-linguas-script',languages)
out=section(out,'atlas-tengwar-script',tengwar)
p.write_bytes(out)
print('Escritas históricas integradas; quatro fontes Sarati originais extraídas do ZIP existente.')
