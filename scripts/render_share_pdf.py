#!/usr/bin/env python3
"""Render a one-page, selectable Korean public-share PDF and its first-page WebP.
Only accepts explicitly normalized public-editorial JSON. Never reads the private source.
Usage: python render_share_pdf.py --input source.json --slug community --output output_directory
Output: document.pdf and page.webp. Requires PyMuPDF (fitz) and Pillow.
"""
import argparse,datetime,json,re
from pathlib import Path
from urllib.parse import urlparse
import fitz
from PIL import Image
from io import BytesIO
from fontTools import subset
from fontTools.ttLib import TTFont
CONFIG={
 'community':('지역사회','지역사회','#567344'),
 'playpark':('플레이파크 파크골프 트렌드','PLAYPARK','#267446'),
 'carebridge-management':('케어브릿지 경영 브리핑','CAREBRIDGE','#244F78'),
 'carebridge-platform':('케어브릿지 청소 플랫폼 브리핑','CAREBRIDGE','#227D80'),
 'carebridge-residential':('케어브릿지 거주청소 리포트','CAREBRIDGE','#397344'),
 'carebridge-blog':('케어브릿지 생활관리 가이드','CAREBRIDGE','#496A96'),
 'dear-senior':('디어시니어 오늘의 이야기','Dear Senior','#326C60'),
}
def clean(v):return re.sub(r'\s+',' ',v).strip() if isinstance(v,str) else ''
def color(s):return tuple(int(s[i:i+2],16)/255 for i in [1,3,5])
INK=color('#18324B'); MUTED=color('#4C6071'); RULE=color('#D9E2E8'); WHITE=(1,1,1)
FONT_REG=None;FONT_BOLD=None
def prepared_fonts(page,chars):
    global FONT_REG,FONT_BOLD
    fontroot=Path('/usr/share/fonts/opentype/noto')
    result=[]
    for suffix,alias in [('Regular','krregular'),('Bold','krbold')]:
        font=TTFont(str(fontroot/f'NotoSansCJK-{suffix}.ttc'),fontNumber=1)
        options=subset.Options();options.retain_gids=True;options.layout_features=[];options.name_IDs=[0,1,2,3,4,6]
        ss=subset.Subsetter(options=options);ss.populate(text=chars);ss.subset(font)
        buf=BytesIO();font.save(buf);font.close()
        data=buf.getvalue();page.insert_font(fontname=alias,fontbuffer=data)
        result.append(fitz.Font(fontbuffer=data))
    FONT_REG,FONT_BOLD=result
W,H=595.276,841.89
def measure(t,size,bold=False):return (FONT_BOLD if bold else FONT_REG).text_length(t,fontsize=size)
def wrap(s,size,width,limit,bold=False):
    """Conservative CJK/mixed-text wrapping with whitespace preference and ellipsis."""
    s=clean(s)
    if not s or limit<1:return []
    out=[]
    for line in range(limit):
        if not s:break
        if measure(s,size,bold)<=width:
            out.append(s);break
        suffix='…' if line==limit-1 else ''
        n=0
        for i in range(1,len(s)+1):
            if measure(s[:i]+suffix,size,bold)>width:break
            n=i
        if n<1:n=1
        if line!=limit-1:
            sp=s.rfind(' ',0,n)
            if sp>=max(1,int(n*.6)):n=sp
        out.append(s[:n].rstrip()+suffix)
        s=s[n:].lstrip()
    return out
def draw_text(p,x,y,t,size=11,fg=INK,bold=False):
    p.insert_text((x,y),t,fontname='krbold' if bold else 'krregular',fontsize=size,
      color=fg,overlay=True)
def lines(p,x,y,t,size,width,limit,fg=INK,bold=False,step=None):
    ll=wrap(t,size,width,limit,bold)
    for i,v in enumerate(ll):draw_text(p,x,y+i*(step or size*1.3),v,size,fg,bold)
    return len(ll)
def rect(p,x0,y0,x1,y1,fg=None,bg=None,width=.5):
    p.draw_rect(fitz.Rect(x0,y0,x1,y1),color=fg,fill=bg,width=width,overlay=True)
def valid_url(u):
    try:
        x=urlparse(u)
        return x.scheme in ('http','https') and bool(x.netloc) and not x.username and not x.password and not re.search(r'senior-projects\.hockeychoi\.chatgpt\.site|carebridge-notes\.hockeychoi\.chatgpt\.site|/api/reports|X-Report-Key|WRITER_KEY|SESSION_KEY',u,re.I)
    except Exception:return False
def render(data,slug,out,name=None,brand=None,accent=None,width=1240):
    if data.get('public_editorial') is not True:raise ValueError('Explicit public_editorial=true is required')
    d=str(data.get('date',''))
    day=datetime.datetime.strptime(d,'%Y%m%d').date()
    if day.strftime('%Y%m%d')!=d:raise ValueError('Expected YYYYMMDD')
    rows=data.get('items')
    if not isinstance(rows,list) or not 1<=len(rows)<=20:raise ValueError('Expected 1-20 public items')
    # Conservative one-page render: do not silently omit any items from original count.
    for i,row in enumerate(rows,1):
        if not isinstance(row,dict) or not clean(row.get('title')) or not clean(row.get('source')) or not valid_url(clean(row.get('url'))):
            raise ValueError(f'Public item {i} has missing or prohibited title/source/URL')
        if re.search(r'senior-projects\.hockeychoi\.chatgpt\.site|carebridge-notes\.hockeychoi\.chatgpt\.site|/api/reports|X-Report-Key|WRITER_KEY|SESSION_KEY',json.dumps(row,ensure_ascii=False),re.I):raise ValueError('Private reference in item')
    meta=CONFIG.get(slug,(slug,'DAILY BRIEFING','#244F78'))
    name=name or meta[0]; brand=brand or meta[1]; primary=color(accent or meta[2]); pale=tuple(.95+.05*x for x in primary)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    pdf=out/'document.pdf';webp=out/'page.webp'
    doc=fitz.open(); p=doc.new_page(width=W,height=H)
    static='오늘의 핵심 기사 TOP 3 및 관련 소식 주요 소식 출처 원문 보기 공개 출처를 바탕으로 편집한 한 장 브리핑 상세 기사와 맥락은 웹진 본문에서 확인할 수 있습니다 개 소식 … · | '
    prepared_fonts(p, json.dumps(data,ensure_ascii=False)+name+brand+static+''.join(chr(i) for i in range(32,127)))
    # Masthead and compact issue headline.
    rect(p,0,0,W,7,bg=primary)
    draw_text(p,29,28,brand,10,primary,True)
    right=f'{day:%Y. %m. %d.}  |  {len(rows)}개 소식'
    draw_text(p,W-29-measure(right,10,True),28,right,10,MUTED,True)
    nt=lines(p,29,55,name,23,W-58,2,INK,True,28)
    yy=62+max(0,nt-1)*28
    question=clean(data.get('question')) or rows[0]['title']
    n=lines(p,29,yy+17,question,13.5,W-58,2,primary,True,17)
    yy+=17+max(1,n)*17
    lead=clean(data.get('lead'))
    if lead:
        n=lines(p,29,yy+4,lead,9.5,W-58,2,MUTED,False,12)
        yy+=5+max(0,n-1)*12
    yy+=10
    # Source rows: priority TOP3 tinted, all other items stay visible on the one page.
    draw_text(p,29,yy+12,'오늘의 핵심 기사',11.5,INK,True)
    k='TOP 3 및 관련 소식' if len(rows)>3 else '주요 소식'
    draw_text(p,W-29-measure(k,9),yy+12,k,9,MUTED)
    yy+=20
    n=len(rows); bottom=788
    available=bottom-yy
    if available/n<31:raise ValueError('Too many items for one-page readability')
    # Use more vertical room for fewer items. With 10 items, each is ~62pts.
    rowh=min(100,available/n)
    title_size=12 if rowh>=49 else 10.2
    summary_size=10 if rowh>=58 else 9.0 if rowh>=42 else 8.7
    source_size=8.6 if rowh>=43 else 8.3
    for i,row in enumerate(rows,1):
        y0=yy+(i-1)*rowh; y1=y0+rowh
        if i<=3:
            rect(p,29,y0,W-29,y1,bg=pale)
            rect(p,29,y0,32,y1,bg=primary)
        p.draw_line((29,y1),(W-29,y1),color=RULE,width=.55)
        number=f'{i:02d}'
        draw_text(p,39,y0+15,number,10,primary,True)
        x=61; width_txt=W-30-x-8
        title=clean(row.get('title')); title_limit=2 if rowh>=78 else 1
        titlelines=lines(p,x,y0+15,title,title_size,width_txt,title_limit,INK,True,title_size*1.24)
        summary=clean(row.get('summary')) or clean(row.get('detail')) or clean(row.get('insight'))
        sy=y0+15+max(1,titlelines)*(title_size*1.18)
        source_y=y1-7
        # Fit only the number of summary lines available; do not push source off-page.
        summary_lines=max(0,int((source_y-sy-3)/(summary_size*1.22))+1)
        summary_lines=min(summary_lines,4 if rowh>=85 else 3)
        lines(p,x,sy,summary,summary_size,width_txt,summary_lines,INK,False,summary_size*1.22)
        ref='출처: '+clean(row.get('source'))
        if clean(row.get('date')):ref+=' · '+clean(row.get('date'))
        refs=wrap(ref,source_size,width_txt-68,1)
        draw_text(p,x,source_y,refs[0] if refs else '출처',source_size,MUTED)
        tag='원문 보기'
        bx=W-38-measure(tag,source_size,True)
        draw_text(p,bx,source_y,tag,source_size,primary,True)
        p.draw_line((bx,source_y+2),(W-38,source_y+2),color=primary,width=.4)
        p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(bx-3,source_y-11,W-32,source_y+4),'uri':clean(row['url'])})
    # Footer sits at a fixed position; source links above remain usable.
    rect(p,29,H-38,W-29,H-36,bg=primary)
    draw_text(p,29,H-22,'공개 출처를 바탕으로 편집한 한 장 브리핑 · 상세 기사와 맥락은 웹진 본문에서 확인할 수 있습니다.',8.6,MUTED)
    doc.set_metadata({'title':name+' '+d,'subject':'공개 출처 기반 독자용 한 장 브리핑','author':brand,'creator':'Daily Webzine','creationDate':'D:'+d+'000000+09\'00\'','modDate':'D:'+d+'000000+09\'00\''})
    doc.save(pdf,garbage=4,deflate=True,no_new_id=True)
    doc.close()
    with fitz.open(pdf) as check:
        assert len(check)==1
        page=check[0]
        links=page.get_links()
        assert len(links)==len(rows),(len(links),len(rows))
        assert all(link.get('uri')==clean(row['url']) for link,row in zip(links,rows))
        assert len(page.get_text('text').strip())>30
        pix=page.get_pixmap(matrix=fitz.Matrix(width/W,width/W),alpha=False)
        im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        im.save(webp,'WEBP',quality=89,method=6)
    print(json.dumps({'slug':slug,'pdf':str(pdf),'webp':str(webp),'pages':1,'links':len(rows),'image_size':list(im.size),'pdf_bytes':pdf.stat().st_size,'webp_bytes':webp.stat().st_size},ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True,type=Path);p.add_argument('--slug',required=True)
    p.add_argument('--output',required=True,type=Path);p.add_argument('--name');p.add_argument('--brand');p.add_argument('--accent');p.add_argument('--width',type=int,default=1240)
    a=p.parse_args();render(json.loads(a.input.read_text()),a.slug,a.output,a.name,a.brand,a.accent,a.width)
