import urllib.request, io, time
from PIL import Image, ImageDraw
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
srcs = [f'assets/portfolio/img/presentation/slono/slono-{x}.png' for x in ['intro','02','03','04','05','06','07','08','09','10','11']] + ['images/portfolio/' + x for x in ['5IMKB9Uk9Ik.jpg','5.jpg','7.jpg','6.jpg','8.jpg','4_.jpg','2_.jpg','3.jpg']] + ['images/portfolio/arshin/Arshin_firstyle-03.jpg', 'images/clients/anglomania__daria.jpg']
th = []
for s in srcs:
    im = Image.open(io.BytesIO(op.open('https://ne-prosto.ru/' + s, timeout=60).read())).convert('RGB'); im.thumbnail((260, 520)); th.append((s.split('/')[-1], im)); time.sleep(0.3)
sheet = Image.new('RGB', (5*270, 5*545), 'white'); dr = ImageDraw.Draw(sheet)
for j, (lab, im) in enumerate(th):
    x0 = (j % 5)*270; y0 = (j//5)*545; sheet.paste(im, (x0+5, y0+20)); dr.text((x0+5, y0+3), f'{j} {lab}', fill='red')
sheet.save('gal/sheet3.jpg', quality=80); print(len(th))
