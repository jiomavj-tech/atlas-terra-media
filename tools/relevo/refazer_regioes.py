"""Refaz os 28 lugares de perto do mapa 3D e guarda no Atlas (v12.58).

Cada lugar roda duas vezes, com o mesmo gerador (é tudo determinístico):
  1) resolução normal  -> relevo, textura leve, construções e árvores, embutidos no index.html
  2) resolução dobrada -> só a textura, em imagens/relevo/<lugar>-<impressão>.webp
O motor 3D usa a textura dobrada só no lugar mais perto da câmera, quando se chega perto,
e volta para a leve se a imagem não abrir (por exemplo, aberto direto do arquivo, sem servidor).

Uso:  python3 tools/relevo/refazer_regioes.py            (precisa de numpy, opencv, scipy, pillow)
      python3 tools/relevo/refazer_regioes.py --so-gerar (não mexe no index.html)
      python3 tools/relevo/refazer_regioes.py --so=erebor,moria   (refaz só esses lugares)
"""
import os, sys, json, glob, base64, hashlib, shutil, subprocess, re
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
INDEX = os.path.join(REPO, 'index.html')
ME = '/tmp/claude-0/me/'
LIB = '/tmp/claude-0/lib/'
SAIDA = '/tmp/claude-0/refazer/'
PASTA_HI = os.path.join(REPO, 'imagens', 'relevo')

# os 4 lugares mais antigos têm gerador próprio (escrevem na pasta atual)
# lugares criados depois da 12.58: nome do arquivo de saída -> (identificador no index.html, nome mostrado)
NOVOS = {'pantanos': ('pantanos-mortos', 'Pântanos Mortos'), 'trolls': ('colinas-trolls', 'Colinas dos Trolls'),
         'emynmuil': ('emyn-muil', 'Emyn Muil e Sarn Gebir'), 'lis': ('campos-lis', 'Campos de Lis'), 'passo': ('passo-alto', 'Passo Alto'), 'annuminas': ('annuminas', 'Annúminas'), 'erech': ('erech', 'Erech e o vale do Morthond')}
# lugares cujo retângulo mudou: nome do arquivo de saída -> retângulo antigo (para achar o lugar no index.html)
MUDOU_RET = {'moria': (420, 348, 462, 384)}
ESPECIAIS = {'desenhar_condado.py': 'shire', 'desenhar_minas_tirith.py': 'mt',
             'desenhar_valfenda.py': 'vf', 'desenhar_montanha_perdicao.py': 'md'}

# Nos geradores especiais, os desfoques grandes da textura (sombra, oclusão, manchas) são em pixels;
# com a resolução dobrada eles precisam dobrar também, senão o desenho muda de cara.
# Desfoques pequenos (antisserrilhado) ficam como estão, para a textura sair mais nítida.
ENVOLTORIO = r'''
import os, sys, runpy, cv2
M = float(os.environ.get('ATLAS_PX_MULT', '1'))
if M != 1:
    _gb = cv2.GaussianBlur
    def GB(a, k, s, *r, **kw):
        try:
            if s >= 2.5 and min(a.shape[:2]) > 600: s = s * M
        except Exception: pass
        return _gb(a, k, s, *r, **kw)
    cv2.GaussianBlur = GB
sys.argv = [sys.argv[1]]
runpy.run_path(sys.argv[0], run_name='__main__')
'''


def preparar():
    """Mapas de base (gerados do zero se faltarem) e a biblioteca reg.py no lugar que os scripts esperam."""
    if not os.path.exists(ME + 'height_hi.png'):
        os.makedirs(ME, exist_ok=True)
        for s in ('desenhar_terra_media.py', 'assar_terra_media.py'):
            subprocess.run([sys.executable, os.path.join(AQUI, s)], cwd=ME, check=True)
    os.makedirs(LIB, exist_ok=True)
    shutil.copy(os.path.join(AQUI, 'regioes', 'reg.py'), LIB + 'reg.py')


def rodar(script, mult):
    nome = os.path.basename(script)
    out = os.path.join(SAIDA, 'x%d' % mult, nome[:-3])
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, ATLAS_PX_MULT=str(mult), ATLAS_OUT=out)
    env['ATLAS_RNG_PONTO'] = os.path.join(SAIDA, 'x1', nome[:-3], 'sorteio.pkl')
    if nome in ESPECIAIS:
        cmd = [sys.executable, '-c', ENVOLTORIO, script]
    else:
        cmd = [sys.executable, script]
    r = subprocess.run(cmd, cwd=out, env=env, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(nome + ' x%d\n' % mult + r.stderr[-2000:])
    js = [j for j in glob.glob(out + '/*.json')]
    assert len(js) == 1, (nome, js)
    return out, os.path.basename(js[0])[:-5]


def detalhes(s):
    E = {}
    for sid in re.findall(r'<script id="atlas-detail-([^"]+)"', s):
        a = s.find('<script id="atlas-detail-%s"' % sid); a = s.find('>', a) + 1; b = s.find('</script>', a)
        body = s[a:b]; d = json.loads(body[body.find('push(') + 5:body.rfind(')')])
        E[tuple(d['rect'])] = (sid, d)
    return E



def rarear(trees, rect):
    """v12.67: as árvores de cada lugar paravam de uma vez na borda do retângulo, e a mata aparecia como um
    quadrado de árvores posto em cima do mapa. Aqui elas vão rareando nas últimas 8 unidades até a borda (a escolha
    de quais ficam vem da posição, então refazer dá sempre o mesmo resultado)."""
    x0, y0, x1, y1 = rect; out = []
    for t in trees:
        d = min(t[0] - x0, x1 - t[0], t[1] - y0, y1 - t[1])
        k = max(0.0, min(1.0, (d - 0.4) / 7.6)); k = k * k * (3 - 2 * k)
        h = (int(abs(t[0]) * 7919 + abs(t[1]) * 104729) % 1000) / 1000.0
        if h < k: out.append(t)
    return out

def main():
    so_gerar = '--so-gerar' in sys.argv
    preparar()
    scripts = sorted(f for f in glob.glob(os.path.join(AQUI, 'regioes', '*.py'))
                     if not os.path.basename(f).startswith(('reg.py', 'integrar')))
    scripts += [os.path.join(AQUI, f) for f in ESPECIAIS]
    assert len(scripts) >= 28, len(scripts)
    so = [a[5:].split(',') for a in sys.argv if a.startswith('--so=')]
    if so:
        scripts = [f for f in scripts if os.path.basename(f)[:-3] in so[0]]
        assert len(scripts) == len(so[0]), ('lugar não achado', so[0])
        for f in scripts:
            for m in ('x1', 'x2'):
                d = os.path.join(SAIDA, m, os.path.basename(f)[:-3])
                if os.path.exists(d): shutil.rmtree(d)
    elif os.path.exists(SAIDA): shutil.rmtree(SAIDA)
    with ThreadPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 1))) as ex:
        lo = list(ex.map(lambda f: rodar(f, 1), scripts))
        hi = list(ex.map(lambda f: rodar(f, 2), scripts))
    s = open(INDEX, encoding='utf-8').read()
    E = detalhes(s)
    os.makedirs(PASTA_HI, exist_ok=True)
    total_hi = 0
    for (dl, n), (dh, nh) in zip(lo, hi):
        J = json.load(open(os.path.join(dl, n + '.json')))
        Jh = json.load(open(os.path.join(dh, nh + '.json')))
        # a textura dobrada só serve se o desenho for o mesmo (mesmas construções nos mesmos lugares)
        # (nos geradores das regiões a textura é gravada antes das construções serem sorteadas, então a ordem do
        # sorteio depois dela não importa; no Condado, onde os jardins são pintados nas casas, um ponto de sorteio
        # garante as mesmas casas)
        casas = lambda L: [m for m in L if m[0] in ('smial', 'house', 'bigsmial')]
        if n == 'shire' and casas(Jh['models']) != casas(J['models']):
            raise RuntimeError('Condado: casas diferentes na resolução dobrada')
        if tuple(J['rect']) in E:
            sid, d = E[tuple(J['rect'])]
        elif n in MUDOU_RET and MUDOU_RET[n] in E:
            sid, d = E[MUDOU_RET[n]]
        else:
            sid, nome = NOVOS[n]; d = {'name': nome}
        b64 = lambda f, t: 'data:image/' + t + ';base64,' + base64.b64encode(open(f, 'rb').read()).decode()
        hib = open(os.path.join(dh, nh + '_tex.webp'), 'rb').read()
        nomehi = 'imagens/relevo/%s-%s.webp' % (sid, hashlib.sha256(hib).hexdigest()[:10])
        total_hi += len(hib)
        novo = {'name': d['name'], 'rect': J['rect'],
                'hm': b64(os.path.join(dl, n + '_h.png'), 'png'),
                'tex': b64(os.path.join(dl, n + '_tex.webp'), 'webp'),
                'texHi': nomehi,
                'models': J['models'], 'trees': rarear(J['trees'], J['rect']), 'tops': J.get('tops', d.get('tops', []))}
        print('%-20s modelos %4d  árvores %5d  textura dobrada %4d KB' % (sid, len(J['models']), len(J['trees']), len(hib) // 1024))
        if so_gerar: continue
        for velho in glob.glob(os.path.join(PASTA_HI, sid + '-*.webp')): os.remove(velho)
        open(os.path.join(REPO, nomehi), 'wb').write(hib)
        tag = ('<script id="atlas-detail-%s">window.ATLAS_DETAILS=window.ATLAS_DETAILS||[];window.ATLAS_DETAILS.push(' % sid
               + json.dumps(novo, separators=(',', ':'), ensure_ascii=False) + ');</script>')
        k = '<script id="atlas-detail-%s">' % sid
        if k in s:
            i = s.index(k); j = s.index('</script>', i) + 9; s = s[:i] + tag + s[j:]
        else:
            s = s.replace('<script id="atlas-v86-relevo">', tag + '\n<script id="atlas-v86-relevo">', 1)
    print('texturas dobradas: %.1f MB' % (total_hi / 1e6))
    # os nomes de perto seguem o desenho: se uma marca mudou um pouco de lugar (água redesenhada), o nome vai junto
    i = s.index('const P={Condado:'); j = s.index('};', i); bloco = s[i:j]; mud = 0
    for dl, n in lo:
        for k, (x, y) in json.load(open(os.path.join(dl, n + '.json'))).get('places', {}).items():
            m = re.search(r'([{,])' + re.escape(k) + r':\[([^\]]*)\]', bloco)
            if not m: continue
            novo = '%s%s:[%s,%s]' % (m.group(1), k, ('%g' % x), ('%g' % y))
            if m.group(0) != novo:
                bloco = bloco[:m.start()] + novo + bloco[m.end():]; mud += 1
    s = s[:i] + bloco + s[j:]
    print('nomes de perto ajustados:', mud)
    if not so_gerar:
        open(INDEX, 'w', encoding='utf-8').write(s)
        print('index.html: %.2f MB' % (len(s.encode()) / 1e6))


if __name__ == '__main__':
    main()
