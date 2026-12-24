#!/usr/bin/env python3
"""Build AgeTech (from repo root): python3 agetech/publish.py agetech/YYYYMMDD.json
Inputs: this script, dated JSON, issues.json. Needs fonttools, Noto CJK TTC,
qrcode, pypdf and reportlab. Uses the same embedded Korean font method as seniorcare.
Outputs: dated PDF and HTML, latest HTML and issues.json. Keep old files intact.
"""
import sys
from html import escape as esc
import datetime as dt
import io
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import qrcode
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont as OpenType
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


NAVY, TEAL, BLACK, GRAY, RULE = '#102F40','#046959','#152F3B','#48616B','#CDDAD9'
W, H = A4
NAME = '에이지테크 데일리 브리핑'
BY = '최학희 · 시니어라이프비즈니스'
SITE = 'https://seniorlifebusiness.vercel.app/'
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
def register_font(weight, characters):
    """Embed only required outlines. No external requests or temporary fonts."""
    source = Path('/usr/share/fonts/opentype/noto') / f'NotoSansCJK-{weight}.ttc'
    with OpenType(source, fontNumber=1, lazy=True) as face:
        cmap = face.getBestCmap()
        codes = sorted(set(map(ord, characters + ' ')))
        missing = [chr(i) for i in codes if i not in cmap]
        if missing:
            raise ValueError(f'글꼴에 없는 문자 {missing!r}')
        mapping = {code: cmap[code] for code in codes}
        names = ['.notdef'] + sorted(set(mapping.values()))
        base = face.getGlyphSet()
        glyphs = {}
        for name in names:
            pen = TTGlyphPen(None)
            base[name].draw(Cu2QuPen(pen, 0.8, reverse_direction=True))
            glyphs[name] = pen.glyph()
        fb = FontBuilder(face['head'].unitsPerEm, isTTF=True)
        fb.setupGlyphOrder(names)
        fb.setupCharacterMap(mapping)
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics({name: face['hmtx'][name] for name in names})
        fb.setupHorizontalHeader(ascent=960, descent=-288)
        fb.setupNameTable({'familyName':'SLB Brief KR', 'styleName':weight,
                           'fullName':'SLB Brief KR '+weight, 'psName':'SLBBriefKR-'+weight,
                           'copyright':face['name'].getDebugName(0) or '',
                           'licenseDescription':face['name'].getDebugName(13) or ''})
        fb.setupOS2(sTypoAscender=960, sTypoDescender=-288, usWinAscent=1160,
                    usWinDescent=288, usWeightClass=700 if weight=='Bold' else 400)
        fb.setupPost()
        fb.setupMaxp()
        buf = io.BytesIO()
        fb.save(buf)
        buf.seek(0)
        fonts.registerFont(TTFont(weight, buf))



def validate(data):
    day = dt.date.fromisoformat(data['date'])
    items = data['items']
    if not (3 <= len(items) <= 10 and len(set(i['url'] for i in items)) == len(items)):
        raise ValueError("Distinct sources required, 3–10")
    if len(data['checks']) != 3 or len(data['question'].splitlines()) != 2:
        raise ValueError("Need three meeting checks and two headline lines")
    for n, item in enumerate(items):
        url = urlsplit(item['url'])
        if url.scheme not in ('https','http') or not url.hostname or url.username or dt.date.fromisoformat(item['date'])>day:
            raise ValueError("Invalid source or date")
        required = 'source country title detail category check'
        if n < 3: required += ' brief stage metric key'
        if not all(item[k].strip() for k in required.split()):
            raise ValueError("Missing fields")
    return day

def pdf_bytes(issue, page, date):
    items=issue['items']
    urls=[x['url'] for x in items]
    consult=page+'?via=pdf#consult'
    read=page+'?via=pdf#check'
    qrurl=page+'?via=qr#check'
    INK=BLACK
    used = {'Regular': [], 'Bold': []}
    for draw in (False, True):
        if draw:
            for weight, runs in used.items():
                register_font(weight, ''.join(runs))
        stream = io.BytesIO()
        pdf = canvas.Canvas(stream, pagesize=A4, pageCompression=1, invariant=1)
        pdf.setDateFormatter(lambda *_: date.strftime('D:%Y%m%d'))
        pdf.setTitle(f'{NAME} | {date.isoformat()}')
        pdf.setAuthor(BY)
        pdf.setSubject(issue['question'])
        pdf.setCreator('Senior Life Business')

        def box(x, y, w, h, color):
            pdf.setFillColor(HexColor(color))
            pdf.rect(x, H-y-h, w, h, fill=1, stroke=0)

        def label(x, y, line, size, color=INK, bold=False, width=None,
                  right=False, minimum=None, link=None):
            line = re.sub(r'\s+', ' ', line).strip()
            weight = 'Bold' if bold else 'Regular'
            if not draw:
                used[weight].append(line)
                return 0
            length = fonts.stringWidth(line, weight, size)
            if width and length > width:
                size = size * width / length
                if size < (minimum or 8):
                    raise ValueError(f'문장을 줄여 주세요 ({size:.1f}pt) {line}')
                length = width
            if right:
                x -= length
            pdf.setFont(weight, size)
            pdf.setFillColor(HexColor(color))
            pdf.drawString(x, H-y, line)
            if link:
                box(x, y+2.7, length, 0.48, '#72AAA4')
                pdf.linkURL(link, (x-3, H-y-5, x+length+2, H-y+size+5),
                            relative=0, thickness=0)
            return length


        def linkarea(x,y,w,h,href):
            if draw:
                pdf.linkURL(href,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
        def text(x,y,value,size,width,ink=BLACK,b=False,minimum=9):
            label(x,y,value,size,ink,b,width,minimum=minimum)
        # Brand line and cover. The image depicts the theme, not a specific study.
        x=29
        R=W-x
        box(x,24,5,25,TEAL)
        label(42,35,'SENIOR LIFE BUSINESS     /     AGE TECH',9.2,TEAL,True)
        label(42,50,NAME,13.2,NAVY,True)
        label(R,35,date.strftime('%Y. %m. %d')+'   '+'월화수목금토일'[date.weekday()]+'요일',10.6,NAVY,True,right=True)
        label(R,50,BY,9.3,GRAY,right=True)
        box(x,62,W-2*x,141,NAVY)
        if draw:
            pdf.drawImage(str(HERE/'cover.jpg'), R-211.5,H-203,211.5,141)
        text(46,86, '오늘의 질문    /    '+issue['focus'],10,289,'#92EBDD',True)
        for i,line in enumerate(issue['question'].splitlines()):
            text(45,120+31*i,line,24,290,'#FFFFFF',True,17)
        text(46,183,issue['meeting'],10.2,291,'#DCEFED',False,9.1)
        linkarea(29,62,W-58,141,page+'?via=pdf')
        label(x,232,'오늘의 핵심',14,NAVY,True)
        label(x+76,232,'TOP 3',12,TEAL,True)
        label(R,232,'제목을 누르면 원문으로 연결됩니다',9.1,GRAY,right=True)
        box(x,242,W-2*x,1,NAVY)
        for n,row in enumerate(items[:3]):
            y=242+n*82
            text(x+2,y+34,row['key'],20,97,TEAL,True,15)
            text(x+2,y+54,row['metric'],9.5,98,GRAY,True)
            text(144,y+23,row['title'],13.5,309,NAVY,True,11.1)
            src=row['source']+'  '+row['date'][5:].replace('-','.')
            label(R,y+23,src,9,GRAY,False,100,True,minimum=8.5)
            text(144,y+43,row['brief'],10.6,421,BLACK,False,9.25)
            text(144,y+63,'제안',10,33,TEAL,True)
            text(172,y+63,row['check'],10.45,393,TEAL,True,9.4)
            box(x,y+82,W-2*x,.6,RULE)
            linkarea(x,y+2,W-2*x,77,row['url'])
        more=items[3:]
        if more:
            label(x,516,'함께 볼 사례',13.6,NAVY,True)
            label(300,516,'회의에서 확인할 일',10.2,TEAL,True)
            box(x,525,W-2*x,.8,NAVY)
            for idx,row in enumerate(more):
                y=525+idx*25.5
                label(x+1,y+17,'%02d'%(idx+4),9.5,TEAL,True)
                text(x+23,y+17,row['country'],9.1,28,GRAY,False,8.7)
                text(x+56,y+17,row['title'],10.45,207,BLACK,True,9.25)
                text(300,y+17,row['check'],10.15,263,BLACK,False,9.2)
                box(x,y+25.5,W-2*x,.5,RULE)
                linkarea(x,y+.4,W-2*x,24,row['url'])
        box(x,722,W-2*x,94,'#E3F4EF')
        label(44,745,'최학희의 현장 제안',9.7,TEAL,True)
        label(44,768,'우리 회사의 도입 준비도, 세 가지 질문으로 점검해 보세요.',14,NAVY,True,width=410,minimum=12)
        linkarea(39,730,418,44,read)
        label(44,793,'사례 해설과 회의용 점검표 열기  →',11,TEAL,True,link=read)
        label(261,793,'교육·컨설팅 문의  →',10.6,NAVY,True,link=consult)
        if draw:
            qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=4)
            qr.add_data(qrurl)
            qr.make(fit=True)
            grid=qr.get_matrix()
            d=79/len(grid)
            box(R-88,729.5,79,79,'#FFFFFF')
            for j,row in enumerate(grid):
                for i,dark in enumerate(row):
                    if dark: box(R-88+i*d,729.5+j*d,d+.045,d+.045,'#052C38')
            linkarea(R-88,729.5,79,79,read)
        label(x,830,'seniorlifebusiness.vercel.app/agetech.html',8.6,GRAY,False,link=SITE+'agetech.html')
        label(R,830,'발행일 기준  ·  제안은 필자의 해석입니다.  사진은 이해를 돕기 위한 이미지입니다.',8.0,GRAY,right=True)
        pdf.showPage()
        pdf.save()
    raw=stream.getvalue()
    pages=PdfReader(io.BytesIO(raw)).pages
    assert len(pages)==1
    links=[r.get_object()['/A']['/URI'] for r in pages[0]['/Annots']]
    assert set([*urls,read,consult]).issubset(links)
    return raw


def webpage(v, date, slug, issues, latest):
    title = ' '.join(v['question'].splitlines())
    display = date.strftime('%Y. %m. %d')+'  '+'월화수목금토일'[date.weekday()]+'요일'
    url = SITE+slug
    name = 'agetech.html' if latest else slug
    stamp = date.strftime('%Y%m%d')
    pdf = 'agetech/'+stamp+'.pdf'
    short = '에이지테크 데일리 브리핑' if latest else title
    articles = v['items']
    def source(r):
        return f"""<a class="source" target="_blank" rel="noopener noreferrer" href="{esc(r['url'])}">{esc(r['source'])} · {r['date'].replace('-','.')} <span>원문 ↗</span></a>"""
    def maincase(i,r):
        tag = r['metric']
        if r['stage'] not in tag and not (r['stage'].endswith('사례') and tag.endswith('사례')):
            tag += ' · ' + r['stage']
        return f"""
<article class="case" id="item{i}">
  <div class="num">{esc(r['key'])}</div>
  <div class="meta">{esc(tag)}</div>
  <h3>{esc(r['title'])}</h3>
  <p>{esc(r['detail'])}</p>
  <div class="tip"><b>실무 제안</b><p>{esc(r['tip'])}</p></div>
  {source(r)}
</article>"""
    def story(i,r):
        return f"""<details class="news" id="item{i}">
<summary><span class="rank">{i:02d}</span><span class="topic">{esc(r['country'])}  /  {esc(r['category'])}</span><b>{esc(r['title'])}</b><span class="plus" aria-hidden="true"></span></summary>
<div class="reading"><p>{esc(r['detail'])}</p><p class="action"><b>실무 제안</b> {esc(r['check'])}</p>{source(r)}</div></details>"""
    prompts=''.join(f"""<label><input type="checkbox" data-next="{esc(n)}"><span><strong>{esc(q)}</strong>{esc(h)}</span></label>""" for q,h,n in v['checks'])
    top=''.join(maincase(i,r) for i,r in enumerate(articles[:3],1))
    extra=''.join(story(i,r) for i,r in enumerate(articles[3:],4))
    if extra:
        extra=f"""<section id="news"><div class="section-title"><h2>함께 볼 사례 <em>{len(articles)-3}건</em></h2><button class="js" id="expand" type="button">모두 펼치기</button></div>{extra}</section>"""
    def entry(row):
        d = dt.date.fromisoformat(row['date'])
        fixed = 'agetech-'+d.strftime('%Y%m%d')+'.html'
        return f"""<li><a href="{fixed}"><time datetime="{d.isoformat()}">{d.strftime('%Y.%m.%d')}</time> {esc(row['question'])}<span aria-hidden="true">↗</span></a></li>"""
    base_url, article_path, pubdate, headline, image, sources = SITE,slug,date.isoformat(),title,SITE+"agetech/cover.jpg",articles
    schema = {'@context':'https://schema.org','@type':'Article','@id':base_url+article_path+'#article','url':base_url+article_path,'headline':headline,'datePublished':pubdate,'author':{'@id': 'https://seniorlifebusiness.vercel.app/#choi-hockey', '@type': 'Person', 'name': '최학희', 'url': 'https://seniorlifebusiness.vercel.app/profile.html'},'publisher':{'@id': 'https://seniorlifebusiness.vercel.app/#organization', '@type': 'Organization', 'name': '시니어라이프비즈니스', 'url': 'https://seniorlifebusiness.vercel.app/'},'image':image,'inLanguage':'ko-KR','citation':[x['url'] for x in sources]}
    article_json=json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
    archive=''.join(map(entry,issues[:5]))
    question='<br>'.join(map(esc,v['question'].splitlines()))
    return f"""<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(short)} | {'최학희의 시니어라이프비즈니스' if latest else '최학희의 에이지테크 데일리 브리핑'}</title>
<meta name="description" content="{esc(title+' '+v['lead'])}">
<meta name="author" content="최학희">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:locale" content="ko_KR"><meta property="og:type" content="article">
<meta property="og:site_name" content="시니어라이프비즈니스">
<meta property="og:title" content="{esc(title)} | 에이지테크 브리핑">
<meta property="og:description" content="{display} · 최학희가 고른 국내외 {len(articles)}가지 사례와 실무 제안, 우리 조직의 도입 점검표">
<meta property="og:image" content="{SITE}agetech/cover.jpg"><meta property="og:url" content="{SITE}{name}">
<meta property="article:published_time" content="{date.isoformat()}">
<script type="application/ld+json">{article_json}</script>
<link rel="canonical" href="{SITE}{name}">
<link rel="stylesheet" href="agetech/style.css?v=1">
<script defer src="assets/analytics-config.js?v=20261201-ga4"></script>
<script defer src="assets/site-analytics.js?v=20261222at"></script>
<script defer src="agetech/brief.js?v=1"></script>
<!-- SLB mobile navigation -->
<link rel="stylesheet" href="mobile-app.css?v=20261222-dashboard">
<script defer src="mobile-app.js?v=20261222-dashboard"></script>
</head>
<body data-link="{url}">
<a class="skip" href="#main">본문 바로가기</a>
<header class="site-header"><nav class="wrap" aria-label="주 메뉴">
<a class="brand" href="index.html">시니어라이프비즈니스<small>SENIOR LIFE BUSINESS</small></a>
<a href="index.html#senior-projects">프로젝트</a><a href="#check">도입 점검표</a><a href="#archive">지난 브리핑</a>
<a class="nav-inquiry" href="#consult">교육·컨설팅 문의</a>
</nav></header>
<main class="wrap" id="main">
<div class="mast"><a href="agetech.html">{NAME}</a><time datetime="{date.isoformat()}">{display}</time></div>
<section class="hero" aria-labelledby="headline">
<div class="intro"><div class="eyebrow">오늘의 질문 &nbsp; / &nbsp; {esc(v['focus'])}</div>
<h1 id="headline">{question}</h1><p>{esc(v['lead'])}</p>
<div class="buttons"><a class="btn fill" href="{pdf}" download="에이지테크_데일리브리핑_{stamp}.pdf"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 2v13m-5-5 5 5 5-5M4 15v5h16v-5"/></svg>한 장 PDF 다운로드</a>
<button type="button" id="share" class="btn ghost js">공유하기</button></div><div id="share-msg" class="message" role="status"></div></div>
<img src="agetech/cover.jpg" width="1050" height="700" alt="집에서 음성 비서에게 말을 건네는 시니어의 연출 이미지" fetchpriority="high">
</section>
<nav class="quick" aria-label="이번 호 바로가기"><a href="#top">핵심 3건</a><a href="#check">도입 점검표</a>{'<a href="#news">추가 사례</a>' if extra else ''}<a href="{pdf}" target="_blank" rel="noopener">PDF 열기 ↗</a></nav>
<section id="top"><div class="section-title"><h2>오늘의 핵심 <em>TOP 3</em></h2><span>최학희의 에이지테크 리서치</span></div><div class="cases">{top}</div></section>
<section id="check" class="review"><div class="review-lead">
<div class="eyebrow">최학희의 제안</div><h2>{esc(v['meeting'])}</h2>
<p>{esc(v['insight'])}</p><a href="#top">근거가 된 사례 3건 보기 ↑</a></div>
<div class="sheet"><div class="row"><h2>우리 조직의 도입 점검표</h2><b class="js" id="counter">0 / 3</b></div>
<p>이미 준비한 항목을 선택하세요. 선택 내용은 저장하거나 전송하지 않습니다.</p>
<div id="prompts">{prompts}</div>
<div class="result js" aria-live="polite"><strong>다음 회의 안건</strong><p id="next" data-done="{esc(v['closing'])}"></p></div>
<div class="buttons js"><button id="copy" type="button" class="btn solid">회의 안건 복사</button><a href="#consult">도입 상담 받기 →</a></div>
<div class="message" id="copy-msg" role="status"></div></div>
</section>
{extra}
<section class="consult" id="consult"><div><div class="eyebrow">최학희 · 시니어라이프비즈니스</div>
<h2>우리 고객에게 필요한 기술인지<br>함께 검토해 보세요.</h2>
<p>기업·기관 대상 교육에서는 실제 도입 사례를 비교합니다. 사업 컨설팅에서는 고객과 비용 부담자를 구분하고, 시범 운영에 쓸 지표와 견적 항목을 정리합니다.</p></div>
<div class="inquiries"><a class="btn fill" href="contact.html?type=consulting">사업 컨설팅 문의 →</a><a class="btn ghost" href="contact.html?type=education">교육·워크숍 문의 →</a><a class="email" href="mailto:hockeyto@gmail.com?subject=에이지테크%20{stamp}%20문의">hockeyto@gmail.com</a></div></section>
<section id="archive"><div class="section-title"><h2>날짜별 브리핑</h2><a href="agetech.html">최신 호 보기 →</a></div><ul id="past">{archive}</ul>
<button type="button" id="more" hidden>지난 브리핑 더 보기</button></section>
</main>
<footer class="site-footer"><div class="wrap"><div><b>최학희 · 시니어라이프비즈니스</b><p>발행일에 확인한 공개 자료를 바탕으로 작성했습니다. 실무 제안은 필자의 해석입니다.</p></div>
<a href="index.html#senior-projects">다른 프로젝트 보기 →</a></div></footer>
</body></html>
"""

def build(path):
    issue=json.loads(path.read_text(encoding='utf-8'))
    day=validate(issue)
    stamp=day.strftime('%Y%m%d')
    if path.name!=stamp+'.json': raise ValueError("Wrong issue date")
    slug='agetech-'+stamp+'.html'
    index=HERE/'issues.json'
    if not index.exists() and stamp!='20261222':
        raise FileNotFoundError("Fetch the existing issues.json first")
    older=json.loads(index.read_text('utf-8')) if index.exists() else []
    if older and older[0]['date']>issue['date']: raise ValueError("Do not roll back latest")
    issues=[{'date':issue['date'],'question':' '.join(issue['question'].splitlines())}]+[x for x in older if x['date']!=issue['date']]
    pdf=pdf_bytes(issue,SITE+slug,day)
    latest=webpage(issue,day,slug,issues,True)
    fixed=webpage(issue,day,slug,issues,False)
    (HERE/(stamp+'.pdf')).write_bytes(pdf)
    (ROOT/slug).write_text(fixed,'utf-8')
    (ROOT/'agetech.html').write_text(latest,'utf-8')
    index.write_text(json.dumps(issues,ensure_ascii=False,indent=2)+'\n','utf-8')
    # Include sitemap.xml in the same public release when working from a sparse checkout.
    sm = ROOT/'sitemap.xml'
    if sm.is_file():
        base = SITE
        xml = sm.read_text(encoding='utf-8')
        if '</urlset>' not in xml or base not in xml: raise ValueError('Fetch current sitemap.xml')
        xml = re.sub(r' *<url><loc>'+re.escape(base)+r'agetech(?:-\d{8})?\.html</loc>[^\n]*\n','',xml)
        dates = [dt.date.fromisoformat(row['date']) for row in issues]
        links = [('agetech.html',max(dates))]+[('agetech-'+v.strftime('%Y%m%d')+'.html',v) for v in sorted(set(dates),reverse=True)]
        rows_xml = ''.join(f'  <url><loc>{base}{file}</loc><lastmod>{v.isoformat()}</lastmod></url>\n' for file,v in links)
        sm.write_text(xml.replace('</urlset>',rows_xml+'</urlset>'),encoding='utf-8')
    print('Generated',slug,len(pdf),'bytes,',len(issues),'issues')

if __name__=='__main__':
    build(Path(sys.argv[1]))
