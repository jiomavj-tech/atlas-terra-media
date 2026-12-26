"""Teste de interface móvel e links da expansão Fé por trás das capas."""
from pathlib import Path
import collections
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
entries=json.loads((ROOT/"tools/fe_cultura_pop.json").read_text())["entries"]
counts={"Cultura nerd":45,"Cinema — Religião":15,"Cinema — Valores":15,"Cinema — Arte":15}
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":400,"height":800},is_mobile=True,has_touch=True)
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((ROOT/"index.html").as_uri())
    page.wait_for_function("() => window.AtlasFe && window.AtlasFe.studyCount===229")
    page.evaluate("() => AtlasFe.open('')")
    for area,count in counts.items():
        page.locator("#atlasFeFilter").select_option(label=area)
        assert page.locator("#atlasFeCount").inner_text().startswith(str(count)+" estudos")
        assert page.locator("#atlasFeResults [data-study]").count()==10
        assert page.locator("#afPageLabel").inner_text().startswith("1 /")
        page.locator("#afNextPage").click()
        assert page.locator("#afPageLabel").inner_text().startswith("2 /")
        assert page.locator("#atlasFeResults [data-study]").count()==(5 if count==15 else 10)
    page.locator("#atlasFeFilter").select_option(label="Todas")
    for entry in entries:
        # Pesquisa pelo título inteiro, sem depender da ordem das demais fichas.
        page.locator("#atlasFeSearch").fill(entry["title"])
        target=page.locator('[data-study="'+entry["id"]+'"]')
        assert target.count()==1,entry["id"]
        target.click()
        reader=page.locator("#afReaderText")
        assert reader.get_attribute("data-study")==entry["id"]
        hrefs=reader.locator("a").evaluate_all("(aa)=>aa.map(a=>a.href)")
        for _,url in entry["sources"]:
            assert url in hrefs, (entry["id"],url,hrefs)
        assert reader.locator("h3").first.inner_text()==entry["title"]
        assert page.evaluate("document.documentElement.scrollWidth")<=410
        page.locator("#afBack").click()
    # A seção anterior continua acessível.
    page.locator("#atlasFeSearch").fill("Noturno")
    assert page.locator('[data-study="nerd-noturno"]').count()==1
    assert not errors,errors
    browser.close()
print("OK: 229 fichas, 66 registros da expansão cultural acessíveis, todos os links, pesquisa e paginação móvel.")
