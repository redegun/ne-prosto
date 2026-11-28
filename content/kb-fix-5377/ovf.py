import asyncio
from playwright.async_api import async_playwright
JS = '''() => { const W = innerWidth; const r = []; for (const el of document.querySelectorAll('*')) { const b = el.getBoundingClientRect(); const cs = getComputedStyle(el); if (b.right > W + 1 || b.width > W + 1) r.push([el.tagName + '.' + (el.className||'').toString().slice(0,40), Math.round(b.left), Math.round(b.right), Math.round(b.width), cs.position, cs.overflowX]); } return {sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, W, r: r.slice(0, 15)}; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        await pg.route('**/mc.yandex.ru/**', lambda r: r.abort())
        for u in ['https://ne-prosto.ru/portfolio/presentation-slono', 'https://ne-prosto.ru/portfolio/vinyl-tm', 'https://ne-prosto.ru/portfolio/presentation-servisok']:
            await pg.goto(u, wait_until='load'); await pg.wait_for_timeout(1500)
            print(u, await pg.evaluate(JS))
        await b.close()
asyncio.run(main())
