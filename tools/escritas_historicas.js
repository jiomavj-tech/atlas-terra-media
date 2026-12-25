// Extensão histórica independente: usa os mesmos códigos e fontes originais do Atlas.
const SARATI_DIRECOES = {
  rtlbar:'__SARATI_RTL_BAR__', rtlsem:'__SARATI_RTL_SEM__',
  vertbar:'__SARATI_VERT_BAR__', vertsem:'__SARATI_VERT_SEM__'
};
function saratiDirecoesFontes(){
  const style=document.getElementById('atlasSaratiFont');
  if(!style||style.dataset.historico)return;
  style.dataset.historico='sim';
  style.textContent+=Object.entries(SARATI_DIRECOES).map(([key,file])=>
    "@font-face{font-family:'Atlas Sarati "+key+"';src:url(data:font/ttf;base64,"+file+") format('truetype')}"
  ).join('');
  style.textContent+="#atlasLinguas .al-sarati-render{box-sizing:border-box;max-width:100%;overflow-x:auto}"+
    "#atlasLinguas .al-sarati-vertical{display:flex;gap:.65em;direction:ltr;align-items:flex-start;max-width:100%;overflow-x:auto;padding:.3em .15em}"+
    "#atlasLinguas .al-sarati-vertical.coluna-direita{direction:rtl}"+
    "#atlasLinguas .al-sarati-coluna{direction:ltr;flex:none;min-width:2.25em}"+
    "#atlasLinguas .al-sarati-row{position:relative;display:flex;align-items:start;height:2em;line-height:2em;padding-left:.5em;direction:ltr;white-space:nowrap}"+
    "#atlasLinguas .al-sarati-marca-esq{position:absolute;left:0;top:0;width:.5em;height:2em}"+
    "#atlasLinguas .al-sarati-marca-dir{position:relative;width:.5em;height:2em}"+
    "#atlasLinguas .al-sarati-marca-esq>span,#atlasLinguas .al-sarati-marca-dir>span{position:absolute;top:0;left:0}"+
    "#atlasLinguas .al-sarati-separador{height:.7em}"+
    "#atlasLinguas .al-sarati-linhas{display:grid;gap:.2em}"+
    "#atlasLinguas .al-sarati-linha{white-space:pre;overflow-wrap:normal;min-height:1.9em;direction:ltr;unicode-bidi:isolate}";
}
function saratiDesenharDirecao(container,groups,modo){
  container.replaceChildren();container.style.textAlign='';container.style.direction='ltr';
  container.dataset.direcao=modo;
  const sem=modo.endsWith('sem');
  const family=String(sem?'Atlas Sarati Sem':'Atlas Sarati');
  if(modo==='bar'||modo==='sem'){
    container.style.fontFamily=family;
    container.textContent=groups.join('')||'—';return;
  }
  if(!groups.some(g=>g!==' ')){container.style.fontFamily=family;container.textContent='—';return;}
  if(modo.startsWith('rtl')||modo.startsWith('bustro')){
    const rows=node('div',undefined,container);rows.className='al-sarati-linhas';
    // Glifos RTL têm diacríticos de avanço zero à direita da posição atual:
    // em ordem visual LTR a marca vem antes do glifo, na linha LTR vem depois.
    const lines=[];for(let i=0;i<groups.length;i+=12)lines.push(groups.slice(i,i+12));
    lines.forEach((line,i)=>{
      const rtl=!modo.startsWith('bustro')||!(i%2), row=node('div',undefined,rows);
      row.className='al-sarati-linha';row.dataset.sentido=rtl?'rtl':'ltr';
      row.style.textAlign=rtl?'right':'left';
      row.style.fontFamily=rtl?('Atlas Sarati rtl'+(sem?'sem':'bar')):family;
      row.textContent=rtl?line.slice().reverse().map(g=>{
        const [base,...marks]=Array.from(g);return marks.join('')+base;
      }).join(''):line.join('');
    });
    return;
  }
  const rows=node('div',undefined,container);
  rows.className='al-sarati-vertical'+(modo.startsWith('vertdir')?' coluna-direita':'');
  rows.style.fontFamily='Atlas Sarati vert'+(sem?'sem':'bar');
  // O manual do autor prescreve uma linha por sarat vertical. As marcas
  // superiores passam à esquerda; inferiores à direita do próprio glifo.
  for(let i=0;i<groups.length;i+=10){
    const col=node('div',undefined,rows);col.className='al-sarati-coluna';
    groups.slice(i,i+10).forEach(g=>{
      if(g===' '){node('div',undefined,col).className='al-sarati-separador';return;}
      const [base,...marks]=Array.from(g),row=node('div',undefined,col);row.className='al-sarati-row';
      const left=node('span',undefined,row);left.className='al-sarati-marca-esq';
      node('span',base,row);
      const right=node('span',undefined,row);right.className='al-sarati-marca-dir';
      marks.forEach(m=>{
        const code=m.codePointAt(0);
        // O transcritor R17 usa exclusivamente as marcas superiores de
        // vogais e macron e as inferiores de ausência vocálica/geminação.
        node('span',m,[0xd3,0xf3].includes(code)?right:left);
      });
    });
  }
}
function cirthHistorica(){
  const a=entry('Cirth — evolução e testemunhos',['Os três sistemas de runas continuam transcrevendo sons. Acrescentamos a variante Moria com valores h/s trocados, relatada nas notas ao Apêndice E. As primeiras runas de Beleriand têm lacunas; seu quadro não é um transcritor reconstruído.']);
  const d=node('details',undefined,a);node('summary','Certhas Daeron: primeiros sinais conhecidos (consulta)',d);
  const g=glyphGrid(d);
  [1,2,5,6,8,9,12,13,15,18,19,22,29,31,35,36,39,42,46,50].forEach(n=>numberGlyph(g,n,([13,15].includes(n)?'forma variável':'')));
  node('p','Os nº 13 e 15 representam formas de uma mesma runa antiga; a tabela não presume que todos os valores posteriores já estivessem consolidados. O nº 6 tem valor inicial desconhecido.',d);
  const comp=node('details',undefined,a);node('summary','Comparar uma runa nas quatro variantes',comp);
  const selector=node('select',undefined,comp);selector.id='alCirthComparar';selector.setAttribute('aria-label','Número de runa para comparação');
  [5,7,12,17,22,29,30,33,34,35,36,37,38,43,54,59].forEach(n=>{const o=node('option','Certh nº '+n,selector);o.value=n});selector.value='34';
  const result=glyphGrid(comp);result.id='alCirthComparacao';
  const render=()=>{result.replaceChildren();const n=Number(selector.value);Object.values(CIRTH_MODES).forEach(([title,map])=>{
    const matches=Object.entries(map).filter(([_,value])=>value===n).map(([key])=>key);
    numberGlyph(result,n,title+': '+(matches.join(' / ')||'não mapeado'));
  });};selector.onchange=render;render();
  node('p','Angerthas evoluiu com a influência dos Noldor de Eregion. Moria e Erebor adaptaram valores e sinais; no Livro de Mazarbul aparecem também modos de Dale. Nem todo sistema local dispõe de tabela segura. As inscrições de Thrór em O Hobbit, por outro lado, utilizam runas anglo-saxônicas, não Cirth.',a);
  fonteFicha(a,'História dos Cirth e tradições locais — Tolkiendil','https://www.tolkiendil.com/langues/ecritures/cirth');
  fonteFicha(a,'Inventário de manuscritos de Tolkien (DCS) — Mellonath Daeron','https://forodrim.org/daeron/mdics.html');
  fonteFicha(a,'Moria, nota sobre alternância de valores — Dan Smith/Tolkiendil','https://www.tolkiendil.com/langues/ecritures/cirth/angerthas_moria');
  fonteFicha(a,'Erebor, sinais adicionais/números — Dan Smith/Tolkiendil','https://www.tolkiendil.com/langues/ecritures/cirth/angerthas_erebor');
}
// Valores isolados (não tradução) conferidos no quadro de referência do próprio
// autor da fonte Sarati Eldamar v2; os códigos abaixo são as posições originais.
const SARATI_VALORACOES = [
 ['Forma primitiva (R1/R2)','Referência gráfica','Atribuições iniciais descritas em manuscritos de inglês.','https://at.boktypografen.se/sarati_early.htm'],
 ['Forma de diário (R7/R8)','Referência documental','A escrita usada em registros pessoais em inglês.','https://at.boktypografen.se/sarati_valuations.htm'],
 ['Forma fonética (R9–R21/RV1)','Referência documental','Inclui variantes com valores distintos; há manuscritos em inglês, inglês médio e Goldogrin.','https://at.boktypografen.se/sarati_phonetic.htm'],
 ['Uso de Qenya (R15/R17)','Transcrição R17 no Atlas','R15 apresenta outras convenções vocálicas e sinais; o transcritor usa R17, não R15.','https://at.boktypografen.se/sarati_quenya.htm'],
 ['Forma tardia (R22/R23)','Referência gráfica','Uso posterior, com aproximação a certas convenções de Tengwar.','https://at.boktypografen.se/sarati_late.htm'],
 ['Uso gnômico (R21)','Referência documental','Caso especial: grafia horizontal, mas sinais orientados de modo análogo ao vertical. Não equivale a só girar o texto de Qenya.','https://at.boktypografen.se/sarati.htm']
];
function saratiHistorica(){
  const a=entry('Sarati — valorações históricas',['O mesmo sarat pode ter diferentes valores fonéticos em fases diferentes. Somente o uso de Qenya R17 é transcrito automaticamente aqui. Estas fichas não convertem inglês nem Goldogrin.']);
  const d=node('details',undefined,a);node('summary','Seis estudos de valorações e usos',d);
  SARATI_VALORACOES.forEach(([title,status,desc,url])=>{
    const row=node('div',undefined,d);node('h4',title,row);node('strong',status,row);node('p',desc,row);fonteFicha(row,'Consultar a documentação',url);
  });
  const comp=node('details',undefined,a);node('summary','Comparar sinais isolados da forma primitiva e tardia',comp);
  const chart=glyphGrid(comp);
  // Símbolos romanizados usados nas tabelas fonéticas do PDF: não ortografia inglesa.
  [['k',0x64,0x70],['g',0x65,0x74],['ch',0x23,0x68],['j',0x26,0x69],['s',0x69,0x6e],
   ['sh',0x70,0x201a],['th',0xb1,0x5c],['ng',0x54,0x51],['h',0xbe,0xcb]].forEach(([sound,early,late])=>{
      const card=node('span',undefined,chart);card.className='al-glyph';node('strong',sound,card);
      const glyph=node('span',String.fromCodePoint(early,32,late),card);glyph.className='al-sarati-glyph';
      node('small','Primitiva / tardia',card);
   });
  node('p','Os valores escolhidos ilustram diferenças, sem excluir alógrafos. Consulte o PDF original disponível para baixar no painel anterior; os termos ch, sh, th e ng são rótulos romanizados do autor da fonte.',comp);
  fonteFicha(a,'Classificação das valorações — Amanyë Tenceli','https://at.boktypografen.se/sarati_valuations.htm');
  fonteFicha(a,'Direções, alinhamento e uso gnômico','https://at.boktypografen.se/sarati.htm');
  fonteFicha(a,'Referências dos manuscritos R1–R23','https://at.boktypografen.se/references.htm');
}
function tengwarHistorica(){
  const a=entry('Tengwar — modos históricos e manuscritos',['O Atlas implementa três motores e cinco seleções de idioma. Outros modos de escrita são registrados abaixo como consulta, sem fingir que um motor de Sindarin serve para todos.']);
  const items=[
    ['Modo clássico (Quenya)','Transcritor no Atlas','Vogais marcadas junto à consoante anterior; variantes de h e r em diferentes fases.','https://at.boktypografen.se/teng_quenya.htm'],
    ['Modo geral','Transcritor no Atlas: Sindarin, inglês e Língua Negra','Também há testemunhos de Quenya, Adûnaic, inglês antigo, Latim e Westron com convenções específicas que não são implementadas como novos modos aqui.','https://at.boktypografen.se/teng_general.htm'],
    ['Modo de Beleriand','Transcritor no Atlas','Sindarin de escrita plena: as vogais têm letras próprias.','https://at.boktypografen.se/teng_beleriand.htm'],
    ['Quanta Sarme','Consulta documental','Escrita plena associada a estudiosos; atribuição de alguns manuscritos ainda incerta.','https://at.boktypografen.se/teng_modes.htm'],
    ['Convenção tardia / Westron','Consulta documental','Escrita plena, variantes regionais e cronológicas; manuscritos em inglês representam a língua comum.','https://at.boktypografen.se/teng_later.htm'],
    ['Alfabeto Qenya (experimental)','Consulta documental','Fase anterior à publicação de O Senhor dos Anéis; a relação com a cronologia interna de Arda não é segura. Não é o modo clássico de Quenya.','https://at.boktypografen.se/teng_modes.htm']
  ];
  const list=node('details',undefined,a);node('summary','Seis famílias de modos — detalhes e fontes',list);
  items.forEach(([title,status,desc,url])=>{
    const row=node('div',undefined,list);node('h4',title,row);node('strong',status,row);node('p',desc,row);fonteFicha(row,'Consultar modo e amostras',url);
  });
  fonteFicha(a,'Inventário de manuscritos de Tolkien (DTS) — Mellonath Daeron','https://forodrim.org/daeron/mdtci.html');
  fonteFicha(a,'Nomes dos tengwar — Amanyë Tenceli','https://at.boktypografen.se/teng_names.htm');
}
