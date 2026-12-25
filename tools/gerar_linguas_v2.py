"""Integra as quatro frentes linguísticas, preservando o restante do Atlas."""
import subprocess
import sys
for script in ('linguas_estudos_v2.py','linguas_adaptacoes.py','linguas_escritas_historicas.py','linguas_fontes_v2.py'):
    subprocess.run([sys.executable,'tools/'+script],check=True)
