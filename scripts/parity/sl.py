import sys, json
from playwright.sync_api import sync_playwright
import hov
JS = """()=>{const o=[];const f=(e,ps)=>{const s=getComputedStyle(e,ps);const r=e.getBoundingClientRect();return [Math.round(r.x*10)/10,Math.round(r.y*10)/10,Math.round(r.width*10)/10,Math.round(r.height*10)/10,'|',s.border,s.borderRadius,s.backgroundColor,s.color,s.fontSize,s.fontWeight,s.lineHeight,s.padding,s.opacity,s.gap,s.display,s.stroke,s.strokeWidth,s.fill,s.transition.slice(0,80),ps?s.content+' '+s.maskImage.slice(0,60)+' '+s.width+' '+s.height+' ml'+s.marginLeft:''].join(' ')};
const h=document.querySelector('.swiper-pagination').closest('section,.hri-hero,.elementor-widget-slides,.hri-slider')||document.body;
const q=(sel)=>[...document.querySelectorAll(sel)].filter(e=>e.offsetParent);
q('.swiper-pagination').slice(0,1).forEach(e=>o.push('PAG '+f(e)));
q('.swiper-pagination-bullet').forEach(e=>{o.push('BUL '+f(e)+' :: '+e.textContent.trim().slice(0,20));const l=e.querySelector('.lbl');if(l)o.push('  LBL '+f(l));o.push('  ::before '+f(e,'::before'));o.push('  ::after '+f(e,'::after'))});
q('.hri-hero-pause,.elementor-swiper-button,.el-swiper-button').forEach(e=>{o.push('BTN '+e.className+' '+f(e));const s=e.querySelector('svg');if(s){o.push('  SVG '+f(s)+' '+s.outerHTML.slice(0,330));const p=s.querySelector('path,rect');if(p)o.push('  PATH '+f(p))}});
const b=q('.elementor-slide-button,.el-slide-button').filter(e=>e.getBoundingClientRect().width>0&&getComputedStyle(e.closest('.swiper-slide')).visibility!=='hidden'&&e.getBoundingClientRect().x>0&&e.getBoundingClientRect().x<1440)[0];
if(b){o.push('EXP '+f(b));o.push('  ::after '+f(b,'::after'));o.push('  ::before '+f(b,'::before'))}
return o.join('\\n')}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for site in sys.argv[1:]:
        pg = b.new_page(viewport={'width': 1440, 'height': 900}, user_agent=hov.UA)
        pg.goto(hov.BASE[site], wait_until='load', timeout=120000); pg.wait_for_timeout(2500)
        open(f'hs/sl-{site}.txt','w').write(pg.evaluate(JS))
        pg.screenshot(path=f'hs/sl-{site}.png', clip={'x':100,'y':660,'width':1240,'height':110})
        pg.close()
    b.close()
