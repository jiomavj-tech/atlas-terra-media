"""Verifica offline a cobertura de referências do catálogo, 360 e 400 px."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
from linguas_fontes_v2 import carregar

refs=carregar()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
    for width in (360,400):
        page=browser.new_page(viewport={"width":width,"height":800})
        errors=[]
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("http*://**/*",lambda route:route.abort())
        page.goto(Path("index.html").resolve().as_uri())
        page.locator("#atlasLinguasInicio").click()
        out=page.locator("#alResultado")
        assert '62 de 62 registros' in out.inner_text()
        cards=out.locator(".al-entry")
        assert cards.count()==62
        for name,ref in refs.items():
            card=cards.filter(has=page.get_by_role("heading",name=name,exact=True))
            assert card.count()==1, name
            links=card.locator("a").evaluate_all("(links)=>links.map(a=>[a.getAttribute('href'),a.getAttribute('rel')])")
            assert [a[0] for a in links]==[u for _,u in ref["links"]], (name,links)
            assert all('noopener' in a[1] for a in links),name
            content=card.inner_text()
            assert ref["nota"] in content,name
            assert ("Bibliografia de J.R.R. Tolkien para consulta:" in content)==bool(ref["bibliografia"]),name
            if not ref["bibliografia"]: assert "sem atribuição de autoria" in content,name
        assert "Referência individual ainda não revisada" not in out.inner_text()
        assert page.evaluate("document.querySelector('#atlasLinguas').scrollWidth<=document.querySelector('#atlasLinguas').clientWidth+1")
        page.locator("#alFiltro").select_option("Reconstrução moderna (não canônica)")
        assert cards.count()==6 and out.locator("a").count()==6
        page.locator("#alFiltro").select_option("")
        assert not errors,errors
        print(f"OK — {width}px offline: 62 fichas, 6 reconstruções modernas, links individuais e bibliografia distinguidos.")
        page.close()
    browser.close()

