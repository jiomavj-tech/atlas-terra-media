"""Testa estudos e léxico histórico no Atlas 100% offline, tamanhos Android."""
from pathlib import Path
import re
import os
import json
from playwright.sync_api import sync_playwright
file = Path('index.html').resolve()
html = file.read_text(encoding='utf-8')
rows = json.loads(re.search(r'<script id="atlas-lexico-dados"[^>]*>(.*?)</script>',html,re.S)[1])
new = json.loads(Path('tools/linguas_estudos_v2.json').read_text())
assert all(r in rows for r in new['verbetes'])
assert len({r[0] for r in rows}) >= 22
assert all(r[4] == 0 and r[5].startswith('https://eldamo.org/') for r in new['verbetes'])
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('ATLAS_TEST_CHROMIUM'))
    for w in (360,400):
        pg = browser.new_page(viewport={'width':w,'height':800})
        errors = []; pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.route('http*://**/*',lambda r:r.abort())
        pg.goto(file.as_uri())
        pg.locator('#atlasLinguasInicio').click()
        dialog=pg.locator('#atlasLinguas')
        result=dialog.locator('#alResultado')
        def tab(t):
            dialog.locator('#alTabs').get_by_role('button',name=t,exact=True).click()
        def has(t):
            assert t in result.inner_text(), (t,result.inner_text()[:600])
        tab('Gramática')
        has('31 de 31 estudos')
        for t in ('Plural por alteração interna','Possessivo: posição e sufixo','Os três casos nominais','Empréstimos não são flexões'):
            has(t)
        assert result.locator('a[href="https://eldamo.org/content/words/word-1317801541.html"]').is_visible()
        pg.locator('#alBusca').fill('Sindarin')
        has('7 de 31 estudos')
        tab('Conjugação'); has('17 de 17 estudos'); has('mamāta-'); has('hikallaba'); has('thrakatulûk')
        tab('Léxico')
        has('5891 verbetes')
        sel = result.get_by_role('combobox',name='Língua',exact=True)
        sel.select_option('eq')
        has('7 verbetes'); has('ailinon'); has('Manuscrito histórico')
        assert result.locator('a[href="https://eldamo.org/content/words/word-997311725.html"]').is_visible()
        result.get_by_role('checkbox').check(); has('0 verbetes')
        sel.select_option('g'); has('7 verbetes'); has('golma')
        sel.select_option('n'); has('6 verbetes'); has('ammarth')
        sel.select_option('ilk'); has('6 verbetes'); has('celon')
        tab('Tradução assistida')
        sel2=pg.locator('#alAssLinguas')
        sel2.select_option('g')
        assert not pg.locator('#alAssPublicado').is_checked()
        pg.locator('#alAssDirecao').select_option('el')
        pg.locator('#alAssTexto').fill('golma')
        pg.locator('#alAssConsultar').click()
        has('sabedoria'); has('manuscrito histórico de Tolkien')
        assert result.locator('a[href="https://eldamo.org/content/words/word-1218613309.html"]').is_visible()
        pg.locator('#alAssPublicado').check(); pg.locator('#alAssConsultar').click(); has('Sem correspondência exata')
        sel2.select_option('ilk')
        pg.locator('#alAssTexto').fill('celon')
        pg.locator('#alAssConsultar').click(); has('rio')
        pg.locator('#alAssTexto').fill('celon zzzzabc')
        pg.locator('#alAssConsultar').click(); has('Frase não localizada'); has('Sem correspondência exata')
        assert pg.evaluate('document.documentElement.scrollWidth') <= w+1
        assert pg.evaluate("document.querySelector('#atlasLinguas').scrollWidth<=document.querySelector('#atlasLinguas').clientWidth+1")
        assert not errors,errors
        pg.close()
        print(f'OK — {w}px offline: 31 gramática, 17 conjugação, filtros históricos e consulta com fontes.')
    browser.close()
