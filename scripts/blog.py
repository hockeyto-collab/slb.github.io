"""Publish approved columns. Run python3 scripts/blog.py YYYYMMDD-slug [...] at project root.
Keep blog/archive.json newest first within each date. Supply only changed posts' media.
Existing essays, daily edition markers and other page content stay intact.
"""
from datetime import date
from html import escape as h
from pathlib import Path
from urllib.parse import urlsplit
import json,re,sys

ROOT='https://seniorlifebusiness.vercel.app/'
BLOG='최학희의 블로그'
def read(p):
    return Path(p).read_text(encoding='utf8')
def stamp(a):
    d=a['date']
    return f'<time datetime="{d}">{d.replace("-",". ")}</time>'
def url(a):
    return 'blog-'+a['id']+'.html'
def thumb(a):
    if 'cover' in a['images']:
        return f'<img class="bl-thumb" width="108" height="108" src="blog/{a["id"]}/thumb.webp" loading="lazy" alt="">'
    return '<span class="bl-thumb bl-print" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M27 8H9v33h30V25M17 18h4M17 32h14M24 24l2-7L38 5l5 5-12 12zM35 8l5 5"/></svg></span>'
def tile(a, full=False):
    intro=a.get('subtitle') or a['body'][0]
    detail=f'<span class="bl-intro">{h(intro)}</span>' if full else ''
    return f'''<a class="bl-tile" href="{url(a)}">{thumb(a)}<span class="bl-desc"><span class="bl-meta">{h(a["category"])} {stamp(a)}</span><strong>{h(a["title"])}</strong>{detail}</span></a>'''
def fill(src,html):
    result,n=re.subn('<!--blog:start-->.*?<!--blog:end-->',lambda m:'<!--blog:start-->\n'+html+'\n<!--blog:end-->',src,flags=re.S)
    if n!=1: raise ValueError('Check blog markers')
    return result
def teaser(a):
    return f'''<section class="rd-blog" id="blog" aria-label="{BLOG}">
<a href="{url(a)}" class="rd-article">{thumb(a)}<span><span class="bl-meta">{BLOG} {stamp(a)}</span><strong>{h(a["title"])}</strong></span></a>
<a href="blog.html" class="rd-more">블로그 모아보기<span aria-hidden="true"> →</span></a></section>'''
def shelf(posts):
    return f'''<section class="wrap bl-shelf" id="blog" aria-labelledby="bl-heading">
<div class="bl-top"><h2 id="bl-heading">{BLOG}</h2><a href="blog.html">전체 보기 →</a></div>
<div class="bl-grid">{''.join(tile(a) for a in posts[:4])}</div></section>'''
def page(content, header, footer, posts, post=None):
    hero=post or posts[0]
    meta='article' if post else 'website'
    title=post['title']+' | '+BLOG if post else BLOG+' | 시니어라이프비즈니스'
    desc=(post.get('subtitle') or ' '.join(post['body'])[:130]) if post else '최학희가 일상의 장면에서 읽어낸 시니어의 삶과 비즈니스 이야기.'
    link=ROOT+(url(post) if post else 'blog.html')
    image=ROOT+('blog/'+hero['id']+'/share.jpg' if 'cover' in hero['images'] else 'assets/slb-official.webp')
    schema={'@context':'https://schema.org','@type':'BlogPosting' if post else 'Blog','url':link,'name':title,'image':image,'inLanguage':'ko','author':{'@type':'Person','name':'최학희','url':ROOT+'profile.html'}}
    if post:
        schema.update(headline=post['title'],datePublished=post['date'],articleSection=post['category'],citation=[r['url'] for r in post['sources']])
    else:
        schema['blogPost']=[{'@type':'BlogPosting','headline':a['title'],'url':ROOT+url(a),'datePublished':a['date']} for a in posts]
    structured=json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
    return f'''<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(title)}</title><link rel="canonical" href="{link}">
<meta name="description" content="{h(desc)}"><meta property="og:type" content="{meta}">
<meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}">
<meta property="og:image" content="{image}"><meta property="og:url" content="{link}">
<meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="시니어라이프비즈니스">
<link rel="icon" href="assets/slb-official.webp">
<script type="application/ld+json">{structured}</script>
<link rel="stylesheet" href="style.css?v=teaching-model-20261127">
<link rel="stylesheet" href="institutional.css?v=20261212-1">
<link rel="stylesheet" href="inquiry.css?v=20261222">
<link rel="stylesheet" href="mobile-app.css?v=20261222-slb">
<link rel="stylesheet" href="slb-editorial.css?v=private-research-20270102">
<link rel="stylesheet" href="blog.css?v=20270102-reading">
<script defer src="assets/analytics-config.js?v=20261201-ga4"></script>
<script defer src="assets/site-analytics.js?v=20261218-dual"></script>
<script defer src="mobile-app.js?v=20270102-reading"></script>
<script defer src="blog.js?v=20270102-reading"></script>
</head><body class="institutional page-blog"><a class="skip-link" href="#main-content">본문 바로가기</a>
{header}
<main id="main-content"><div class="wrap bl-wrap">
<nav class="bl-nav" aria-label="시니어트렌드 읽기"><a href="daily.html#thoughts">최학희의 단상</a><a href="blog.html" aria-current="{'location' if post else 'page'}">{BLOG}</a><a href="daily.html#project-research">데일리 리서치</a></nav>
{content}</div></main>
{footer}
</body></html>
'''
def article(a):
    body='\n'.join(f'<h2>{h(p)}</h2>' if p in a.get('headings',[]) else f'<p>{h(p)}</p>' for p in a['body'])
    sub=f'<p class="bl-sub">{h(a["subtitle"])}</p>' if a.get('subtitle') else ''
    refs=''.join(f'<li><a href="{h(s["url"])}" rel="noopener noreferrer" target="_blank">{h(s["title"])} ↗</a></li>' for s in a['sources'])
    sources=f'<section class="bl-sources"><h2>참고 자료</h2><ul>{refs}</ul></section>' if refs else ''
    def art(key):
        path=f'blog/{a["id"]}/{key}.webp'
        return f'<a class="bl-art" href="{path}" target="_blank" rel="noopener"><img src="{path}" alt="{h(a["alt"][key])}" loading="lazy"></a>'
    comic=('<figure>'+art('comic')+'<figcaption>이야기를 바탕으로 재구성한 네 컷 웹툰입니다.</figcaption></figure>') if 'comic' in a['images'] else ''
    extra=''.join(f'<details><summary>{label} 보기</summary>{art(key)}</details>' for key,label in [('summary','한 장 요약'),('cover','표지')] if key in a['images'])
    tags=h(' '.join(a.get('tags',[])))
    return f'''<article class="bl-post">
<header><div class="bl-meta">{h(a['category'])} {stamp(a)}</div>
<h1>{h(a['title'])}</h1>{sub}<p class="bl-author">시니어트렌드를 읽어주는 사람, 최학희</p></header>
<div class="bl-body">{body}</div>
<div class="bl-tools"><a href="blog.html">← 블로그 목록</a><button type="button" id="bl-share" hidden>글 주소 복사</button><span role="status" id="bl-msg"></span></div>
{comic}{extra}{sources}<p class="bl-tags">{tags}</p>
</article>'''
def main(ids):
    posts=sorted(json.loads(read('blog/archive.json')),key=lambda x:x['date'],reverse=True)
    by_id={a['id']:a for a in posts}
    if len(by_id)!=len(posts) or not posts or not set(ids)<=by_id.keys():raise ValueError('Missing or duplicate blog post')
    for a in posts:
        key=a['id']
        if not re.fullmatch(r'[0-9]{8}-[a-z0-9-]+',key) or key[:8]!=date.fromisoformat(a['date']).strftime('%Y%m%d'):raise ValueError(key)
        if not a['body'] or not all(isinstance(x,str) and x.strip() for x in [a['title'],a['category'],*a['body']]):raise ValueError(key)
        for item in a['sources']:
            u=urlsplit(item['url'])
            if u.scheme not in ['http','https'] or not u.hostname or u.username or u.password or not item['title'].strip():raise ValueError(key)
        for kind in a['images']:
            if kind not in ('cover','summary','comic') or not a['alt'][kind].strip():raise ValueError(key)
            if key in ids and not Path(f'blog/{key}/{kind}.webp').is_file():raise ValueError('Missing artwork '+key)
        if key in ids and 'cover' in a['images']:
            for f in ['thumb.webp','share.jpg']:
                if not Path('blog',key,f).is_file():raise ValueError(f)
    home=read('index.html')
    header=re.search('<header class="site-header">.*?</header>',home,re.S)[0].replace(' aria-current="page"','')
    footer=re.search('<footer class="site-footer">.*?</footer>',home,re.S)[0]
    listing=f'''<div class="bl-main"><div class="bl-top"><h1>{BLOG}</h1><label hidden id="bl-find"><input type="search" placeholder="제목·주제·날짜 검색" aria-label="블로그 검색"></label></div>
<div class="bl-grid" id="bl-list">{''.join(tile(a,True) for a in posts)}</div><p id="bl-empty" role="status" hidden>일치하는 글이 없습니다. 다른 검색어로 찾아보세요.</p>
<button type="button" id="bl-more" hidden>더 보기</button></div>'''
    output={'index.html':fill(home,teaser(posts[0])),'blog.html':page(listing,header,footer,posts)}
    for key in ids:
        a=by_id[key]
        output[url(a)]=page(article(a),header,footer,posts,a)
    for name in ['daily.html','scripts/daily.template.html']:
        block=shelf(posts)
        output[name]=fill(read(name),block.replace('$','$$') if name.startswith('scripts/') else block)
    sitemap=re.sub(r' *<url><loc>'+re.escape(ROOT)+r'blog(?:-[0-9]{8}-[a-z0-9-]+)?\.html</loc>[^\n]+\n','',read('sitemap.xml'))
    pages=[('blog.html',posts[0]['date'])]+[(url(a),a['date']) for a in posts]
    rows=''.join(f'  <url><loc>{ROOT}{p}</loc><lastmod>{d}</lastmod></url>\n' for p,d in pages)
    output['sitemap.xml']=sitemap.replace('</urlset>',rows+'</urlset>')
    for name,value in output.items():Path(name).write_text(value,encoding='utf8')
    print('Blog posts:',len(posts),'latest:',posts[0]['title'])
if __name__=='__main__': main(sys.argv[1:])
