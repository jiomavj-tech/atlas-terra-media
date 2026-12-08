"""Importa o PDF integral do editor, preservando a edição e verificando identidade e licença."""
import base64
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request,urlopen

URLS=[
    "https://mdpi-res.com/d_attachment/religions/religions-11-00238/article_deploy/religions-11-00238-v2.pdf",
    "https://mdpi-res.com/d_attachment/religions/religions-11-00238/article_deploy/religions-11-00238.pdf",
    "https://www.mdpi.com/2077-1444/11/5/238/pdf?version=1590656964",
]
OUT=Path(__file__).with_name("fe_academico.json")

def validate(raw):
    assert raw.startswith(b"%PDF-") and 10000<len(raw)<5000000
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"source.pdf"
        p.write_bytes(raw)
        result=subprocess.check_output(["pdftotext","-layout",str(p),"-"]).decode("utf-8")
    pages=[p.strip() for p in result.split("\f") if p.strip()]
    text=" ".join(" ".join(pages).split()).lower()
    assert 8<=len(pages)<=12 and all(len(p)>150 for p in pages)
    assert "david russell mosley" in text and "toward a theology of the imagination" in text
    assert "10.3390/rel11050238" in text
    assert "creativecommons.org/licenses/by/4.0" in text or "creative commons attribution (cc by)" in text
    assert "references" in text
    return pages

def main():
    if OUT.exists():
        cached=json.loads(OUT.read_text(encoding="utf-8"))
        raw=base64.b64decode(cached["pdf"],validate=True)
        assert hashlib.sha256(raw).hexdigest()==cached["sha256"]
        assert validate(raw)==cached["pages"]
        return
    errors=[]
    for url in URLS:
        try:
            req=Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"application/pdf"})
            with urlopen(req,timeout=40) as r:
                raw=r.read(5000001)
            pages=validate(raw)
            OUT.write_text(json.dumps({"source":url,"doi":"10.3390/rel11050238","license":"CC BY 4.0","sha256":hashlib.sha256(raw).hexdigest(),"pdf":base64.b64encode(raw).decode("ascii"),"pages":pages},ensure_ascii=False)+"\n",encoding="utf-8")
            print("PDF integral validado:",len(pages),"páginas")
            return
        except Exception as e:
            errors.append(str(e))
    raise RuntimeError("Não foi possível validar o PDF do editor: "+repr(errors))

if __name__=="__main__":main()
