"""Etapa 5: tira os 190 retratos de dentro do index.html e grava cada um como arquivo
em imagens/retratos/. Os bytes de cada imagem são os mesmos (nada é recomprimido nem alterado).
O nome leva um pedaço da impressão digital (SHA-256) da imagem: se um retrato mudar,
o nome muda e o celular baixa o novo.

(A pasta retratos/ na raiz guarda os originais antigos e não é usada pelo app.)
O sw.js guarda os retratos no celular, então o Atlas continua abrindo sem internet.
As imagens que o mapa 3D lê pixel a pixel (relevo e regiões) continuam embutidas.

Uso: python tools/arquivo_leve/extrair_retratos.py
Pode rodar de novo: só tira os retratos que ainda estiverem embutidos.
"""
import base64
import hashlib
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ARQ = RAIZ / "index.html"
PASTA = RAIZ / "imagens" / "retratos"
PADRAO = re.compile(r'"image":"data:image/(webp|png);base64,([A-Za-z0-9+/=]+)"')


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "retrato"


def main():
    s = ARQ.read_text(encoding="utf-8")
    PASTA.mkdir(parents=True, exist_ok=True)
    partes, fim, n, usados = [], 0, 0, set()
    for m in PADRAO.finditer(s):
        k = s.rfind('"key":"', 0, m.start())
        assert k >= 0 and s.find('},{', k, m.start()) < 0, "retrato sem a chave do personagem"
        chave = s[k + 7:s.find('"', k + 7)]
        dados = base64.b64decode(m.group(2), validate=True)
        assert base64.b64encode(dados).decode() == m.group(2), "base64 fora do padrão"
        nome = f"{slug(chave)}-{hashlib.sha256(dados).hexdigest()[:10]}.{m.group(1)}"
        assert nome not in usados
        usados.add(nome)
        destino = PASTA / nome
        if destino.exists():
            assert destino.read_bytes() == dados, f"{nome} já existe com outro conteúdo"
        else:
            destino.write_bytes(dados)
        partes += [s[fim:m.start()], f'"image":"imagens/retratos/{nome}"']
        fim = m.end()
        n += 1
    if not n:
        print("nenhum retrato embutido; nada a fazer")
        return
    s = "".join(partes) + s[fim:]
    velho = "p.image?.startsWith('data:image/webp;')"
    if velho in s:
        assert s.count(velho) == 1
        s = s.replace(velho, "(p.image?.startsWith('data:image/webp;')||p.image?.startsWith('imagens/retratos/'))")
    ARQ.write_text(s, encoding="utf-8")
    print(f"{n} retratos gravados em imagens/retratos/; index.html com {len(s.encode()) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
