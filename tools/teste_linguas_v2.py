"""Executa a regressão das quatro novas frentes linguísticas."""
import subprocess
import sys
for script in ('teste_linguas_estudos_v2.py','teste_linguas_adaptacoes.py','teste_escritas_historicas.py','teste_linguas_fontes_v2.py'):
    subprocess.run([sys.executable,'tools/'+script],check=True)
