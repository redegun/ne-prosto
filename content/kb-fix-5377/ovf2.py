import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for u in ['https://ne-prosto.ru/portfolio/presentation-slono', 'https://ne-prosto.ru/portfolio/sajt-dlya-shkolyi-inostrannyix-yazyikov', 'https://ne-prosto.ru/portfolio/logotip-dlya-geodezicheskojkompanii-arshin']:
            for mode in ['live', 'alt-emptied']:
                pg = await b.new_page(viewport={'width': 1440, 'height': 900})
                await pg.route('**/mc.yandex.ru/**', lambda r: r.abort())
                if mode != 'live':
                    async def h(route, u=u):
                        resp = await route.fetch(); body = await resp.text()
                        body = re.sub(r'alt="(?:Слоно|Сайт школы|«Аршинъ»|Фото)[^"]*"', 'alt=""', body)
                        await route.fulfill(response=resp, body=body)
                    await pg.route(u, h)
                await pg.goto(u, wait_until='load'); await pg.wait_for_timeout(1500)
                sw = await pg.evaluate("[document.documentElement.scrollWidth, [...document.querySelectorAll('img')].filter(i=>i.alt && !i.alt.startsWith('Фото')).length]")
                print(mode, u.split('/')[-1], sw)
                await pg.close()
        await b.close()
asyncio.run(main())
