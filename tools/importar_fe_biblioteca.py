"""Importa questões integrais de uma tradução histórica, com créditos e licença da edição."""
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://www.gutenberg.org/ebooks/17611.txt.utf-8"
WANTED = {22:"Providência divina",44:"Origem das criaturas",45:"Criação",48:"Natureza do mal",49:"Causa do mal"}
OUT = Path(__file__).with_name("fe_biblioteca.json")

def main():
    if OUT.exists():
        saved=json.loads(OUT.read_text(encoding="utf-8"))
        assert [q["number"] for q in saved["questions"]] == list(WANTED)
        assert all(len(q["text"])>2000 for q in saved["questions"])
        return
    req=Request(URL,headers={"User-Agent":"Atlas-Terra-Media educational source import"})
    with urlopen(req, timeout=60) as response:
        raw=response.read(8000001)
    assert 100000 < len(raw) < 8000001
    original=raw.decode("utf-8-sig").replace("\r\n","\n")
    start=re.search(r"(?im)^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*\s*$",original)
    end=re.search(r"(?im)^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*\s*$",original)
    assert start and end and start.end()<end.start()
    content=original[start.end():end.start()]
    assert "Fathers of the English Dominican Province" in content
    marks=list(re.finditer(r"(?m)^QUESTION\s+(\d+)\s*$",content))
    assert len(marks)==119 and [int(x.group(1)) for x in marks]==list(range(1,120))
    questions=[]
    for i,mark in enumerate(marks):
        n=int(mark.group(1))
        if n not in WANTED: continue
        chunk=content[mark.start():marks[i+1].start()].strip()
        assert len(chunk)>2000 and re.search(r"\[I, Q\. "+str(n)+r", Art\. 1\]",chunk)
        questions.append({"number":n,"pt":WANTED[n],"text":chunk})
    credits=original[:marks[0].start()+start.end()].strip()+"\n\n"+original[end.start():].strip()
    OUT.write_text(json.dumps({"source":URL,"sha256":hashlib.sha256(raw).hexdigest(),"credits":credits,"questions":questions},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":main()
