"""Importa questões integrais de uma tradução histórica, com créditos e licença da edição."""
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://www.gutenberg.org/ebooks/17611.txt.utf-8"
WANTED = {22:"Providência divina",44:"Origem das criaturas",45:"Criação",48:"Natureza do mal",49:"Causa do mal",50:"Natureza dos anjos",63:"Malícia dos anjos",75:"Natureza da alma humana",76:"União da alma com o corpo"}
OUT = Path(__file__).with_name("fe_biblioteca.json")

def main():
    if OUT.exists():
        saved=json.loads(OUT.read_text(encoding="utf-8"))
        if [q["number"] for q in saved["questions"]] == list(WANTED):
            assert all(len(q["text"])>2000 for q in saved["questions"])
            return
    req=Request(URL,headers={"User-Agent":"Atlas-Terra-Media educational source import"})
    with urlopen(req, timeout=60) as response:
        raw=response.read(8000001)
    assert 100000 < len(raw) < 8000001
    if OUT.exists():
        assert hashlib.sha256(raw).hexdigest()==saved["sha256"], "Edição de origem mudou; revisão necessária"
    original=raw.decode("utf-8-sig").replace("\r\n","\n")
    start=re.search(r"(?im)^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*\s*$",original)
    end=re.search(r"(?im)^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*\s*$",original)
    assert start and end and start.end()<end.start()
    content=original[start.end():end.start()]
    assert "Fathers of the English Dominican Province" in content
    marks=list(re.finditer(r"(?im)^[ \t]*QUESTION[ \t]+(\d+)[ \t]*$",content))
    questions=[]
    expected={22:4,44:4,45:8,48:6,49:3,50:5,63:9,75:7,76:8}
    for n,pt in WANTED.items():
        a=[m for m in marks if int(m.group(1))==n]
        b=[m for m in marks if int(m.group(1))==n+1]
        assert len(a)==len(b)==1, ("Cabeçalhos inesperados", n, len(a), len(b))
        assert a[0].start()<b[0].start()
        chunk=content[a[0].start():b[0].start()].strip()
        articles=[int(k) for k in re.findall(r"(?im)^[ \t]*[A-Z]+ ARTICLE[ \t]+\[I, Q\.[ \t]*"+str(n)+r",[ \t]*Art\.[ \t]*(\d+)\][ \t]*$",chunk)]
        assert len(chunk)>2000 and articles==list(range(1,expected[n]+1)), ("Artigos incompletos",n,articles)
        questions.append({"number":n,"pt":pt,"text":chunk})
    first=[m for m in marks if int(m.group(1))==1]
    assert len(first)==1
    credits=original[:first[0].start()+start.end()].strip()+"\n\n"+original[end.start():].strip()
    OUT.write_text(json.dumps({"source":URL,"sha256":hashlib.sha256(raw).hexdigest(),"credits":credits,"questions":questions},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":main()
