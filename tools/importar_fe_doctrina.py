"""Importa o corpo integral do tratado em domínio público, separado por capítulos."""
import hashlib,json,re
from pathlib import Path
from urllib.request import Request,urlopen
from bs4 import BeautifulSoup
URL="https://ccel.org/ccel/augustine/doctrine.all.html"
OUT=Path(__file__).with_name("fe_doctrina.json")
EXPECTED=[40,42,37,31]

def check(data):
    sections=data["sections"]
    assert sections[0]["book"]==0 and len(sections[0]["text"])>2000
    for book,count in enumerate(EXPECTED,1):
        actual=[r for r in sections if r["book"]==book and r["chapter"]>0]
        assert [r["chapter"] for r in actual]==list(range(1,count+1)),(book,len(actual))
        assert all(len(r["text"])>80 for r in actual)
    assert len(sections)==155
    assert "these four books striven to depict" in sections[-1]["text"].lower()
    assert sum(len(r["text"]) for r in sections)>150000

def main():
    if OUT.exists():
        check(json.loads(OUT.read_text(encoding="utf-8")));return
    with urlopen(Request(URL,headers={"User-Agent":"Atlas-Terra-Media educational source import"}),timeout=60) as r:
        raw=r.read(6000001)
    assert 100000<len(raw)<6000001
    soup=BeautifulSoup(raw,"html.parser")
    for tag in soup(["script","style","noscript","template"]):tag.decompose()
    text=soup.get_text("\n",strip=True)
    assert "this etext is in the public domain" in " ".join(text.lower().split())
    pre=list(re.finditer(r"(?im)^[ \t]*Preface[ \t]*$",text))
    end=re.search(r"(?im)^[ \t]*End of\s*[-–—]\s*On Christian Doctrine[ \t]*$",text)
    assert pre and end
    text=text[pre[-1].start():end.start()].strip()
    books=list(re.finditer(r"(?im)^[ \t]*BOOK[ \t]+(I{1,3}|IV)\.?[ \t]*$",text))
    assert [m.group(1).upper() for m in books]==["I","II","III","IV"],[m.group(1) for m in books]
    sections=[{"book":0,"chapter":0,"title":"Prefácio","text":text[:books[0].start()].strip()}]
    for k,mark in enumerate(books):
        book=k+1
        chunk=text[mark.start():books[k+1].start() if k+1<len(books) else len(text)]
        chapters=list(re.finditer(r"(?im)^[ \t]*Chapter[ \t]+(\d+)\.?[ \t]*$",chunk))
        assert [int(m.group(1)) for m in chapters]==list(range(1,EXPECTED[k]+1)),(book,[m.group(1) for m in chapters])
        sections.append({"book":book,"chapter":0,"title":f"Livro {book} — introdução","text":chunk[:chapters[0].start()].strip()})
        for j,c in enumerate(chapters):
            n=int(c.group(1));body=chunk[c.start():chapters[j+1].start() if j+1<len(chapters) else len(chunk)].strip()
            sections.append({"book":book,"chapter":n,"title":f"Livro {book} — capítulo {n}","text":body})
    data={"source":URL,"edition":"J. F. Shaw, 1887","rights":"Public domain","sha256":hashlib.sha256(raw).hexdigest(),"sections":sections}
    check(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Tratado validado:",len(sections),"seções; 150 capítulos")
if __name__=="__main__":main()
