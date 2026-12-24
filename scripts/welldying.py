"""Run from the site root: python3 scripts/welldying.py welldying/YYYYMMDD/issue.json"""
from datetime import date
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit
import json
import sys
import re

start=date(2026,12,21)
def ensure(test, message):
    if not test: raise ValueError(message)
def stamp(d):
    return d.replace('-','')
def issue_no(day):
    return f'{(date.fromisoformat(day)-start).days+1:03d}호'
def text(value):
    ensure(isinstance(value,str) and value.strip(), 'Missing text')
    ensure(not any(x in value.lower() for x in ('libfile_', 'sandbox:', 'chatgpt.com/library', '관리자 전용')), 'Private material')
    return esc(value.strip())
def save(p,s):
    Path(p).write_text(s, encoding='utf-8')
source=Path(sys.argv[1])
data=json.loads(source.read_text(encoding='utf-8'))
d=data['date']
ensure(start<=date.fromisoformat(d) and date.fromisoformat(d).isoformat()==d,'Invalid date')
key=stamp(d)
folder='welldying/'+key
ensure(source==Path(folder)/'issue.json','Check the date folder')
ensure((source.parent/'brief.pdf').read_bytes().startswith(b'%PDF-'),'Check brief.pdf')
ensure((source.parent/'summary.png').read_bytes().startswith(b'\x89PNG'),'Check summary.png')
ensure(set(data)=={'date','question','lead','items'},'Public fields only')
question,lead=text(data['question']),text(data['lead'])
items=data['items']
ensure(len(items)==10,'Expect ten stories')
picks=[]
other=[]
for i,story in enumerate(items):
    ensure(not set(story)-{'title','source','url','note'},'Public fields only')
    title,src=text(story['title']),text(story['source'])
    raw=story['url']
    u=urlsplit(raw)
    ensure(u.scheme in ('https','http') and u.hostname and not u.username and not u.password and not any(c in raw for c in '\r\n\t '),'Invalid source link')
    url=text(raw)
    cat=0 if i<4 else 1 if i<7 else 2
    topic=('국내외 정책·연구','비즈니스·현장','가족·생활')[cat]
    if story.get('note'):
        picks.append((cat,f'<article><span>{topic}</span><h3>{title}</h3><p>{text(story["note"])}</p><a href="{url}" target="_blank" rel="noopener noreferrer">{src} · 원문</a></article>'))
    else:
        other.append(f'<li><a href="{url}" target="_blank" rel="noopener noreferrer"><b>{title}</b><span>{src}</span></a></li>')
ensure([x[0] for x in picks]==[0,1,2],'One highlight per category')
archive=Path('welldying/archive.json')
previous=json.loads(archive.read_text(encoding='utf-8')) if archive.exists() else []
old={p['date']:p for p in previous}
ensure(not old or d>=max(old),'Do not overwrite a newer front page')
old[d]={'date':d,'question':data['question']}
rows=[old[v] for v in sorted(old,reverse=True)]
def archive_section():
    links = []
    for row in rows:
        day = row['date']
        links.append(
            f'<li><a href="welldying-{stamp(day)}.html">'
            f'<time datetime="{day}">{day.replace("-", ". ")} · {issue_no(day)}</time>'
            f'<b>{text(row["question"])}</b></a></li>'
        )
    recent, older = links[:5], links[5:]
    more = ''
    if older:
        more = (
            '<details><summary><span>전체 보기</span><span>접기</span></summary>'
            f'<ul>{"".join(older)}</ul></details>'
        )
    return (
        '<section id="archive" aria-labelledby="archive-heading">'
        f'<h2 id="archive-heading">날짜별 리서치</h2><ul>{"".join(recent)}</ul>{more}</section>'
    )

# Only the newest page is republished daily. Keep dated pages current as well.
refresh_archive = """<script>
(async () => {
  const archive = document.getElementById('archive');
  try {
    const response = await fetch('welldying.html', {cache: 'no-cache'});
    if (!response.ok) return;
    const page = new DOMParser().parseFromString(await response.text(), 'text/html');
    const next = page.getElementById('archive');
    if (!next || !next.querySelector('time') ||
        next.querySelector('time').dateTime <= archive.querySelector('time').dateTime) return;
    const more = next.querySelector('details');
    if (more && archive.querySelector('details[open]')) more.open = true;
    archive.replaceChildren(...next.children);
  } catch {
    // Keep the issue's built-in list available offline.
  }
})();
</script>"""
urlbase='https://seniorlifebusiness.vercel.app/'
dated='welldying-'+key+'.html'
def render(latest):
    current='welldying.html' if latest else dated
    base_url, article_path, pubdate, headline, image, sources = urlbase,dated,d,data["question"],urlbase+folder+"/summary.png",items
    schema = {'@context':'https://schema.org','@type':'Article','@id':base_url+article_path+'#article','url':base_url+article_path,'headline':headline,'datePublished':pubdate,'author':{'@id': 'https://seniorlifebusiness.vercel.app/#choi-hockey', '@type': 'Person', 'name': '최학희', 'url': 'https://seniorlifebusiness.vercel.app/profile.html'},'publisher':{'@id': 'https://seniorlifebusiness.vercel.app/#organization', '@type': 'Organization', 'name': '시니어라이프비즈니스', 'url': 'https://seniorlifebusiness.vercel.app/'},'image':image,'inLanguage':'ko-KR','citation':[x['url'] for x in sources]}
    article_json=json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
    bottom = archive_section() + ('' if latest else refresh_archive)
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{question} | 최학희의 웰다잉 한 장 리서치</title>
<meta name="description" content="{lead}"><meta name="author" content="최학희">
<script type="application/ld+json">{article_json}</script>
<link rel="canonical" href="{urlbase}{current}"><meta property="og:type" content="article"><meta property="og:title" content="{question}">
<meta property="og:description" content="{lead}"><meta property="og:url" content="{urlbase}{current}"><meta property="og:image" content="{urlbase}{folder}/summary.png">
<link rel="stylesheet" href="welldying.css?v=20261222-archive">
<script defer src="assets/analytics-config.js?v=20261201-ga4"></script>
<script defer src="assets/site-analytics.js?v=20261218-dual"></script>
<style id="wd-ask-style">
header nav.frame a{{white-space:nowrap}}
header nav.frame .wd-ask{{display:inline-flex;align-items:center;justify-content:center;background:#0f6766;color:#fff;border-radius:7px;min-height:44px;padding:0 16px}}
@media(max-width:480px){{header nav.frame{{width:calc(100% - 24px);gap:10px;font-size:.9rem}}header nav.frame .brand{{font-size:.965rem;letter-spacing:-.06em}}header nav.frame .wd-ask{{padding-inline:10px}}}}
@media(max-width:365px){{header nav.frame{{width:calc(100% - 18px);gap:7px;font-size:.875rem;letter-spacing:-.05em}}header nav.frame .brand{{font-size:.9rem}}header nav.frame .brand small{{display:none}}header nav.frame .wd-ask{{padding-inline:7px}}}}
@media(max-width:319px){{header nav.frame .brand{{display:flex;align-items:center;font-size:0}}header nav.frame .brand small{{display:block;font-size:.75rem;letter-spacing:0;white-space:normal;max-width:6.4em;margin:0}}}}
</style>
<!-- SLB mobile navigation -->
<link rel="stylesheet" href="mobile-app.css?v=20261222-dashboard">
<script defer src="mobile-app.js?v=20261222-dashboard"></script>
</head><body>
<header><nav class="frame" aria-label="주요 메뉴"><a class="brand" href="index.html">시니어라이프비즈니스<small>SENIOR LIFE BUSINESS</small></a><a href="index.html#senior-projects">프로젝트</a><a href="#archive">지난 호</a><a class="wd-ask" href="contact.html">문의</a></nav></header>
<main class="frame">
<div class="mast"><div><h1><a href="welldying.html">웰다잉 한 장 리서치</a></h1><time datetime="{d}">{d.replace('-','. ')} · {issue_no(d)}</time></div></div>
<section class="hero" aria-label="오늘의 질문"><div class="copy"><span>오늘의 질문</span><h2>{question}</h2><p>{lead}</p>
<div class="files"><a href="{folder}/brief.pdf" target="_blank" rel="noopener">10건 전체 보기 <small>PDF</small></a><a href="{folder}/summary.png" target="_blank" rel="noopener">TOP 3 이미지</a></div></div>
<img src="assets/senior-projects/well.webp" alt="창가에서 손을 맞잡고 이야기를 나누는 모녀" width="762" height="508"></section>
<section class="top"><h2>오늘의 TOP 3</h2><div class="picks">{''.join(v for c,v in picks)}</div></section>
<details><summary>이날의 다른 소식 7건</summary><ul>{''.join(other)}</ul></details>
{bottom}</main><footer><div class="frame"><a href="index.html">최학희 · 시니어라이프비즈니스</a><a href="daily.html">데일리 리서치</a></div></footer></body></html>
"""
save(dated,render(False))
save('welldying.html',render(True))
save(archive,json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print(d,issue_no(d),len(rows),'issue(s),',len(items),'sources')


# Include sitemap.xml in the same public release when working from a sparse checkout.
sm = Path('sitemap.xml')
if sm.is_file():
    base = urlbase
    xml = sm.read_text(encoding='utf-8')
    if '</urlset>' not in xml or base not in xml: raise ValueError('Fetch current sitemap.xml')
    xml = re.sub(r' *<url><loc>'+re.escape(base)+r'welldying(?:-\d{8})?\.html</loc>[^\n]*\n','',xml)
    dates = [date.fromisoformat(row['date']) for row in rows]
    links = [('welldying.html',max(dates))]+[('welldying-'+v.strftime('%Y%m%d')+'.html',v) for v in sorted(set(dates),reverse=True)]
    rows_xml = ''.join(f'  <url><loc>{base}{file}</loc><lastmod>{v.isoformat()}</lastmod></url>\n' for file,v in links)
    sm.write_text(xml.replace('</urlset>',rows_xml+'</urlset>'),encoding='utf-8')
