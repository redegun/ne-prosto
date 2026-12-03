# -*- coding: utf-8 -*-
import sys,json,time,re
from playwright.sync_api import sync_playwright
tag=sys.argv[1]; pages=sys.argv[2].split(','); widths=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '390,1440').split(',')]
JS='''()=>{const q=(s)=>[...document.querySelectorAll(s)];
const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'};
const small=q('header a,header button,footer a,.breadcrumbs a,.np-filters a').filter(vis).map(e=>{const r=e.getBoundingClientRect();const a=getComputedStyle(e,'::before');let h=r.height,w=r.width;if(a.content!=='none'&&a.position==='absolute'){h=Math.max(h,parseFloat(a.height)||0);w=Math.max(w,parseFloat(a.width)||0)}return [ (e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,28),Math.round(w),Math.round(h)]}).filter(x=>x[2]<44||x[1]<44);
return {h1:q('h1').length,title:document.title,ovf:document.documentElement.scrollWidth-document.documentElement.clientWidth,small,height:document.documentElement.scrollHeight,
 goals:q('[data-goal]').map(e=>e.dataset.goal).reduce((a,g)=>(a[g]=(a[g]||0)+1,a),{}),
 ld:q('script[type="application/ld+json"]').length, broken:q('img').filter(i=>i.complete&&i.naturalWidth===0&&i.src&&!i.src.includes('mc.yandex')).map(i=>i.src).slice(0,5),
 lcp:(window.__lcp||[]).slice(-1)[0]||null}}'''
out={}
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True,args=['--no-proxy-server'])
    for w in widths:
        ctx=b.new_context(viewport={'width':w,'height':844 if w<800 else 900},device_scale_factor=1,is_mobile=w<800,has_touch=w<800)
        ctx.route(re.compile(r'mc\.yandex|api-maps\.yandex|google-analytics'),lambda r:r.abort())
        ctx.add_init_script("new PerformanceObserver(l=>{window.__lcp=window.__lcp||[];for(const e of l.getEntries())window.__lcp.push({t:Math.round(e.startTime),tag:e.element&&e.element.tagName,cls:e.element&&e.element.className,url:e.url,size:e.size})}).observe({type:'largest-contentful-paint',buffered:true})")
        for u in pages:
            pg=ctx.new_page(); fonts={}; errs=[]; imgs=[0]
            def onresp(r):
                try:
                    if re.search(r'\.(woff2?|ttf|eot)(\?|$)',r.url): fonts[r.url.split('ne-prosto.ru')[-1]]=len(r.body())
                except Exception: pass
            pg.on('response',onresp); pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
            pg.on('console',lambda m:errs.append(m.text[:160]) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
            r=pg.goto('https://ne-prosto.ru'+u,wait_until='load',timeout=60000); pg.wait_for_timeout(1200)
            try: pg.evaluate('document.fonts.ready')
            except Exception: pass
            d=pg.evaluate(JS); d['code']=r.status; d['fonts']=fonts; d['fontKB']=round(sum(fonts.values())/1024); d['errs']=errs[:4]
            name=f"{tag}_{w}_{re.sub(r'[^a-z0-9]+','-',u.strip('/')) or 'home'}"
            pg.screenshot(path=f'shots/{name}_top.png')
            if '--full' in sys.argv:
                pg.evaluate('''async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)}'''); pg.wait_for_timeout(500)
                pg.screenshot(path=f'shots/{name}_full.png',full_page=True)
            out[f'{w} {u}']=d; pg.close(); time.sleep(1)
            open('req.log','a').write('https://ne-prosto.ru'+u+'\n')
        ctx.close()
    b.close()
json.dump(out,open(f'{tag}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for k,d in out.items(): print(k,d['code'],'h1',d['h1'],'ovf',d['ovf'],'fontKB',d['fontKB'],len(d['fonts']),'ld',d['ld'],'goals',d['goals'],'small',len(d['small']),'err',d['errs'],'broken',d['broken'],'H',d['height'],'LCP',(d['lcp'] or {}).get('t'),(d['lcp'] or {}).get('cls'))
