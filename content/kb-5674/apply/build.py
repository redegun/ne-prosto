# -*- coding: utf-8 -*-
import json,re,base64,hashlib,os
d=json.load(open('dump.json',encoding='utf-8'));R=d['resources'];C=d['chunks'];T=d['templates']
ops=[];files=[]
def op(pkg,kind,key,find,repl,count=1):
    src={'chunk':lambda:C[key]['content'],'tpl':lambda:T[str(key)]['content'],'res':lambda:R[str(key)]['content']}[kind]()
    n=src.count(find); assert n==count,(pkg,kind,key,n,count,find[:80])
    ops.append(dict(pkg=pkg,op='replace',kind=kind,key=str(key),find=find,repl=repl,count=count))
# ---------- P2 картинки
op('p2','tpl',8,'loading="eager" decoding="async"','loading="eager" fetchpriority="high" decoding="async"',7)
op('p2','chunk','page__image--big','<img src="','<picture style="display:block">[[npCover? &mode=`source`]]<img src="')
op('p2','chunk','page__image--big','htmlent]]`]]">','htmlent]]`]]" [[npCover? &mode=`size`]] loading="eager" fetchpriority="high" decoding="async"></picture>')
snip=r'''/* #5674 (kb, пакет 2): обложка статьи. mode=size — width/height, mode=source — WebP 780/1536 рядом с исходником.
   WebP только для обложки без кадрирования; нет исходника или GD — пустая строка, страница покажет прежний JPEG. */
$res = $modx->resource; if (!$res) return '';
$tv = $modx->getObject('modTemplateVar', ['name' => 'page__image--big']); if (!$tv) return '';
$val = $modx->getObject('modTemplateVarResource', ['tmplvarid' => $tv->get('id'), 'contentid' => $res->get('id')]);
$j = $val ? json_decode((string)$val->get('value'), true) : null; if (!is_array($j)) return '';
$s = $j['sourceImg'] ?? []; $c = $j['crop'] ?? [];
$w = (int)($c['width'] ?? 0); $h = (int)($c['height'] ?? 0); if ($w < 10 || $h < 10) return '';
if (($mode ?? '') === 'size') return 'width="' . $w . '" height="' . $h . '"';
if ((int)($c['x'] ?? 0) || (int)($c['y'] ?? 0) || $w != (int)($s['width'] ?? 0) || $h != (int)($s['height'] ?? 0)) return '';
$rel = ltrim((string)($s['src'] ?? ''), '/'); $file = MODX_BASE_PATH . $rel;
if (strpos($rel, '..') !== false || !preg_match('~\.(jpe?g|png)$~i', $rel) || !is_file($file) || !function_exists('imagewebp')) return '';
$dir = 'assets/neprosto/cover-webp/'; if (!is_dir(MODX_BASE_PATH . $dir)) @mkdir(MODX_BASE_PATH . $dir, 0755, true);
$set = []; $im = null;
foreach (array_unique([min(780, $w), $w]) as $tw) {
    $out = $dir . preg_replace('~[^a-z0-9-]+~i', '-', pathinfo($rel, PATHINFO_FILENAME)) . '-' . substr(md5($rel . filemtime($file)), 0, 8) . '-' . $tw . '.webp';
    if (!is_file(MODX_BASE_PATH . $out)) {
        if (!$im) { $im = @imagecreatefromstring((string)file_get_contents($file)); if (!$im) return ''; imagepalettetotruecolor($im); }
        $t = $tw < imagesx($im) ? imagescale($im, $tw, (int)round(imagesy($im) * $tw / imagesx($im)), IMG_BICUBIC) : $im;
        if (!$t || !imagewebp($t, MODX_BASE_PATH . $out, 82)) return '';
    }
    $set[] = '/' . $out . ' ' . $tw . 'w';
}
return '<source type="image/webp" srcset="' . implode(', ', $set) . '" sizes="(max-width: 860px) 100vw, 780px">';'''
ops.append(dict(pkg='p2',op='snippet',kind='snippet',key='npCover',value=snip,desc='Обложка статьи: размеры и WebP (#5674)'))
# lazy в кейсах: всё, кроме первой картинки страницы
def lazy(c,skip):
    n=[0]
    parts=re.split(r'(<!--.*?-->)',c,flags=re.S)
    def f(m):
        n[0]+=1
        t=m.group(0)
        if n[0]<=skip or 'loading=' in t: return t
        return '<img loading="lazy" decoding="async"'+t[4:]
    return ''.join(p if p.startswith('<!--') else re.sub(r'<img\b[^>]*>',f,p) for p in parts)
lz=[]
for i,r in R.items():
    if r['parent']==23 and r['published'] and r['template'] in (11,12,14) :
        skip=1 if r['template'] in (12,14) else (0 if 'np_ss_case' not in r['content'] else 0)
        n=lazy(r['content'],skip)
        if n!=r['content']:
            ops.append(dict(pkg='p2',op='set',kind='res',key=i,field='content',before=r['content'],value=n)); lz.append(i)
dims=json.load(open('dims.json'))
for i in (62,63,64,65,67,68,69):
    b=[o for o in ops if o['pkg']=='p2' and o['op']=='set' and o['key']==str(i)][0]['value']
    parts=re.split(r'(<!--.*?-->)',b,flags=re.S)
    def g(m):
        t=m.group(0); u=re.search(r'src="([^"]+)"',t)
        if not u or u.group(1) not in dims or re.search(r'\s(width|height)=',t): return t
        w,h=dims[u.group(1)]; return '<img width="%d" height="%d"'%(w,h)+t[4:]
    n=''.join(p if p.startswith('<!--') else re.sub(r'<img\b[^>]*>',g,p) for p in parts)
    if n!=b: ops.append(dict(pkg='p2b',op='set',kind='res',key=str(i),field='content',before=b,value=n))
# ---------- P5 шрифты
fonts={'MuseoSansRegular':'museo-400','MuseoSansBold':'museo-700','ProximaNova':'proximanova-400','ProximaNovaLight':'proximanova-300','ProximaNovaBold':'proximanova-700'}
for s,n in fonts.items(): files.append(dict(pkg='p5',op='put',path=f'assets/neprosto/fonts/{n}.woff2',b64=base64.b64encode(open(f'fonts-out/{s}.h.woff2','rb').read()).decode()))
css=open('src/assets/portfolio/css/style.css',encoding='utf-8',newline='').read()
ms=list(re.finditer(r'@font-face\s*\{[^}]*\}',css))
def ff(fam,n,w): return "@font-face {\n  font-family: '%s';\n  src: url('/assets/neprosto/fonts/%s.woff2') format('woff2');\n  font-style: normal;\n  font-weight: %s;\n  font-display: swap;\n}"%(fam,n,w)
block='\n'.join([ff('Museo','museo-400','400'),ff('Museo','museo-700','700'),ff('ProximaNova','proximanova-400','400'),ff('ProximaNova','proximanova-300','100'),ff('ProximaNova','proximanova-700','700')])
files.append(dict(pkg='p5',op='text',path='assets/portfolio/css/style.css',find=css[ms[0].start():ms[-1].end()],repl=block))
sc=open('src/assets/neprosto/design-20261018/site.css',encoding='utf-8',newline='').read()
for o,n in (('/assets/portfolio/fonts/Museo/MuseoSansBold.woff2','museo-700'),('/assets/portfolio/fonts/ProximaNova/ProximaNova.woff2','proximanova-400'),('/assets/portfolio/fonts/Museo/MuseoSansRegular.woff2','museo-400')):
    assert sc.count(o)==1; files.append(dict(pkg='p5',op='text',path='assets/neprosto/design-20261018/site.css',find=o,repl=f'/assets/neprosto/fonts/{n}.woff2'))
PN={'ProximaNova':'proximanova-400','ProximaNovaBold':'proximanova-700','ProximaNovaLight':'proximanova-300'}
for path,fam,m in (('fonts/Museo/Museo.css','Museo',{'MuseoSansRegular':'museo-400','MuseoSansBold':'museo-700'}),('fonts/Proxima-Nova/ProximaNova.css','Proxima Nova',PN)):
    t=open('src/'+path,encoding='utf-8',newline='').read()
    def g(x):
        b=x.group(0); nm=re.search(r"url\('([A-Za-z]+)\.eot'\)",b)
        if not nm or nm.group(1) not in m: return b
        w=re.search(r'font-weight:\s*(\w+)',b).group(1)
        return ff(fam,m[nm.group(1)],w)
    n=re.sub(r'@font-face\s*\{[^}]*\}',g,t); files.append(dict(pkg='p5',op='text',path=path,find=t,repl=n))
PRE='<link rel="preload" href="/assets/neprosto/fonts/proximanova-400.woff2" as="font" type="font/woff2" crossorigin>\n'
CSSL='<link rel="stylesheet" href="/assets/neprosto/design-20261018/site.css'
for ch in ('head','head_2019'): op('p5','chunk',ch,CSSL,PRE+CSSL)
# ---------- P6 звонок и тап-зоны
TEL='tel:[[++phone:replace=` ==`:replace=`-==`]]'
CALL='<a class="np-header__call" href="'+TEL+'" aria-label="Позвонить: [[++phone]]" data-goal="call_click"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21.5 16.9v2.7a1.9 1.9 0 0 1-2.1 1.9 18.6 18.6 0 0 1-8.1-2.9 18.3 18.3 0 0 1-5.6-5.6A18.6 18.6 0 0 1 2.8 4.8 1.9 1.9 0 0 1 4.7 2.7h2.7a1.9 1.9 0 0 1 1.9 1.6c.1.9.3 1.8.6 2.6a1.9 1.9 0 0 1-.4 2L8.4 10a15 15 0 0 0 5.6 5.6l1.1-1.1a1.9 1.9 0 0 1 2-.4c.8.3 1.7.5 2.6.6a1.9 1.9 0 0 1 1.8 2.2z"/></svg></a>\n'
op('p6','chunk','np_header','<button class="np-menu-toggle"',CALL+'<button class="np-menu-toggle"')
op('p6','tpl',6,'<span class="contacts-phone">[[++phone]]</span>','<a class="contacts-phone" href="'+TEL+'" data-goal="call_click" style="text-decoration:none">[[++phone]]</a>')
P6CSS='''
/* kb-p6 #5674: звонок в мобильной шапке и тап-зоны от 44px */
.np-header__call{display:none}
@media(max-width:1100px){
.np-header__call{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;margin-left:auto;flex:0 0 44px;text-decoration:none}
.np-js .np-header__call+.np-menu-toggle{margin-left:0}
.np-header{column-gap:16px}
.np-logo,.np-menu-toggle{min-height:44px}.np-logo{justify-content:center}
.np-nav a{min-height:44px;display:inline-flex;align-items:center}
.np-site .breadcrumbs-item,.np-site .np-filters .category-item{display:inline-flex;align-items:center;min-height:44px;min-width:44px}
.np-site .np-filters .category-item{justify-content:center}
.np-site span.breadcrumbs-item{min-height:0}
.np-site .breadcrumbs{padding-top:10px}
.np-footer__contact>a:not(.np-button),.np-footer__bottom nav a,.np-footer__social a,.np-footer__legal a,.np-footer__brand{display:inline-flex;align-items:center;min-height:44px;min-width:44px}
.np-footer__contact{gap:4px}.np-footer__bottom nav,.np-footer__legal{gap:0}.np-footer__social{column-gap:18px;row-gap:0}
.np-text-link,.np-support__links a,.np-kicker>a{position:relative}
.np-text-link:before,.np-support__links a:before,.np-kicker>a:before{content:"";position:absolute;left:-4px;right:-4px;top:50%;height:44px;transform:translateY(-50%)}
}
@media(min-width:701px) and (max-width:1100px){.np-header__cta{min-height:44px;display:inline-flex;align-items:center}}
@media(max-width:360px){.np-header{column-gap:6px}}
/* /kb-p6 */
'''
files.append(dict(pkg='p6',op='append',path='assets/neprosto/design-20261018/site.css',text=P6CSS))
# ---------- P7 цели
P7JS='''
/* kb-p7 #5674: цели Метрики на кнопках — data-goal и один обработчик. Новой кнопке достаточно data-goal="имя";
   ссылкам на форму, телефон, почту и мессенджеры без атрибута он проставляется по адресу. */
(()=>{
  const ID=27066311, auto=[[/#request$/,'cta_click'],[/^tel:/i,'call_click'],[/^mailto:/i,'email_click'],[/^https?:\\/\\/(t\\.me|wa\\.me|api\\.whatsapp\\.com|max\\.ru)\\//i,'messenger_click']];
  const goalOf=el=>{if(el.dataset.goal)return el.dataset.goal;const h=el.getAttribute('href')||'';const m=auto.find(([r])=>r.test(h));return m?m[1]:'';};
  document.querySelectorAll('a[href]').forEach(a=>{const g=goalOf(a);if(g)a.dataset.goal=g;});
  document.addEventListener('click',e=>{const el=e.target.closest&&e.target.closest('[data-goal],a[href]');if(!el)return;const g=goalOf(el);
    if(g&&typeof window.ym==='function')window.ym(ID,'reachGoal',g,{page:location.pathname});});
})();
/* /kb-p7 */
'''
files.append(dict(pkg='p7',op='append',path='assets/neprosto/design-20261018/site.js',text=P7JS))
op('p7','chunk','np_header','<a class="np-header__cta" href="/koordinatyi#request">','<a class="np-header__cta" href="/koordinatyi#request" data-goal="cta_click">')
op('p7','chunk','np_footer','<a href="/koordinatyi#request" class="np-button">','<a href="/koordinatyi#request" class="np-button" data-goal="cta_click">')
op('p7','chunk','np_footer','<a href="mailto:[[++e-mail]]">','<a href="mailto:[[++e-mail]]" data-goal="email_click">')
op('p7','chunk','np_footer','<a href="'+TEL+'">','<a href="'+TEL+'" data-goal="call_click">')
for t in (10,12): op('p7','tpl',t,'<a href="[[~7]]#request" class="invitation-button">','<a href="[[~7]]#request" class="invitation-button" data-goal="cta_click">')
op('p7','tpl',6,'class="contacts-item contacts-item_mail">','class="contacts-item contacts-item_mail" data-goal="email_click">')
ops.append(dict(pkg='p7',op='replace',kind='snippet',key='npArticleCta',find='<summary class="np-cta__button">',repl='<summary class="np-cta__button" data-goal="cta_click">',count=1)); assert d['snippets']['npArticleCta']['content'].count('<summary class="np-cta__button">')==1
ops.append(dict(pkg='p7',op='replace',kind='snippet',key='npLegacyContent',find='<a href="/koordinatyi#request" class="np-button">',repl='<a href="/koordinatyi#request" class="np-button" data-goal="cta_click">',count=1))
# версии css/js — отдельный служебный набор
for ch in ('head','head_2019'):
    op('ver','chunk',ch,'design-20261018/site.css?v=11','design-20261018/site.css?v=13')
    op('ver','chunk',ch,'design-20261018/site.js?v=9','design-20261018/site.js?v=10')
# ---------- P8 разметка
LD='''<script type="application/ld+json">
{ "@context": "https://schema.org", "@graph": [
 { "@type": "LocalBusiness", "@id": "https://ne-prosto.ru/#organization", "name": "Непросто", "alternateName": "Студия дизайна Непросто", "url": "https://ne-prosto.ru/", "logo": "https://ne-prosto.ru/favicon-192.png", "image": "https://ne-prosto.ru/favicon-192.png", "telephone": "[[++phone]]", "email": "[[++e-mail]]", "foundingDate": "2007",
   "address": { "@type": "PostalAddress", "addressCountry": "RU", "addressRegion": "Московская область", "addressLocality": "пгт Нахабино", "streetAddress": "Вокзальная, 25 корпус 3Б, 2 подъезд, 2 этаж, офис 110" },
   "openingHoursSpecification": { "@type": "OpeningHoursSpecification", "dayOfWeek": [ "Monday", "Tuesday", "Wednesday", "Thursday", "Friday" ], "opens": "11:00", "closes": "20:00" },
   "sameAs": [ "https://vk.com/public61050900", "https://yandex.ru/maps/org/studiya_neprosto/1075017343/" ] }[[*id:is=`1`:then=`,
 { "@type": "WebSite", "@id": "https://ne-prosto.ru/#website", "name": "Непросто", "alternateName": "Студия дизайна Непросто", "url": "https://ne-prosto.ru/", "inLanguage": "ru", "publisher": { "@id": "https://ne-prosto.ru/#organization" } }`]] ] }
</script>'''
ops.append(dict(pkg='p8',op='newchunk',kind='chunk',key='np_jsonld',value=LD,desc='JSON-LD студии и сайта: главная и контакты (#5675)'))
for t in (5,6):
    op('p8','tpl',t,'[[$scripts_2019]]','[[$scripts_2019]]\n[[$np_jsonld]]')
# ---------- P9 отзывы
op('p9','tpl',10,"<div class=\"opinion-author__status\">{$_pls['tv.position']?:''}</div>","<div class=\"opinion-author__status\">{$_pls['tv.position']?:''}</div>{if $id == 44}<div class=\"opinion-author__status\">Что делали: <a href=\"/portfolio/internet-magazin-topwaters\">интернет-магазин Topwaters</a></div>{elseif $id == 38}<div class=\"opinion-author__status\">Что делали: <a href=\"/portfolio/presentation-anglomania\">фирменный стиль и сайт</a></div>{/if}")
# ---------- P10 карты
def sm(args): return '[[pdoSitemap?\n    &showHidden=`1`\n'+args+'\n]]'
maps=[('sitemap-uslugi.xml','Карта: услуги',sm('    &parents=`0`\n    &resources=`18,19,20,22,103,11,12,13`')),
 ('sitemap-portfolio.xml','Карта: портфолио',sm('    &parents=`23`\n    &resources=`23`')),
 ('sitemap-blog.xml','Карта: блог',sm('    &parents=`2`\n    &resources=`2`')),
 ('sitemap-studiya.xml','Карта: студия',sm('    &parents=`9`\n    &resources=`1,7,9,-29`'))]
for a,n,c in maps: ops.append(dict(pkg='p10',op='newres',kind='res',key=a,title=n,value=c))
json.dump(dict(ops=ops,files=files),open('payload_a.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(ops),len(files),'lazy pages',lz)
