"""Build one issue and the shared reading list, without external packages.
From the repository root: python3 scripts/daily.py daily/YYYYMMDD/issue.json
"""
from datetime import date
from pathlib import Path
from html import escape as esc
from urllib.parse import urlsplit
import json, re, sys
from string import Template
from thoughts import approved_thoughts, latest_thought, panel, teaser, replace_block, version_assets

home = 'https://seniorlifebusiness.vercel.app/'
base = home
categories = {"global":"글로벌 트렌드","business":"비즈니스 트렌드","life":"라이프스타일"}
icons = {
 'arrow':'M4 12h16m-6-6 6 6-6 6', 'next':'M9 6l6 6-6 6', 'cross':'M6 6l12 12M18 6L6 18',
 'out':'M5 19 19 5M6 5h13v13','down':'M12 4v15m-6-6 6 6 6-6',
 'download':'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
 'share':'M12 15V3M7 8l5-5 5 5M6 11H4v10h16V11h-2',
 'zoom':'M16 16l5 5M6 10h8m-4-4v8M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
 'stack':'M4 5h16M4 12h16M4 19h16', 'copy':'M9 8h11v13H9zM5 16H3V3h11v2'
}
def icon(k):
    return f'<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{icons[k]}"/></svg>'
def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
def save(path,data):
    Path(path).write_text(data,encoding='utf-8')
def valid(s):
    return isinstance(s,str) and s.strip()
def require(test,msg):
    if not test: raise ValueError(msg)
path=Path(sys.argv[1])
d=load(path)
iso=d['date']
day=date.fromisoformat(iso)
code=day.strftime('%Y%m%d')
folder=Path('daily')/code
require(path.resolve()==(folder/'issue.json').resolve(),'Wrong issue folder')
for file,fmt in [('brief.pdf',b'%PDF-'),('summary.png',b'\x89PNG'),('share.jpg',b'\xff\xd8')]:
    require((folder/file).read_bytes().startswith(fmt),'Check '+file)
no=d['number']
require(no==f"{(day-date(2026,12,18)).days+1:03d}",'Check issue number')
items=d['items']
require(all(valid(d[k]) for k in ('question','lede','comment')),'Missing editorial text')
require(len(items)==10 and len({i['url'] for i in items})==10,'10 different sources required')
require(len(d['highlights'])==3 and all(isinstance(n,int) and 1<=n<=10 for n in d['highlights']),'Check featured items')
require([items[n-1]['category'] for n in d['highlights']]==list(categories),'Select one feature in each category')
for i in items:
    u=urlsplit(i['url'])
    require(u.scheme in ('http','https') and u.hostname and not u.username and not u.password, 'Invalid source')
    require(i['category'] in categories and date.fromisoformat(i['published'])<=day and all(valid(i[k]) for k in ('topic','country','title','summary','source')),'Invalid item')
archive=Path('daily/archive.json')
editions=load(archive) if archive.exists() else []
record={k:d[k] for k in ['date','number','question']}
record['terms']=' '.join(dict.fromkeys(i[k] for i in items for k in ('topic','source','title','country')))
editions=[record]+[a for a in editions if a['date']!=iso]
editions.sort(key=lambda a:a['date'],reverse=True)
latest=editions[0]['date']==iso
slug='daily-'+code+'.html'
index=Path('index.html').read_text()
approved=approved_thoughts()
latest_essay=latest_thought(approved)
header=re.search('<header class="site-header">.*?</header>',index,re.S)[0].replace(' aria-current="page"','').replace('class="daily-nav"','class="daily-nav" aria-current="page"')
footer=re.search('<footer class="site-footer">.*?</footer>',index,re.S)[0]
require('daily.html' in header,'Missing daily navigation')
picks=[];rows=[]
for n,i in enumerate(items,1):
    item={k:esc(v) for k,v in i.items() if isinstance(v,str)}
    cat=i['category']
    name=categories[cat]
    title=item['title']
    meta=f"{item['country']} · {item['source']} &nbsp; {i['published'].replace('-', '. ')}"+(' 갱신' if i.get('updated') else '')
    rows.append(f'''<article class="dt-row {cat}" id="story-{n}" data-area="{cat}" tabindex="-1">
<span class="dt-no">{n:02}</span>
<div><div class="dt-tags"><b>{name}</b><span>{item['country']} · {item['topic']}</span></div>
<h3>{title}</h3><p>{item['summary']}</p>
<div class="dt-source">{meta}</div></div>
<a class="dt-original" data-source="{n}" href="{item['url']}" target="_blank" rel="noopener noreferrer" aria-label="{item['source']} 원문 보기, {title} (새 창)">원문 보기 {icon('out')}</a></article>''')
for n in d['highlights']:
    i=items[n-1]
    picks.append(f'''<a class="dt-pick {i['category']}" href="#story-{n}"><span class="dt-tags"><b>{categories[i['category']]}</b><span>{esc(i['country'])}</span>{icon('arrow')}</span><h3>{esc(i.get('pick') or i['title'])}</h3><p>{esc(i.get('note') or i['summary'])}</p></a>''')
filters=''.join(f'<button type="button" data-choice="{k}" aria-pressed="{str(k=="all").lower()}">{v} <span>{sum(k=="all" or i["category"]==k for i in items)}</span></button>' for k,v in {'all':'전체',**categories}.items())
q=esc(d['question']);desc=esc(d['lede'])
stamp=day.strftime('%Y. %m. %d.')+' '+'월화수목금토일'[day.weekday()]+'요일'
related=[('trend-2027','publication.html#research-trend-2027','시니어 트렌드 2027','초고령사회 대전환 지도'),('magazine-business','magazine.html#magazine-business','시니어 비즈니스','왜 안 팔릴까?'),('magazine-marketing','magazine.html#magazine-marketing','시니어 마케팅','왜 계약 앞에서 멈출까?'),('magazine-gap-01','magazine.html#magazine-gap-01','시니어 시장의 빈틈 1','생활 속 사업 기회')]
books=''.join(f'<a href="{href}"><span><img loading="lazy" alt="" src="assets/{img}.webp"></span><b>{name}</b><small>{sub} {icon("arrow")}</small></a>' for img,href,name,sub in related)
def render(is_latest):
    target='daily.html' if is_latest else slug
    schema={'@context':'https://schema.org','@type':'Article','headline':d['question'],'datePublished':iso,'url':home+slug,'inLanguage':'ko','image':home+str(folder)+'/share.jpg','author':{'@type':'Person','name':'최학희','url':home},'isPartOf':{'@type':'Periodical','name':'Daily Trend Research','url':home+'daily.html'},'citation':[i['url'] for i in items]}
    schema.update({'@id':home+slug+'#article','author':{'@id': 'https://seniorlifebusiness.vercel.app/#choi-hockey', '@type': 'Person', 'name': '최학희', 'url': 'https://seniorlifebusiness.vercel.app/profile.html'},'publisher':{'@id': 'https://seniorlifebusiness.vercel.app/#organization', '@type': 'Organization', 'name': '시니어라이프비즈니스', 'url': 'https://seniorlifebusiness.vercel.app/'}})
    html=Template(Path('scripts/daily.template.html').read_text()).substitute(
        header=header,footer=footer,stamp=stamp,date=iso,no=no,question=q,description=desc,
        comment=esc(d['comment']),folder=folder,code=code,slug=slug,root=home,target=target,
        schema=json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c'),
        picks='\n'.join(picks),rows='\n'.join(rows),filters=filters,books=books,
        latest='' if is_latest else '<a class="dt-latest" href="daily.html">최신호 보기 '+icon('arrow')+'</a>',
        **{k:icon(k) for k in icons})
    essay=latest_essay if is_latest else latest_thought(approved, iso)
    if essay:
        html=version_assets(replace_block(html, panel(essay)))
    save(target,html)
if latest:
    def update(match):
        s,c1=re.subn(r'<time datetime="[^"]+">[^<]+</time>',f'<time datetime="{iso}">{day:%m.%d}</time>',match[0])
        s,c2=re.subn(r'<strong class="daily-entry-question">.*?</strong>',lambda m:'<strong class="daily-entry-question">'+q+'</strong>',s,flags=re.S)
        require(c1==c2==1,'Missing date or headline')
        return s
    index,count=re.subn('<!--daily:start-->.*?<!--daily:end-->',update,index,flags=re.S)
    require(count==1,'Missing homepage marker')
    render(True)
    if latest_essay:
        index=version_assets(replace_block(index,teaser(latest_essay)))
        if 'src="thoughts.js?' not in index:
            index=index.replace('</head>', '<script defer src="thoughts.js?v=20270102-reading"></script>\n</head>', 1)
    save('index.html',index)
render(False)
sitemap=Path('sitemap.xml').read_text()
sitemap=re.sub(r' *<url><loc>'+re.escape(base)+r'daily(?:-\d{8})?\.html</loc>[^\n]+\n','',sitemap)
sitemap=re.sub('(<loc>'+re.escape(base)+r'</loc><lastmod>)[^<]*',lambda m:m[1]+editions[0]['date'],sitemap)
links=[('daily.html',editions[0]['date'])]+[('daily-'+a['date'].replace('-','')+'.html',a['date']) for a in editions]
save('sitemap.xml',sitemap.replace('</urlset>',''.join(f'  <url><loc>{base}{file}</loc><lastmod>{dt}</lastmod></url>\n' for file,dt in links)+'</urlset>'))
save(archive,json.dumps(editions,ensure_ascii=False,indent=2)+'\n')
print('Published locally:',slug,'latest:',latest,'archive:',len(editions))
