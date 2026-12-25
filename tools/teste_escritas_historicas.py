"""Validação isolada das extensões históricas offline em tela de celular."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
FILE=Path('index.html').resolve().as_uri()
with sync_playwright() as p:
    kwargs={}
    if os.getenv('ATLAS_CHROMIUM'):kwargs['executable_path']=os.environ['ATLAS_CHROMIUM']
    browser=p.chromium.launch(**kwargs)
    for width in (360,400):
        pg=browser.new_page(viewport={'width':width,'height':800})
        errors=[]
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.route('http*://**/*',lambda r:r.abort())
        pg.goto(FILE)
        pg.locator('#atlasLinguasInicio').click()
        dialog=pg.locator('#atlasLinguas')
        dialog.locator('#alTabs').get_by_role('button',name='Escritas',exact=True).click()
        def check_font(name):
            assert pg.evaluate("async n=>(await document.fonts.load('32px \"'+n+'\"')).length",name)>=1,name
        pg.locator('#alCirthMode').select_option('moria')
        pg.locator('#alCirthInput').fill('hs')
        assert pg.locator('#alCirthOutput').inner_text()=='34 54'
        pg.locator('#alCirthMode').select_option('moria-alt')
        assert pg.locator('#alCirthOutput').inner_text()=='54 34'
        pg.locator('#alCirthInput').fill("h's")
        assert 'não mapeado' in pg.locator('#alCirthOutput').inner_text()
        comp=dialog.locator('details').filter(has_text='Comparar uma runa nas quatro variantes')
        comp.locator('summary').click()
        pg.locator('#alCirthComparar').select_option('34')
        comparison=pg.locator('#alCirthComparacao')
        assert comparison.locator('svg').count()==4
        assert 'Moria — variante h/s: s' in comparison.inner_text()
        pg.locator('#alTwModo').select_option('classical')
        pg.locator('#alTwTexto').fill('harma')
        before=pg.locator('.al-tw-out').inner_text()
        pg.locator('#alTwClassical summary').click()
        pg.locator('#alTwClassical_classicalH').check()
        assert pg.locator('.al-tw-out').inner_text()!=before
        pg.locator('#alTwClassical_harma').check()
        assert pg.locator('.al-tw-out').inner_text() not in ('','—')
        pg.locator('#alTwModo').select_option('beleriand')
        pg.locator('#alTwTexto').fill('13')
        before=pg.locator('.al-tw-out').inner_text()
        pg.locator('#alTwBeleriand summary').click()
        pg.locator('#alTwBeleriandBase').check()
        assert pg.locator('.al-tw-out').inner_text()!=before
        assert not pg.locator('#alTwClassical').is_visible()
        mode=pg.locator('#alSaratiModo')
        text=pg.locator('#alSaratiTexto')
        visual=pg.locator('#alSaratiVisual')
        assert mode.locator('option').count()==10
        text.fill('Elen')
        check_font('Atlas Sarati')
        ltr=visual.inner_text()
        # E-l-e-n: groups contain 3 base signs and attached marks. The RTL
        # arrangement reverses both group order and placement of the marks.
        mode.select_option('rtlbar')
        check_font('Atlas Sarati rtlbar')
        rtl=visual.inner_text()
        assert rtl!=ltr
        assert pg.locator('.al-sarati-linha').first.get_attribute('data-sentido')=='rtl'
        mode.select_option('rtlsem')
        check_font('Atlas Sarati rtlsem')
        assert visual.inner_text()==rtl
        mode.select_option('vertesqbar')
        check_font('Atlas Sarati vertbar')
        assert visual.locator('.al-sarati-row').count()==3
        assert visual.locator('.al-sarati-marca-esq > span').count()==2
        assert visual.locator('.al-sarati-marca-dir > span').count()==1
        mode.select_option('vertdirsem')
        check_font('Atlas Sarati vertsem')
        assert visual.locator('.coluna-direita').count()==1
        text.fill('Quenya Elen Quenya Elen Quenya Elen')
        assert visual.locator('.al-sarati-coluna').count()>1
        mode.select_option('bustrobar')
        assert visual.locator('.al-sarati-linha').nth(0).get_attribute('data-sentido')=='rtl'
        assert visual.locator('.al-sarati-linha').nth(1).get_attribute('data-sentido')=='ltr'
        text.fill('Quenya@')
        assert 'Não mapeado: @' in pg.locator('#alSaratiStatus').inner_text()
        mode.select_option('bar')
        text.fill('Elen')
        assert visual.inner_text()==ltr
        assert pg.locator('#alSaratiStatus').inner_text()=='Sinais mapeados no modo histórico didático.'
        refs=dialog.locator('details').filter(has_text='Seis famílias de modos — detalhes e fontes')
        refs.locator('summary').click()
        assert refs.get_by_text('Convenção tardia / Westron',exact=True).count()==1
        assert refs.get_by_text('Consulta documental',exact=True).count()==3
        vals=dialog.locator('details').filter(has_text='Seis estudos de valorações e usos')
        vals.locator('summary').click()
        assert vals.get_by_text('Uso gnômico (R21)',exact=True).count()==1
        assert pg.evaluate("document.querySelector('#atlasLinguas').scrollWidth<=document.querySelector('#atlasLinguas').clientWidth+1")
        assert not errors, errors
        pg.close()
        print(f'OK — {width}px offline: quatro variantes Cirth, opções Tengwar, dez direções/estilos Sarati, fontes e fichas históricas.')
    browser.close()
