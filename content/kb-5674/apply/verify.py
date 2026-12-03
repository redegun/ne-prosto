import urllib.request,re,json,time,csv
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(u):
    open('req.log','a').write(u+'\n'); time.sleep(1.1)
    try:
        r=op.open(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 kb-check'}),timeout=40); return r.status,r.headers.get('Content-Type'),r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code,e.headers.get('Content-Type'),''
B='https://ne-prosto.ru/'
for s in ('sitemap.xml','sitemap-uslugi.xml','sitemap-portfolio.xml','sitemap-blog.xml','sitemap-studiya.xml','robots.txt'):
    c,t,x=get(B+s); L=re.findall(r'<loc>(.*?)</loc>',x)
    if s.startswith('sitemap'):
        import xml.dom.minidom as m; m.parseString(x.strip().encode()); print(s,c,t,len(L),'повторов',len(L)-len(set(L)),'sitemap-внутри',sum('sitemap' in l for l in L))
        globals()[s]=set(L)
    else: print(s,c,repr(x))
full=globals()['sitemap.xml']; parts=set().union(*[globals()[k] for k in ('sitemap-uslugi.xml','sitemap-portfolio.xml','sitemap-blog.xml','sitemap-studiya.xml')])
print('в полной, но не в частях',sorted(full-parts)); print('в частях, но не в полной',sorted(parts-full))
rows=list(csv.DictReader(open('titles-before-after.csv',encoding='utf-8-sig'),delimiter=';'))
import html; bad=0; K=[k for k in rows[0]]
for r in rows:
    c,t,x=get(r['url']); ti=html.unescape(re.search(r'<title>(.*?)</title>',x,re.S).group(1)); de=html.unescape(re.search(r'<meta name="description" content="(.*?)">',x,re.S).group(1))
    ok=c==200 and ti==r['title после'] and de==r['description после']
    if not ok: bad+=1; print('НЕ СОВПАЛО',r['url'],c,ti,'|',de[:80])
    if r['url'] in (B,B+'koordinatyi'):
        for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>',x,re.S):
            d=json.loads(j); print(r['url'],[ (g['@type'],g['@id'],g.get('telephone'),g.get('email'),(g.get('address') or {}).get('streetAddress')) for g in d['@graph']])
    if 'klientyi' in r['url']: print(re.findall(r'Что делали: .*?</div>',x))
print('заголовков проверено',len(rows),'ошибок',bad)
for u in ('uslugi/sajtyi','blog/kuda-propadayut-zayavki-iz-messendzherov'):
    pass
c,_,x=get(B+'net-takoj-stranicy-kb'); print('404?',c)
c,_,x=get(B+'kompaniya/vakansii/'); print('вакансии',c,re.findall(r'<meta name="description" content="(.*?)">',x),'LD',x.count('ld+json'))
c,_,x=get(B+'kompaniya/v-rolyax/'); print('команда',c,re.findall(r'<meta name="description" content="(.*?)">',x))
