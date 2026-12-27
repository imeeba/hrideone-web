# Prove a CSS change on the real staging page: serve the local base.min.css in place of the deployed one.
import sys, json
sys.path.insert(0,'/tmp/px'); import hov
from playwright.sync_api import sync_playwright
css=open('/home/user/hrideone-web/wp-content/themes/hri-theme/assets/css/base.min.css').read()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':1440,'height':900}, user_agent=hov.UA)
    pg.route('**/base.min.css*', lambda r: r.fulfill(body=css, content_type='text/css'))
    pg.goto('https://new.hrideone.com/', wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
    el = pg.locator('.hri-header .wp-block-navigation__container > li > a').filter(has_text='In-House').first
    bb = el.bounding_box(); pg.mouse.move(bb['x']+20, bb['y']+bb['height']/2, steps=5); pg.wait_for_timeout(900)
    pg.screenshot(path='/tmp/px/hs/inj1.png', clip={'x':200,'y':0,'width':1000,'height':420})
    it = pg.locator('.hri-pane > li > a').filter(has_text='Business Development').first
    bb = it.bounding_box(); pg.mouse.move(bb['x']+30, bb['y']+bb['height']/2, steps=6); pg.wait_for_timeout(700)
    pg.screenshot(path='/tmp/px/hs/inj2.png', clip={'x':200,'y':0,'width':1000,'height':420})
    lk = pg.locator('.hri-pane li.is-on ul a:visible').nth(2); bb = lk.bounding_box(); pg.mouse.move(bb['x']+20, bb['y']+bb['height']/2, steps=8); pg.wait_for_timeout(700)
    print('still open:', lk.is_visible(), lk.inner_text())
    pg.screenshot(path='/tmp/px/hs/inj3.png', clip={'x':200,'y':0,'width':1000,'height':420})
    b.close()
