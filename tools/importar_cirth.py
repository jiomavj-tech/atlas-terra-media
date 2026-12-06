"""Compila os 60 sinais Cirth do Commons, com licenças verificadas.
Rede apenas na etapa de construção; o Atlas final é autônomo.
"""
import base64
import hashlib
import io
import json
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, quote
import cairosvg
from PIL import Image
from defusedxml import ElementTree

USER_AGENT = 'AtlasTerraMedia/12.18 (https://github.com/jiomavj-tech/atlas-terra-media; offline educational glyph compilation)'
def get(url, limit=2_000_000):
    for i in range(4):
        try:
            with urlopen(Request(url,headers={'User-Agent':USER_AGENT}),timeout=30) as f:
                data=f.read(limit+1)
                assert len(data)<=limit
                return data
        except Exception:
            if i==3: raise
            time.sleep(2**i)

metadata={}
for start in range(1,61,20):
    titles='|'.join(f'File:Certh {n}.svg' for n in range(start,min(start+20,61)))
    query=urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|extmetadata|sha1',titles=titles))
    response=json.loads(get('https://commons.wikimedia.org/w/api.php?'+query))
    for page in response['query']['pages'].values():
        n=int(re.fullmatch(r'File:Certh (\d+)\.svg',page['title']).group(1))
        info=page['imageinfo'][0]
        meta=info['extmetadata']
        license_name=meta['LicenseShortName']['value']
        assert license_name in ('Public domain','CC0','CC0 1.0','CC BY 3.0','CC BY 4.0','CC BY-SA 3.0','CC BY-SA 4.0'), (n,license_name)
        assert info['url'].startswith('https://upload.wikimedia.org/')
        metadata[n]=(info,license_name,meta.get('Artist',{}).get('value',''))
assert set(metadata)==set(range(1,61))
images={}
credits=[]
for n,(info,license_name,artist) in sorted(metadata.items()):
    raw=get(info['url'],100_000)
    root=ElementTree.fromstring(raw)
    assert root.tag.endswith('}svg')
    for elem in root.iter():
        tag=elem.tag.split('}')[-1]
        assert tag not in ('script','foreignObject','image','use','style'), (n,tag)
        for key,val in elem.attrib.items():
            assert not key.lower().startswith('on')
            assert not key.lower().endswith('href')
            assert 'url(' not in val.lower()
    # Render into a local PNG; never insert downloaded SVG as executable markup.
    png=cairosvg.svg2png(bytestring=raw,output_width=96,output_height=144,background_color='#f4ecd5')
    im=Image.open(io.BytesIO(png)).convert('RGB')
    assert im.size==(96,144) and len(im.getcolors(100000))>1,(n,'blank image')
    images[n]=base64.b64encode(png).decode('ascii')
    credits.append({'certh':n,'license':license_name,'artist':re.sub('<[^>]+>','',artist),'source':info['descriptionurl'],'sha256':hashlib.sha256(raw).hexdigest()})
    time.sleep(.25)
p=Path('tools/linguas_arda.py')
s=p.read_text(encoding='utf-8')
line=next(x for x in s.splitlines() if x.startswith('FRAGMENT = '))
fragment=json.loads(line[11:])
assert fragment.count('const CIRTH_IMAGES={};')==1
fragment=fragment.replace('const CIRTH_IMAGES={};','const CIRTH_IMAGES='+json.dumps(images,separators=(',',':'))+';')
p.write_text(s.replace(line,'FRAGMENT = '+json.dumps(fragment,ensure_ascii=True),1),encoding='utf-8')
Path('tools/cirth_creditos.json').write_text(json.dumps(credits,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('60 glifos incorporados, com créditos e licenças.')
