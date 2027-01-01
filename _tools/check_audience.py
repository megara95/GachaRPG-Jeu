"""Check the real Matomo script while intercepting analytics before they reach the collector."""
import os
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright, expect

SITE = Path(__file__).resolve().parents[1]
BASE = 'https://herofall.net'
CDN = 'https://cdn.matomo.cloud/ixelia.matomo.cloud/matomo.js'
TRACKER = 'https://ixelia.matomo.cloud/matomo.php'

for page in SITE.rglob('index.html'):
    assert page.read_text(encoding='utf-8').count('audience.js') == 1, page

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    context = browser.new_context(viewport={'width': 320, 'height': 720}, reduced_motion='reduce')
    tab = context.new_page()
    tab.set_default_timeout(8000)
    errors, loads, hits = [], [], []
    tab.on('pageerror', lambda e: errors.append(str(e)))

    def route_request(route):
        req = route.request
        url = urlparse(req.url)
        if req.url == CDN:
            loads.append(req.url)
            return route.continue_()
        if req.url.split('?')[0] == TRACKER:
            hits.append(parse_qs(req.post_data or url.query))
            return route.fulfill(status=204, headers={'Access-Control-Allow-Origin': BASE})
        if url.hostname == 'herofall.net':
            path = SITE / url.path.lstrip('/')
            return route.fulfill(path=path/'index.html' if path.is_dir() else path)
        if url.hostname == 'play.google.com':
            return route.fulfill(body='test')
        errors.append(req.url)
        route.abort()

    context.route('**/*', route_request)
    accept = tab.locator('.audience [value=yes]')
    reject = tab.locator('.audience [value=no]')
    manage = tab.locator('.audience-manage')
    for path,width in [('/',390),('/en/',1280),('/es/',320),('/de/',768)]:
        tab.set_viewport_size(dict(width=width,height=820))
        tab.goto(BASE + path)
        for option in (accept,reject):
            option.click(trial=True, timeout=2500)
        assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth')
    tab.set_viewport_size(dict(width=320,height=720))
    for lang, label in [('fr','Accepter'),('en','Accept'),('es','Aceptar'),('de','Zustimmen')]:
        tab.goto(BASE + '/privacy/?lang=' + lang)
        expect(accept).to_have_text(label)
        assert tab.locator('.audience a').get_attribute('href').endswith('#matomo-' + lang)
        assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth')
    tab.locator('[data-lang=es]').click()
    expect(accept).to_have_text('Aceptar')
    reject.click()
    tab.goto(BASE + '/en/')
    expect(accept).to_have_count(0)
    assert not loads and not hits
    manage.click()
    with tab.expect_request(lambda r:r.url.startswith(TRACKER)):
        accept.click()
    tab.wait_for_timeout(300)
    assert len(loads) == len(hits) == 1 and hits[0]['idsite'] == ['20'], hits
    assert hits[0]['url'] == [BASE + '/en/']
    assert not any(c['name'].startswith('_pk_') for c in context.cookies())
    tab.evaluate("""() => {
      const link = document.querySelector('a[href^="https://play.google.com"]');
      link.addEventListener('click', e => e.preventDefault());
      link.click();
    }""")
    tab.wait_for_timeout(700)
    assert len(hits) == 2 and hits[-1]['link'][0].startswith('https://play.google.com/'), hits
    with tab.expect_request(lambda r:r.url.startswith(TRACKER)):
        tab.goto(BASE + '/es/heroes/')
    expect(accept).to_have_count(0)
    assert len(hits) == 3 and hits[-1]['idsite'] == ['20']
    manage.click()
    with tab.expect_navigation():
        reject.click()
    tab.goto(BASE + '/de/helden/')
    expect(accept).to_have_count(0)
    assert len(loads) == 2 and len(hits) == 3
    assert not errors, errors
    print('OK: 4 languages, opt-in, refusal, page views, Play link, withdrawal. No analytics sent.')
    browser.close()
