"""Static checks, plus optional browser smoke tests against a local or published site."""
from pathlib import Path
import sys, json, os, re
from urllib.parse import urljoin,urlparse
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
SITE=Path(__file__).resolve().parent.parent
urls=[u.text for u in ET.parse(SITE/'sitemap.xml').iterfind('.//{*}loc')]
base='https://herofall.net'
paths=[urlparse(u).path for u in urls]
languages={'fr','en','es','de','it','id','tr','pl'}
assert len(paths)==len(set(paths))==10*len(languages)+4
assets={str(f.relative_to(SITE)).replace('\\','/') for f in SITE.rglob('*') if f.is_file()}
titles=set()
links=[]
ids={}
alternates={}
rosters={}
homes={}
seal_pages={}
press_pages={}
for path in paths:
    file=SITE/(path[1:]+'index.html')
    src=file.read_text(encoding='utf-8')
    doc=BeautifulSoup(src,'html.parser')
    assert doc.select_one('link[rel=canonical]')['href']==base+path
    assert doc.title.text not in titles
    titles.add(doc.title.text)
    ids[path]={tag['id'] for tag in doc.select('[id]')}
    for tag in doc.select('[href],[src]'):
        ref=tag.get('href') or tag['src']
        ref=urlparse(urljoin(base+path,ref))
        if ref.hostname!='herofall.net':continue
        if ref.path.endswith('/'):
            assert ref.path in paths,(path,ref)
            if ref.fragment:links.append((path,ref.path,ref.fragment))
        else:
            assert ref.path.lstrip('/') in assets,(path,ref)
    if not doc.select_one('script[type="application/ld+json"]'):continue
    structured=json.loads(doc.select_one('script[type="application/ld+json"]').string)
    assert structured['url']==base+path
    assert len(doc.select('h1'))==1
    assert doc.select_one('meta[name=description]')['content']
    alt={a['hreflang']:a['href'] for a in doc.select('link[hreflang]')}
    assert set(alt)==languages|{'x-default'}
    assert alt[doc.html['lang']]==base+path
    alternates[base+path]=alt
    lang=doc.html['lang']
    assert not re.search(r'\{(total|summonable|exclusive|factions|languages|elements)\}',src), path
    if doc.select_one('.chiffres'):
        homes[lang]={tag['data-count']:int(tag.text) for tag in doc.select('.chiffres dd[data-count]')}
        summon_title=doc.select_one('h3[data-count="summonable"]')
        homes[lang]['summonable']=int(re.search(r'\d+',summon_title.text)[0])
    if doc.select_one('.story table'):
        seal_pages[lang]=(doc.select('.story h2')[-1].text,
                          {a['href'].split('#')[1] for a in doc.select('.story .squad a')})
    if doc.select_one('.downloads'):
        press_pages[lang]=doc.select_one('.story p').text
    if doc.select_one('#roster'):
        cards=doc.select('#roster > details')
        assert cards and len(cards)==len({d['id'] for d in cards}),path
        assert all(d['data-summonable'] in ('1','0') and d.select('.sheet p') for d in cards)
        roster={d['id']:d['data-summonable'] for d in cards}
        total=len(cards)
        available=sum(v=='1' for v in roster.values())
        assert [int(b.text) for b in doc.select('.pool b')]==[total,available,total-available],path
        assert doc.select_one('#filters output').text==f'{total} / {total}',path
        for title in [doc.title.text,doc.h1.text,structured['name'],doc.select_one('[property="og:title"]')['content']]:
            assert str(total) in re.findall(r'\d+',title),path
        rosters[lang]=(roster,len({d['data-faction'] for d in cards}),len({d['data-element'] for d in cards}))
assert set(rosters)==set(homes)==set(seal_pages)==set(press_pages)==languages
for lang,(roster,factions,elements) in rosters.items():
    assert roster==rosters['fr'][0],lang
    exclusive={i for i,v in roster.items() if v=='0'}
    available=len(roster)-len(exclusive)
    assert homes[lang]==dict(total=len(roster),summonable=available,factions=factions,elements=elements,languages=len(rosters)),lang
    title,linked=seal_pages[lang]
    assert linked==exclusive and sorted(map(int,re.findall(r'\d+',title)))==[available,len(roster)],lang
    assert str(len(roster)) in re.findall(r'\d+',press_pages[lang]),lang
print('Wiki OK',len(rosters),'languages,',len(roster),'heroes,',available,'summonable')
for path,target,frag in links:
    assert frag in ids[target],(path,target,frag)
for m in alternates.values():
    assert all(alternates[u]==m for u in m.values())
assert len(alternates)==10*len(languages)
print('OK',len(paths),'pages,',len(links),'anchors,',len(alternates),'localized pages')
if len(sys.argv)==1:sys.exit(0)
from playwright.sync_api import sync_playwright
target=sys.argv[1]
errors=[]
with sync_playwright() as pw:
    executable=os.environ.get('CHROMIUM')
    b=pw.chromium.launch(executable_path=executable)
    tab=b.new_page(locale='en-US',reduced_motion='reduce')
    if target=='offline':
        target=base
        def serve(route):
            # No external calls in offline mode. The tracker has its own check_audience.py test.
            if route.request.url == 'https://cdn.matomo.cloud/ixelia.matomo.cloud/matomo.js':
                route.fulfill(status=200,content_type='application/javascript',body='')
                return
            uri=urlparse(route.request.url)
            rel=uri.path[1:]+('index.html' if uri.path.endswith('/') else '')
            if uri.hostname=='herofall.net' and rel in assets:
                route.fulfill(path=SITE/rel)
            else:
                route.fulfill(status=404,body='Missing')
        tab.route('**/*',serve)
    tab.set_default_timeout(4500)
    tab.on('pageerror',lambda err:errors.append(str(err)))
    tab.on('response',lambda r:errors.append((r.url,r.status)) if r.status>=400 else None)
    for path in paths:
        tab.goto(target+path,wait_until='load')
        if base+path not in alternates:continue
        assert tab.title() in titles
        assert tab.locator('html').get_attribute('lang')==next(l for l,url in alternates[base+path].items() if url==base+path)
        for width in [320,390,768,1280]:
            tab.set_viewport_size(dict(width=width,height=820))
            overflow=tab.evaluate('document.documentElement.scrollWidth-innerWidth')
            if overflow>1:errors.append((path,width,overflow))
        if tab.locator('#events').count():
            assert tab.locator('#events section').count()==5
            assert tab.locator('#events section span').count()==10
            if path=='/events/':
                tab.clock.set_fixed_time('2026-12-30T22:59:59Z')
                tab.reload()
                assert 'Volkan' in tab.locator('#events section').first.inner_text()
                tab.clock.set_fixed_time('2026-12-30T23:00:00Z')
                tab.reload()
                assert 'Nyxara' in tab.locator('#events section').first.inner_text()
        if tab.locator('#roster').count():
            total=len(roster)
            for value,expected in [('0',len(exclusive)),('1',available),('',total)]:
                tab.locator(f'.pool label:has(input[value="{value}"])').click()
                assert tab.locator('output').inner_text()==f'{expected} / {total}'
                assert tab.locator('#roster details:visible').count()==expected
            tab.locator('input[name=query]').fill('selene')
            assert tab.locator('#selene').is_visible()
            tab.locator('button[type=reset]').click()
            tab.locator('select[name=stars]').select_option('5★')
            assert tab.locator('#brann').is_hidden()
            tab.locator('select[name=sort]').select_option('atk')
            tab.goto(target+path+'#brann')
            tab.locator('#brann[open]').wait_for()
            tab.locator('#brann a[href="#ondine"]').click()
            tab.locator('#ondine[open]').wait_for()
        if tab.locator('#grande').count():
            tab.locator('[data-voir="battle"]').click()
            assert 'battle.jpg' in tab.locator('#grande').get_attribute('src')
            lang=tab.locator('html').get_attribute('lang')
            tab.locator('footer a[href*="privacy"]').click()
            tab.wait_for_url('**/privacy/?lang='+lang,wait_until='load')
            assert tab.locator('html').get_attribute('lang')==lang
            assert tab.locator('.marque').get_attribute('href')==path, (tab.url, path, tab.locator('.marque').get_attribute('href'))
            other='en' if lang=='fr' else 'fr'
            tab.locator(f'[data-lang="{other}"]').click()
            assert tab.locator('.marque').get_attribute('href')==('/en/' if other=='en' else '/')
    print('Browser errors',len(errors),errors[:10])
    assert not errors
    b.close()
