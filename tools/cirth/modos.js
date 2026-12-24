// Transcrição fonética Cirth: símbolos do Apêndice E, conforme as tabelas de referência.
const CIRTH_DAERON={p:1,b:2,f:3,v:4,h:54,m:6,mh:7,mb:7,t:8,d:9,th:10,dh:11,n:12,ch:13,j:14,sh:15,zh:16,nj:17,k:18,kh:20,g:19,gh:21,'ŋ':22,kw:23,gw:24,khw:25,ghw:26,ngw:27,nw:28,r:29,rh:30,l:31,lh:32,ng:33,s:34,ss:36,z:36,nd:38,i:39,y:39,u:42,'ú':43,w:44,'ü':45,e:46,'é':47,a:48,'á':49,o:50,'ó':51,'ö':52,'&':60};
const CIRTH_EREBOR={p:1,b:2,f:3,v:4,hw:5,m:6,mb:7,t:8,d:9,th:10,dh:11,r:12,ch:13,j:14,sh:15,zh:16,ks:17,k:18,g:19,kh:20,gh:21,n:22,kw:23,gw:24,khw:25,ghw:26,ngw:27,nw:28,l:31,nd:33,s:34,'ŋ':36,ng:37,ou:38,ow:38,i:39,y:40,hy:41,u:42,z:43,w:44,'ü':45,e:46,ee:47,a:48,aa:49,o:50,oo:51,'ö':52,h:54,'ə':55,'ʌ':56,ps:57,ts:58,'&':60};
const CIRTH_MODES={
  moria:['Angerthas Moria',CIRTH,'https://www.tolkiendil.com/langues/ecritures/cirth/angerthas_moria'],
  daeron:['Angerthas Daeron',CIRTH_DAERON,'https://www.tolkiendil.com/langues/ecritures/cirth/angerthas_daeron'],
  erebor:['Angerthas Erebor',CIRTH_EREBOR,'https://www.tolkiendil.com/langues/ecritures/cirth/angerthas_erebor']
};
function cirthModePanel(){
  const a=entry('Cirth — runas dos elfos e anões',['Três tradições de escrita, conforme as tabelas do Apêndice E. Informe os sons romanizados; o Atlas não converte automaticamente grafia em pronúncia, nem traduz para Khuzdul. No modo Erebor a tabela histórica inclui sons da língua representada por inglês. Os sinais não implementados são marcados.']);
  const mode=node('select',undefined,a);mode.id='alCirthMode';mode.setAttribute('aria-label','Modo de escrita Cirth');
  Object.entries(CIRTH_MODES).forEach(([v,[t]])=>{const o=node('option',t,mode);o.value=v});
  const input=node('input',undefined,a);input.id='alCirthInput';input.value='Balin';input.maxLength=120;input.setAttribute('aria-label','Texto para transcrever em Cirth');
  const samples=node('div',undefined,a);
  const result=node('p','',a);result.id='alCirthOutput';result.setAttribute('aria-live','polite');
  const visual=glyphGrid(a);visual.id='alCirthVisual';
  const chart=node('details',undefined,a);const summary=node('summary','Tabela de sinais mapeados',chart);const grid=glyphGrid(chart);
  const ref=node('a','Consultar tabela ilustrada documentada (online)',a);ref.target='_blank';ref.rel='noopener noreferrer';
  function convert(){
    const [title,map,url]=CIRTH_MODES[mode.value], c=cirth(input.value,map);
    result.textContent=c.result+(c.unknown.length?' — não mapeado: '+c.unknown.join(', '):'');cirthDraw(visual,c.result);
    ref.href=url;
  }
  function setup(){
    const [title,map]=CIRTH_MODES[mode.value];summary.textContent='Tabela de '+title;grid.replaceChildren();
    const groups={};Object.entries(map).forEach(([s,n])=>(groups[n]??=[]).push(s));Object.keys(groups).map(Number).sort((a,b)=>a-b).forEach(n=>numberGlyph(grid,n,groups[n].join(' / ')));
    samples.replaceChildren();
    const examples=mode.value==='moria'?['Balin','Fundinul','Uzbadk+hazaddûmu','Khazad-dûm']:mode.value==='daeron'?['Glamdring','Balin']:['Balin','Khazad-dûm'];
    examples.forEach(v=>{const b=node('button',v,samples);b.type='button';b.onclick=()=>{input.value=v;convert()}});
    convert();
  }
  input.addEventListener('input',convert);mode.addEventListener('change',setup);setup();
}
