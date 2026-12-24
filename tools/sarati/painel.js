// Sarati Eldamar v2, Måns Björkman, 2004–2006; freeware, arquivos originais sem alterações.
// Uso de Qenya descrito em R17 (Parma Eldalamberon, conforme Amanyë Tenceli).
const SARATI_FONT='__SARATI_FONT__';
const SARATI_FONT_SEM='__SARATI_FONT_SEM__';
const SARATI_ZIP='__SARATI_ZIP__';
const SARATI_C={p:0x5a,t:0x22,ty:0xb1,c:0x23,k:0x23,qu:0x70,mb:0x5f,b:0x5f,nd:0x20ac,ndy:0xb3,ng:0x26,ngw:0x73,f:0x5c,s:0x178,th:0x178,hy:0xbd,h:0xcb,hw:0xba,v:0x61,r:0x46,y:0xbb,l:0x3f,w:0xb9,m:0x50,n:0xc0,ny:0x2030,'ñ':0x2b,nw:0x2c,mp:0x64,nt:0xaa,nty:0x201e,nc:0x2014,nqu:0x2dc,ts:0x67,st:0x76,sty:0x2026,x:0x79,ss:0xa6,ht:0xb2,hty:0x152,hl:0x41,hr:0x4a,d:0x25,g:0x26,gw:0x73,dy:0xb3};
const SARATI_V={a:0xd6,e:0xe8,i:0xd2,o:0xdc,u:0xde},SARATI_LONG={á:'a',é:'e',í:'i',ó:'o',ú:'u'};
function sarati(raw){
  let s=raw.normalize('NFC').toLowerCase().replace(/[äëö]/g,x=>({ä:'a',ë:'e',ö:'o'}[x])).replace(/qu/g,'q').replace(/iu|eu|au|ai|oi|ui/g,x=>x[0]+(x[1]==='u'?'w':'y')).replace(/q/g,'qu');
  let out=[],bad=[],afterConsonant=false;
  const keys=Object.keys(SARATI_C).sort((a,b)=>b.length-a.length);
  for(let i=0;i<s.length;){
    const x=s[i];
    if(/\s/.test(x)||/[.,;:!?-]/.test(x)){out.push(' ');i++;afterConsonant=false;continue;}
    let k=keys.find(k=>s.startsWith(k,i));
    let carrier=false,g,double=false;
    if(k){
      // b, d, dy, g e gw abreviam grupos quando precedidos de consoante, conforme a regra da fonte.
      if(['b','d','dy','g','gw'].includes(k)&&!afterConsonant){bad.push(k);out.push(' ');i+=k.length;continue;}
      g=SARATI_C[k];i+=k.length;
      if(k.length===1&&'tpcknmrl'.includes(k)&&s[i]===k){i++;double=true;}
    }else if(SARATI_V[x]||SARATI_LONG[x]){g=0xc8;carrier=true;}
    else{bad.push(x);out.push(' ');i++;afterConsonant=false;continue;}
    const v=s[i],mark=[];
    if(double)mark.push(0xf3);
    if(v in SARATI_V){if(v!=='a'||carrier)mark.push(SARATI_V[v]);i++;afterConsonant=false;}
    else if(v in SARATI_LONG){const a=SARATI_LONG[v];if(a!=='a'||carrier)mark.push(0xf2);mark.push(SARATI_V[a]);i++;afterConsonant=false;}
    else if(!carrier){mark.push(0xd3);afterConsonant=true;}
    out.push(String.fromCodePoint(g,...mark));
  }
  return {text:out.join(''),unsupported:[...new Set(bad)]};
}
function saratiPanel(){
  if(!document.getElementById('atlasSaratiFont')){
    const style=node('style',undefined,document.head);style.id='atlasSaratiFont';
    style.textContent="@font-face{font-family:'Atlas Sarati';src:url(data:font/ttf;base64,"+SARATI_FONT+") format('truetype')}@font-face{font-family:'Atlas Sarati Sem';src:url(data:font/ttf;base64,"+SARATI_FONT_SEM+") format('truetype')}#atlasLinguas .al-sarati-render{font-family:'Atlas Sarati',serif;font-size:32px;line-height:1.9;white-space:pre-wrap;overflow-wrap:anywhere;background:#0f1f19;color:#f6dfa0;border:1px solid #6d6346;border-radius:10px;padding:12px;min-height:64px}#atlasLinguas .al-sarati-glyph{font-family:'Atlas Sarati',serif;font-size:28px;line-height:1.9}";
  }
  const a=entry('Sarati — escrita de Rúmil (Qenya, R17)',['Transcritor didático histórico, horizontal da esquerda para a direita, com e sem linha. Usa a descrição do uso de Qenya da década de 1920, adaptada à romanização moderna. Não é tradução, não inclui todos os valores de Sarati e não afirma fidelidade caligráfica integral. Pontuação é separada por espaços; caracteres sem regra são avisados.']);
  const mode=node('select',undefined,a);mode.id='alSaratiModo';mode.setAttribute('aria-label','Estilo horizontal Sarati');
  [['bar','Com linha'],['sem','Sem linha']].forEach(([key,label])=>{const o=node('option',label,mode);o.value=key;});
  const input=node('input',undefined,a);input.id='alSaratiTexto';input.maxLength=120;input.value='Quenya';input.setAttribute('aria-label','Texto romanizado para Sarati');
  const ex=node('div',undefined,a);['Quenya','Elen','Namárië','Aiya','Valar'].forEach(v=>{const b=node('button',v,ex);b.type='button';b.onclick=()=>{input.value=v;renderSarati()}});
  const result=node('div',undefined,a);result.id='alSaratiVisual';result.className='al-sarati-render';result.lang='und';result.setAttribute('aria-label','Transcrição gráfica Sarati');
  const status=node('p','',a);status.id='alSaratiStatus';status.setAttribute('aria-live','polite');
  function renderSarati(){
    const r=sarati(input.value);result.style.fontFamily=mode.value==='sem'?'Atlas Sarati Sem':'Atlas Sarati';
    result.textContent=r.text||'—';status.textContent=r.unsupported.length?'Não mapeado: '+r.unsupported.join(', ')+' — saída parcial.':'Sinais mapeados no modo histórico didático.';
  }
  mode.onchange=input.oninput=renderSarati;renderSarati();
  const chart=node('details',undefined,a);node('summary','Quadro de consoantes e vogais mapeadas',chart);const grid=glyphGrid(chart);
  Object.entries(SARATI_C).forEach(([name,code])=>{
    const card=node('span',undefined,grid);card.className='al-glyph';const span=node('span',String.fromCodePoint(code,0xd3),card);span.className='al-sarati-glyph';node('small',name,card);
  });
  Object.entries(SARATI_V).forEach(([name,code])=>{
    const card=node('span',undefined,grid);card.className='al-glyph';const span=node('span',String.fromCodePoint(0xc8,code),card);span.className='al-sarati-glyph';node('small',name+' (suporte)',card);
  });
  fonteFicha(a,'Referência linguística — Amanyë Tenceli, uso de Qenya','https://at.boktypografen.se/sarati_quenya.htm');
  fonteFicha(a,'Fonte Sarati Eldamar v2 — Måns Björkman, freeware','https://at.boktypografen.se/saratieldamar.htm');
  node('p','A fonte original e os arquivos que a acompanham são distribuídos sem modificações. Não vendê-los; consulte a documentação e as condições do autor.',a);
  const download=node('button','Baixar fonte original + documentação (ZIP)',a);download.type='button';
  download.onclick=()=>{const bytes=Uint8Array.from(atob(SARATI_ZIP),c=>c.charCodeAt(0));const url=URL.createObjectURL(new Blob([bytes],{type:'application/zip'}));const link=node('a',undefined,a);link.href=url;link.download='SaratiEldamar_2.zip';link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)};
}
