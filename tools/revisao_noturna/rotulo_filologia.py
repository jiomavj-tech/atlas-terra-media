"""Clarifica a área de filologia sem mudar a classificação das fichas."""
from pathlib import Path
P=Path(__file__).resolve().parents[2]/'index.html'
s=P.read_text(encoding='utf-8')
old='<option>Filologia</option>'
new='<option value="Filologia">Línguas e textos (Filologia)</option>'
if new not in s:
    assert s.count(old)==1
    s=s.replace(old,new,1)
assert s.count(new)==1
P.write_text(s,encoding='utf-8')
print('Rótulo de filologia esclarecido sem alterar o valor do filtro.')
