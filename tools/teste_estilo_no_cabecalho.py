"""Confere, sem navegador, que os estilos do Início chegam antes do conteúdo.

O index.html tem ~16 MB e o celular mostra o Início enquanto o resto ainda
carrega. Se o estilo de um elemento do Início estiver no fim do arquivo, esse
elemento aparece sem estilo por vários segundos (foi o caso do botão de
compartilhar na 12.51: um quadro verde com três bolas pretas).

Uso: python tools/teste_estilo_no_cabecalho.py [index.html]
Saída: código 0 se estiver tudo certo; 1 se achar problema.
"""
import re
import sys
from pathlib import Path

arquivo = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")
h = arquivo.read_text(encoding="utf-8")
fim_head = h.find("</head>")
ini = h.find('<section id="atlas-home"')
fim = h.find("</section>", ini)
ids_inicio = set(re.findall(r'\bid="([^"]+)"', h[ini:fim]))
classes_inicio = {c for g in re.findall(r'\bclass="([^"]+)"', h[ini:fim]) for c in g.split()}

problemas = []
for m in re.finditer(r"<style([^>]*)>(.*?)</style>", h, re.S):
    if m.start() < fim_head:
        continue
    nome = (re.search(r'id="([^"]+)"', m.group(1)) or [None, "sem id"])[1]
    for sel, decl in re.findall(r"([^{}]+)\{([^}]*)\}", m.group(2)):
        if "[hidden]" in sel or "display:none" in decl.replace(" ", ""):
            continue  # regras que só escondem não causam o defeito
        alvo = set(re.findall(r"#([A-Za-z][\w-]*)", sel)) & ids_inicio
        alvo |= set(re.findall(r"\.([A-Za-z][\w-]*)", sel)) & {"atlas-share"}
        if alvo:
            problemas.append(f"{nome}: {sel.strip()[:80]}")

if problemas:
    print("Estilos do Início que só chegam depois do conteúdo:")
    for p in problemas:
        print(" -", p)
    sys.exit(1)
print(f"OK — os estilos do Início estão no cabeçalho ({len(ids_inicio)} ids conferidos).")
