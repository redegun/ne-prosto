import asyncio
from playwright.async_api import async_playwright
JS = '''() => { const W = innerWidth; const out = [];
 for (const el of document.querySelectorAll('*')) for (const ps of ['::before','::after']) { const cs = getComputedStyle(el, ps); if (cs.content && cs.content !== 'none' && (cs.position==='absolute'||cs.position==='fixed')) { const b = el.getBoundingClientRect(); out.push([el.tagName+'.'+(el.className||'').toString().slice(0,50), ps, cs.left, cs.right, cs.width, Math.round(b.right)]); } }
 // binary search: hide subtrees
 const res = []; for (const el of document.body.querySelectorAll('body > *, main > *, main > * > *, main > * > * > *')) { const d = el.style.display; el.style.display='none'; const sw = document.documentElement.scrollWidth; el.style.display=d; if (sw <= W) res.push(el.tagName+'.'+(el.className||'').toString().slice(0,60)); }
 return {pseudo: out.slice(0,20), culprits: res}; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        await pg.route('**/mc.yandex.ru/**', lambda r: r.abort())
        await pg.goto('https://ne-prosto.ru/portfolio/presentation-slono', wait_until='load'); await pg.wait_for_timeout(1500)
        print(await pg.evaluate(JS)); await b.close()
asyncio.run(main())
