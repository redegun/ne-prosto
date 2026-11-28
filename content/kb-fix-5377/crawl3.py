import re, time, json, urllib.request
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(u):
    try: r = op.open(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 task5377-check'}), timeout=30); return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e: return e.code, e.read().decode('utf-8', 'replace')
_, sm = get('https://ne-prosto.ru/sitemap.xml'); locs = re.findall(r'<loc>([^<]+)</loc>', sm)
out = {}
for u in locs:
    st, h = get(u)
    main = h.split('id="np-main"', 1)[-1].rsplit('<footer', 1)[0]
    empt = []
    for t in re.findall(r'<img\b[^>]*>', main):
        if re.search(r"alt=(\"\"|'')", t) or 'alt=' not in t:
            s = re.search(r'src="([^"]+)"', t); c = re.search(r'class="([^"]*)"', t)
            empt.append(((s.group(1) if s else '?'), (c.group(1) if c else '')))
    out[u] = empt; time.sleep(1)
json.dump(out, open('crawl3.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
cnt = Counter()
for u, e in out.items():
    for s, c in e: cnt[s.split('/')[-1] + ' | ' + c] += 1
for u, e in out.items():
    if e: print(len(e), u)
print('--- by file (top 60)')
for k, v in cnt.most_common(60): print(v, k)
