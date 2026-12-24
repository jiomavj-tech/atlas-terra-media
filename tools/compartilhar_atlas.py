"""Inclui o compartilhamento do Atlas, sem bibliotecas externas."""
from pathlib import Path

path = Path('index.html')
html = path.read_bytes()
if b'id="atlas-share-script"' in html:
    print('Compartilhamento já integrado.')
    raise SystemExit(0)

def replace_once(old, new):
    global html
    old, new = old.encode(), new.encode()
    assert html.count(old) == 1, old[:100]
    html = html.replace(old, new, 1)

svg = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7.7 10.4l8.6-5.1M7.7 13.6l8.6 5.1"/><circle cx="5" cy="12" r="3"/><circle cx="19" cy="4" r="3"/><circle cx="19" cy="20" r="3"/></svg>'
def button(id):
    return '<button type="button" id="'+id+'" class="atlas-share" aria-label="Compartilhar Atlas" title="Compartilhar Atlas">'+svg+'</button>'

anchor = '<div id="atlasHomeGraph" aria-label="Teia completa da Terra-média em esfera">'
replace_once(anchor, '<div id="atlasShareHeader"><h2>Atlas da Terra-média</h2>'+button('atlasShareHome')+'</div>\n'+anchor)
style = '''<style id="atlas-share-css">
#atlasShareHeader{display:flex;align-items:center;justify-content:space-between;gap:10px;border-bottom:1px solid #5c5236;padding:4px 0 8px}
#atlasShareHeader h2{margin:0!important;font-size:clamp(19px,5vw,27px)!important;line-height:1.2}
#atlasShareHeader .atlas-share,#atlasUxTop .atlas-share{display:inline-flex;align-items:center;justify-content:center;flex:0 0 48px;width:48px;height:48px;min-width:48px;min-height:48px;padding:0!important;border:1px solid #a98b54;background:#18372e;color:#f1e2bb;border-radius:12px;touch-action:manipulation}
.atlas-share svg{display:block;width:24px;height:24px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;pointer-events:none}
.atlas-share svg path{fill:none;stroke:currentColor;stroke-width:1.8}
.atlas-share svg circle{fill:#18372e;stroke:currentColor;stroke-width:1.8}
#atlasShareFeedback{position:fixed;bottom:85px;left:50%;transform:translateX(-50%);padding:10px 14px;background:#213d31;border:1px solid #b99b61;border-radius:10px;color:#fff4d6;z-index:10015;max-width:85vw;text-align:center}
#atlasShareFeedback[hidden]{display:none!important}
</style>'''
script = '''<script id="atlas-share-script">
(()=>{'use strict';
const URL_PUBLICA='https://jiomavj-tech.github.io/atlas-terra-media/';
const data={title:'Atlas da Terra-média',text:'Conheça o Atlas da Terra-média: explore personagens, mapas e histórias de Tolkien!',url:URL_PUBLICA};
const top=document.getElementById('atlasUxTop');
if(top)top.insertAdjacentHTML('beforeend',BUTTON);
const feedback=document.createElement('div');
feedback.id='atlasShareFeedback';feedback.setAttribute('role','status');feedback.hidden=true;document.body.append(feedback);
let timer;
function aviso(texto){feedback.textContent=texto;feedback.hidden=false;clearTimeout(timer);timer=setTimeout(()=>feedback.hidden=true,3000)}
async function compartilhar(){
  if(typeof navigator.share==='function'){
    try{await navigator.share(data);return}catch(e){if(e&&e.name==='AbortError')return}
  }
  if(navigator.clipboard&&typeof navigator.clipboard.writeText==='function'){
    try{await navigator.clipboard.writeText(URL_PUBLICA);aviso('Link do Atlas copiado!');return}catch(e){}
  }
  window.prompt('Copie o link do Atlas para compartilhar:',URL_PUBLICA);
}
['atlasShareHome','atlasShareTop'].forEach(id=>{const b=document.getElementById(id);if(b)b.addEventListener('click',compartilhar)});
})();
</script>'''.replace('BUTTON',repr(button('atlasShareTop')))
# O estilo vai no cabeçalho: no fim do arquivo ele só chegava depois de ~16 MB,
# e o ícone aparecia gigante (três bolas pretas) enquanto o Atlas carregava.
replace_once('</head>',style+'\n</head>')
replace_once('</body></html>',script+'\n</body></html>')
path.write_bytes(html)
print('Compartilhamento integrado.')
