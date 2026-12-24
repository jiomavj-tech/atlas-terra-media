const variants=node('details',undefined,a);
node('summary','Variantes gráficas do modo geral',variants);
node('p','Opções do motor tengwarjs, não novos idiomas: algumas formas variam conforme os manuscritos. Inglês e Sindarin em modo geral permitem experimentar as marcas. A inscrição da Língua Negra conserva suas próprias convenções.',variants);
const avancadas={};
[
 ['reverseCurls','Inverter voltas de o/u'],
 ['swapDotSlash','Trocar sinais de e/i'],
 ['medialOre','Usar órë também antes de consoantes'],
 ['doubleNasalsWithTildeBelow','Nasais duplas com marca inferior'],
 ['duodecimal','Numerais em base 12']
].forEach(([key,title])=>{const text=node('label',undefined,variants);text.style.display='flex';text.style.gap='8px';text.style.alignItems='center';const c=node('input',undefined,text);c.type='checkbox';c.style.width='22px';c.style.minHeight='22px';c.id='alTwOpt_'+key;avancadas[key]=c;text.append(title);c.onchange=()=>go()});
const reference=node('a','Outros sistemas e modos documentados — Glǽmscribe (online)',variants);reference.href='https://glaemscrafu.jrrvf.com/english/glaemscribe.html';reference.target='_blank';reference.rel='noopener noreferrer';
