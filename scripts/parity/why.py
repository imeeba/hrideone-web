"""why.py url selector index prop... : which rules set these properties on an element (local or any site)."""
import sys
from playwright.sync_api import sync_playwright
url,sel,idx,props=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4:]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':int(__import__('os').environ.get('W','1440')),'height':900},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
    pg.goto(url,wait_until='load',timeout=90000); pg.wait_for_timeout(1500)
    c=pg.context.new_cdp_session(pg); c.send('DOM.enable'); c.send('CSS.enable')
    doc=c.send('DOM.getDocument'); n=c.send('DOM.querySelectorAll',{'nodeId':doc['root']['nodeId'],'selector':sel})['nodeIds'][idx]
    m=c.send('CSS.getMatchedStylesForNode',{'nodeId':n})
    for r in m['matchedCSSRules']:
        ps=[p['name']+':'+p['value'][:70]+(' !' if p.get('important') else '') for p in r['rule']['style']['cssProperties'] if any(p['name']==x or p['name'].startswith(x) for x in props) and p.get('text')]
        if ps: print(r['rule']['selectorList']['text'][:150],'|',ps)
    cs=c.send('CSS.getComputedStyleForNode',{'nodeId':n})['computedStyle']
    print('COMPUTED',[(p['name'],p['value'][:60]) for p in cs if any(p['name']==x for x in props)])
    b.close()
