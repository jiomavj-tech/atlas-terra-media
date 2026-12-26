"""Mantém a introdução curta e recolhe as informações gerais do leitor."""
from pathlib import Path
import re
P=Path(__file__).resolve().parents[2]/'index.html'
s=P.read_text(encoding='utf-8')
if 'id="atlasFeAbout"' not in s:
    first='Estudos independentes sobre Tolkien em diálogo com a tradição católica.'
    last='Os estudos contêm spoilers.'
    match=re.search(r'<p>'+re.escape(first)+r' (.*?) '+re.escape(last)+r'</p>',s)
    assert match and 'Cultura nerd' in match[1] and 'Vaticano em 1995' in match[1]
    new=f'<p id="atlasFeIntro" class="af-intro">{first} <span class="af-ref">{last}</span></p>\n<details id="atlasFeAbout"><summary>Sobre os estudos</summary><p>{match[1]}</p></details>'
    s=s[:match.start()]+new+s[match.end():]
    old='<style id="atlas-fe-css">'
    css='\n#atlasFeDialog .af-intro{margin:8px 0 2px}#atlasFeAbout{margin:0 0 8px}#atlasFeAbout summary{cursor:pointer;color:#e9c77d;font-size:.9rem;padding:6px 0;min-height:32px;box-sizing:border-box}#atlasFeAbout p{margin:4px 0 8px;font-size:.9rem;line-height:1.5}\n'
    assert s.count(old)==1
    s=s.replace(old,old+css,1)
    old='function showStudy(i){if(i<0||i>=found.length)return;selected=i;'
    new="function showStudy(i){if(i<0||i>=found.length)return;by('atlasFeAbout').open=false;selected=i;"
    assert s.count(old)==1
    s=s.replace(old,new,1)
    old="tab('studies');if(!dlg.open)dlg.showModal()"
    new="tab('studies');if(!dlg.open){by('atlasFeAbout').open=false;dlg.showModal()}"
    assert s.count(old)==1
    s=s.replace(old,new,1)
assert s.count('id="atlasFeAbout"')==1
P.write_text(s,encoding='utf-8')
print('Introdução compacta, explicação recolhida e abertura de fichas sem repetição.')
