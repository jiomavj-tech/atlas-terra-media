"""Testa a 12.58 a 12.72: mapa 3D mais nítido e de perto, lugares novos. Uso: python tools/teste_mapa_3d_nitido.py

Confere nos dados: as 35 regiões com textura dobrada em imagens/relevo/ (nome com a impressão digital),
Cair Andros no Anduin e fora do Portão Negro, zoom 14x fora dos lugares, ajuda que some e o sw.js guardando
as texturas. No navegador (servido por http, como no GitHub Pages): o relevo liga sem erro, o zoom de fora
vai a 14x e, perto do Condado, o motor pede a textura dobrada.
"""
import base64, hashlib, http.server, json, re, struct, sys, threading, zlib
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
falhas = []


def confere(c, m):
    print(("OK   " if c else "FALHA") + " — " + m)
    if not c:
        falhas.append(m)


def png_rgb(b64):
    """Lê um PNG RGB de 8 bits (sem bibliotecas de imagem): devolve largura, altura e as linhas de bytes."""
    raw = base64.b64decode(b64); pos = 8; w = h = 0; dat = b""
    while pos < len(raw):
        n, typ = struct.unpack(">I4s", raw[pos:pos + 8]); chunk = raw[pos + 8:pos + 8 + n]; pos += 12 + n
        if typ == b"IHDR": w, h, bd, ct = struct.unpack(">IIBB", chunk[:10]); assert bd == 8 and ct == 2
        elif typ == b"IDAT": dat += chunk
    dat = zlib.decompress(dat); st = w * 3; rows = []; prev = bytearray(st); k = 0
    for _ in range(h):
        f = dat[k]; line = bytearray(dat[k + 1:k + 1 + st]); k += 1 + st
        for i in range(st):
            a = line[i - 3] if i >= 3 else 0; b = prev[i]; c = prev[i - 3] if i >= 3 else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                pp = a + b - c; pa, pb, pc = abs(pp - a), abs(pp - b), abs(pp - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line)); prev = line
    return w, h, rows


s = (RAIZ / "index.html").read_text(encoding="utf-8")
dets = []
for sid in re.findall(r'<script id="atlas-detail-([^"]+)"', s):
    a = s.find('<script id="atlas-detail-%s"' % sid); a = s.find('>', a) + 1; b = s.find('</script>', a)
    body = s[a:b]; d = json.loads(body[body.find('push(') + 5:body.rfind(')')]); d["sid"] = sid; dets.append(d)
confere(len(dets) == 35, f"35 lugares de perto, com o Passo Alto, Annúminas e Erech ({len(dets)})")
an = [d for d in dets if d["sid"] == "annuminas"]
confere(bool(an) and an[0]["rect"] == [214, 134, 249, 174], "Annúminas e o lago em 3D, sem encostar em Fornost")
er = [d for d in dets if d["sid"] == "erech"]
toca = [d["sid"] for d in dets if er and d["sid"] != "erech" and not (d["rect"][2] < er[0]["rect"][0] or d["rect"][0] > er[0]["rect"][2] or d["rect"][3] < er[0]["rect"][1] or d["rect"][1] > er[0]["rect"][3])]
pedra = er and any(m[0] == "blobA" and abs(m[1] - 503) < 0.5 and abs(m[2] - 584) < 0.5 for m in er[0]["models"])
confere(bool(er) and not toca and pedra and "ColinaErech:[" in s and "SaidaSendas:[" in s and "erech:{title:'A Passagem da Companhia Cinzenta'" in s,
        f"Erech em 3D com a Pedra, sem encostar em outro lugar, e a rota da Companhia Cinzenta {toca}")
confere("// lugares que eram só nome" in s and all(("P." + k) in s for k in ["PedraErech", "Tharbad", "Rhosgobel", "Linhir", "Calembel"]), "construções nos lugares que eram só nome")
th = [d for d in dets if d["sid"] == "thranduil"]
confere(bool(th) and not any(m[0] == "boxA" and m[3] == 0.3 and m[4] == 0.05 for m in th[0]["models"]) and not any(m[0] == "tree_big" for m in th[0]["models"]), "Thranduil sem o bloco solto do portão e sem as árvores gigantes")
borda = [d["sid"] for d in dets if d["trees"] and sum(1 for t in d["trees"] if min(t[0] - d["rect"][0], d["rect"][2] - t[0], t[1] - d["rect"][1], d["rect"][3] - t[1]) < 0.4) > 0]
confere(not borda, f"árvores rareando até a borda dos lugares {borda}")
eng_ = s[s.index('<script id="atlas-v86-relevo">'):]
hw, hh_, hrows = png_rgb(re.search(r"HM='data:image/png;base64,([A-Za-z0-9+/=]+)'", eng_).group(1))
def alt(i, j): r = hrows[j]; return (r[i * 3] * 256 + r[i * 3 + 1]) / 65535 * 1.25 - 0.05
# Lago Longo (perto de 673,160) e Golfo do Lûn: a água fica na altura das margens, sem o degrau de antes
lago = [alt(int(673 / 984 * 491) + di, int(y / 877 * 437)) for di in (-1, 0, 1) for y in range(150, 172, 3)]
margem = [alt(int(x / 984 * 491), int(160 / 877 * 437)) for x in (664, 682)]
confere(min(lago) > 0.03 and max(margem) - min(lago) < 0.04, f"Lago Longo no nível das margens (água {min(lago):.3f}, margens {[round(m, 3) for m in margem]})")
# na costa, o salto entre a água e a terra (antes 0,21 em 99% dos pontos; só serras na beira do mar passam de 0,08)
saltos = sorted(abs(alt(i + 1, j) - alt(i, j)) for j in range(hh_) for i in range(hw - 1) if min(alt(i + 1, j), alt(i, j)) < 0.0 < max(alt(i + 1, j), alt(i, j)))
salto = saltos[int(len(saltos) * 0.99)]
confere(salto < 0.08, f"sem degrau entre a água e a terra no mapa de fundo (99% dos pontos da costa até {salto:.3f})")
# Lhûn entre as Montanhas Azuis (perto de 150,230): o leito fica baixo, num vale, e não sobe a serra
lhun = min(alt(int(x / 984 * 491), int(y / 877 * 437)) for x in range(140, 160) for y in range(228, 240))
confere(lhun < 0.12, f"o Lhûn corre num vale nas Montanhas Azuis (leito {lhun:.3f})")
confere("L1,L2=0.075,0.03" in (RAIZ / "tools/relevo/regioes/rauros.py").read_text(encoding="utf-8"), "abaixo de Rauros o rio fica na altura do Anduin de fora")
foz = alt(int(150 / 984 * 491), int(238 / 877 * 437))
confere(foz < 0.03, f"o Lhûn chega ao golfo quase no nível do mar ({foz:.3f})")
ardaseg = s[s.index('id="atlas-arda-script"'):]; ardaseg = ardaseg[:ardaseg.index('</script>')]
rel = s[s.index('<script id="atlas-v86-relevo">'):]; rel = rel[:rel.index('</script>')]
TR = json.loads(re.search(r'TREES=(\[\[.*?\]\])', rel).group(1))
lor = [d for d in dets if d["sid"] == "lothlorien"]
confere(sum(1 for t in TR if t[2] >= 0.6 and 470 < t[0] < 535 and 370 < t[1] < 440) > 100 and lor and len(lor[0]["trees"]) > 1500,
        "Lothlórien: floresta fechada, e a Floresta Dourada continua além do lugar com árvores douradas")
confere("varying float ed;" in rel and "gl.uniform1i(pD.u.tMap,0)" in rel, "na borda dos lugares, a cor passa para a conta do mapa de fora (sem linha reta)")
confere("NTREES" in rel and "const perto=k.dist<240" in rel and "const usados=new Set()" in rel, "a mata continua além da borda dos lugares de perto, com árvores do tamanho das dos lugares")
confere("GL_FRAGMENT_PRECISION_HIGH" in ardaseg and "(lon+104.0)/208.0" in ardaseg and "float hel=" in ardaseg and "float pk=smoothstep" in ardaseg and "varying vec3 o" in ardaseg, "globo de Arda: cor calculada em cada ponto, gelo do polo desenhado pelo globo, com placas soltas na borda e o Helcaraxë")
confere("hh[i]/(0.012*HS)" in s, "sem neblina de vale sobre o mar")
confere("FOGFIX" in s and "a[i]-hh[i]" in s, "a neblina não enche o buraco antigo do lago Vesperturvo")
pa = [d for d in dets if d["sid"] == "passo-alto"]
confere(bool(pa) and pa[0]["rect"] == [447, 214, 483, 250] and len(pa[0]["models"]) > 300, "Passo Alto em 3D, ao lado de Valfenda sem sobrepor")
ereb = [d for d in dets if d["sid"] == "erebor"]
a_ = s.index('id="atlas-arda-script"'); ard = s[s.index("const PL=[", a_):s.index("\n];", s.index("const PL=[", a_))]
falta_arda = [n for n in ["Númenor", "Meneltarma", "Andúnië", "Rómenna", "Pelóri", "Ezellohar", "Salões de Mandos", "Jardins de Lórien", "Avathar", "Utumno", "Hildórien"] if "'" + n + "'" not in ard]
confere(not falta_arda and ard.count("Fonte:") >= 11, f"nomes novos no globo de Arda, com fonte {falta_arda}")
pm = [d for d in dets if d["sid"] == "pantanos-mortos"]
confere(bool(pm) and pm[0]["rect"] == [571, 463, 618, 496], "os Pântanos Mortos vão até a descida de Emyn Muil")
confere(bool(ereb) and "VISTA_ABRIR" in s and "Erebor:[669.6,127.4" in s, "o Erebor abre pelo vale do Portão da Frente")
confere("function fogTex(" in s and s.count("texture2D(tFog") == 2, "neblina nos vales, no mapa de fora e nos lugares de perto")
confere(s.count("varying vec3 vv;") == 4 and s.count("reflect(-sun,Nw)") == 2, "brilho na água no mapa de fora e nos lugares de perto")
confere('id="m3Nomes"' in s and "m3-sem-nomes" in s, "botão para esconder e mostrar os nomes")
confere("land(k,12)" in s and "P.CarnDum||P.Angmar" in s and "z+42,2.6,0,6,BLACK" not in s, "Carn Dûm no lugar certo, sem a torre preta gigante")
confere("function tiltEff(" in s, "nas encostas a câmera olha mais de cima (Erebor)")
confere("faróis de Gondor acesos" in s, "faróis de Gondor acesos no mapa de fora")
confere(s.count("GL_OES_standard_derivatives") >= 4, "encostas íngremes desenhadas como rocha")
NOMES = ["Pântanos Mortos", "Colinas dos Trolls", "Última Ponte", "Trolls de pedra", "Velas dos Mortos", "Emyn Muil", "Ithilien",
         "Sarn Gebir", "Campos de Lis", "Passo Alto", "Tharbad", "Annúminas", "Torres Brancas",
         "Corredeiras de Sarn Gebir", "Penhasco da corda", "Gollum capturado", "Onde Isildur caiu", "Déagol acha o Anel", "Rio de Lis",
         "Borda de Emyn Muil", "Ravina de Gollum",
         "Durthang", "Isenmouthe", "Morgai", "Mar de Núrnen", "Estalagem Abandonada", "Rhosgobel", "Carn Dûm",
         "Baía Gelada de Forochel", "Foz do Anduin", "Linhir", "Calembel", "Travessias do Erui",
         "Trilha do Passo Alto", "Gigantes de pedra", "Caverna da tempestade", "Porta dos fundos", "Encosta de pedras soltas", "Clareira dos wargs", "Ruínas de Annúminas", "Lago Vesperturvo"]
pins = s[s.index("const PINS=["):s.index("];", s.index("const PINS=["))]
falta_nome = [n for n in NOMES if json.dumps(n, ensure_ascii=False) not in pins]
confere(not falta_nome, f"nomes novos da 12.59 e da 12.60 no mapa {falta_nome}")
sem_fonte = []
for n in NOMES:
    q = json.dumps(n, ensure_ascii=False)
    if q in pins and "Fonte:" not in pins[pins.index(q):pins.index(q) + 900].split("]")[0]: sem_fonte.append(n)
confere(not sem_fonte, f"cada nome novo diz a fonte nos livros {sem_fonte}")
ruins = []
for d in dets:
    f = RAIZ / d.get("texHi", "-")
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()[:10] not in f.name:
        ruins.append(d["sid"])
confere(not ruins, f"cada lugar tem a textura dobrada com a impressão digital certa {ruins}")
sobra = {p.name for p in (RAIZ / "imagens" / "relevo").glob("*.webp")} - {Path(d.get("texHi", "")).name for d in dets}
sobra = {n for n in sobra if not (n.startswith("beleriand-") and n in s)}  # Beleriand (12.95) usa os próprios arquivos
confere(not sobra, f"nenhuma textura dobrada sobrando na pasta {sorted(sobra)}")
P = dict((k, [float(v) for v in xy.split(",")]) for k, xy in re.findall(r"([A-Za-z0-9_]+):\[([^\]]*)\]", s[s.index("const P={Condado:") + 8:s.index("};", s.index("const P={Condado:"))]))
ca = P["CairAndros"]
mor = [d for d in dets if d["sid"] == "morannon"][0]["rect"]
confere(not (mor[0] <= ca[0] <= mor[2] and mor[1] <= ca[1] <= mor[3]), f"Cair Andros fora do Portão Negro {ca}")
confere(abs(ca[0] - 574.5) < 3 and abs(ca[1] - 543) < 3, f"Cair Andros no Anduin, ao norte de Osgiliath {ca}")
confere("return zFit*110;return zFit*14}" in s, "zoom fora dos lugares vai a 14x")
confere('id="atlas-m3-ajuda"' in s and "atlas-m3-ajuda-vista" in s, "a ajuda dos dedos some depois do primeiro toque")
confere("tGrain" in s and "grainTex()" in s, "grão fino de perto no chão")
sw = (RAIZ / "sw.js").read_text(encoding="utf-8")
confere("(?:retratos|relevo)" in sw, "o sw.js guarda as texturas dobradas no celular")


class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Calado, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/index.html" % srv.server_address[1]

with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    ctx = nav.new_context(viewport={"width": 400, "height": 860}, service_workers="block")
    pg = ctx.new_page()
    erros, pedidos = [], []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    falta = []
    pg.on("console", lambda m: erros.append(m.text[:200]) if m.type == "error" and "Failed to load resource" not in m.text else None)
    pg.on("response", lambda r: falta.append(r.url.rsplit("/", 1)[-1]) if r.status >= 400 and "/imagens/" in r.url else None)
    pg.on("request", lambda r: pedidos.append(r.url) if "/imagens/relevo/" in r.url else None)
    pg.goto(url + "#mapas-originais", wait_until="load", timeout=180000)
    pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    ok = False
    for i in range(60):
        ok = pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)")
        if ok: break
        if i == 10: pg.evaluate("document.getElementById('m3Relief')?.click()")
        pg.wait_for_timeout(1000)
    confere(ok, "o relevo 3D liga (os sombreadores novos compilam)")
    if ok:
        zf = pg.evaluate("AtlasMapa3D.zFit()")
        confere(not pg.evaluate("document.getElementById('m3Help').hidden"), "a ajuda aparece na primeira vez")
        pg.locator("#m3Stage").click(position={"x": 30, "y": 400})
        pg.wait_for_timeout(200)
        confere(pg.evaluate("document.getElementById('m3Help').hidden"), "a ajuda some depois do primeiro toque")
        pg.evaluate("c=>AtlasMapa3D.setCam(c)", {"x": 360, "y": 300, "z": zf * 40, "t": 48, "h": 0})
        pg.wait_for_timeout(600)
        pg.evaluate("AtlasMapa3D.render()")
        for _ in range(14):
            pg.locator("#m3In").click(); pg.wait_for_timeout(250)
        pg.wait_for_timeout(800)
        zz = pg.evaluate("AtlasMapa3D.cam().z")
        confere(zz > zf * 10 and zz <= zf * 14.01, f"fora dos lugares o zoom passa de 7x e para em 14x ({zz/zf:.1f}x)")
        r = [d for d in dets if d["sid"] == "condado"][0]["rect"]
        pg.evaluate("c=>AtlasMapa3D.setCam(c)", {"x": (r[0] + r[2]) / 2, "y": (r[1] + r[3]) / 2, "z": zf * 60, "t": 50, "h": 0})
        for _ in range(12):
            pg.wait_for_timeout(700); pg.evaluate("AtlasMapa3D.render()")
            if any("condado-" in u for u in pedidos): break
        confere(any("condado-" in u for u in pedidos), f"perto do Condado o motor pede a textura dobrada ({[u.rsplit('/', 1)[-1] for u in pedidos]})")
    confere(not falta, f"nenhuma imagem faltando no servidor {falta[:3]}")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
srv.shutdown()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
