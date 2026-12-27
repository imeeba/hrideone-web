import sys, hov
from playwright.sync_api import sync_playwright
site, path, sel = sys.argv[1:4]; props = sys.argv[4:] or ['transform','boxShadow','filter','borderTopColor','backgroundColor','color']
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
    pg.route('**/*', lambda r: r.abort() if r.request.method != 'GET' else r.continue_())
    pg.goto(hov.BASE[site]+path, wait_until='load', timeout=120000); pg.wait_for_timeout(2000)
    el = pg.locator(sel).first; el.scroll_into_view_if_needed(); pg.wait_for_timeout(600)
    get = lambda: el.evaluate("(e,p)=>p.map(k=>getComputedStyle(e)[k])", props)
    a = get(); el.hover(); pg.wait_for_timeout(800); c = get()
    for p, x, y in zip(props, a, c): print(site, p, x if x == y else f'{x}  =>  {y}')
    b.close()
