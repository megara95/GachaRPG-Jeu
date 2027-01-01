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
    manage = tab.locator('.audience-manage')
    automatic = 'const automatic = true;' in (SITE/'audience.js').read_text(encoding="utf-8")
    tab.goto(BASE + '/en/?email=example#test')
    expect(tab.locator('.audience')).to_have_count(0)
    if not automatic:
        expect(manage).to_have_text('Enable analytics')
        assert not loads and not hits
        with tab.expect_navigation():
            manage.click()
    expect(manage).to_have_text('Disable analytics')
    tab.wait_for_timeout(450)
    assert len(loads) == len(hits) == 1 and hits[0]['idsite'] == ['20'], hits
    assert hits[0]['url'] == [BASE + '/en/'] and 'res' not in hits[0]
    assert not any(c['name'].startswith('_pk_') for c in context.cookies())
    tab.evaluate("""() => {
      const link = document.querySelector('a[href^="https://play.google.com"]');
      link.addEventListener('click', e => e.preventDefault());
      link.click();
    }""")
    tab.wait_for_timeout(700)
    assert len(hits) == 2 and hits[-1]['link'][0].startswith('https://play.google.com/'), hits
    with tab.expect_navigation():
        manage.click()
    expect(manage).to_have_text('Enable analytics')
    for lang,label in [('fr','Activer'),('en','Enable'),('es','Activar'),('de','aktivieren')]:
        tab.goto(BASE + '/privacy/?lang=' + lang)
        assert label in manage.inner_text()
        expect(tab.locator('.audience')).to_have_count(0)
        assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth')
    tab.locator('[data-lang=es]').click()
    expect(manage).to_have_text('Activar la medición de audiencia')
    assert len(loads) == 1 and len(hits) == 2
    with tab.expect_navigation():
        manage.click()
    tab.wait_for_timeout(450)
    assert len(loads) == 2 and len(hits) == 3
    assert not errors, errors
    print('OK: 4 languages, no banner, page view, Play link, opt-out and reactivation. No analytics sent.')
    browser.close()
