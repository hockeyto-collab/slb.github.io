#!/usr/bin/env python3
"""One-page clickable A4 daily Nadaum report and PNG. Usage: python render.py YYYYMMDD.json YYYYMMDD.pdf [YYYYMMDD.png]
Dependencies: reportlab, fontTools, pypdf, PyMuPDF; Noto Sans CJK TTC (Korean subface).
Each article has an original-source clickable region and scannable QR. The masthead QR opens the date-specific project entry.
"""
import argparse
import datetime as dt
import io
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import fitz
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont as OpenType
from pypdf import PdfReader
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

W, H = A4
L, R = 26, W - 26
INK, GREEN, DARK, MUTE = '#263D35','#426B55','#214539','#607268'
CREAM, LIGHT, RULE, CLAY, PALE = '#FAF6EA','#E8EFE2','#CDDACB','#A05D45','#F0DED0'
NAME='나다움세권 데일리 리서치'
AUTHOR='© 2026 최학희 | 시니어라이프비즈니스'
BASE='https://seniorlifebusiness.vercel.app/nadaum.html'
FONTROOT=Path('/usr/share/fonts/opentype/noto')

def register_font(weight, characters):
    with OpenType(FONTROOT/f'NotoSansCJK-{weight}.ttc', fontNumber=1, lazy=True) as face:
        cmap=face.getBestCmap()
        codes=sorted(set(map(ord,characters+' …')))
        missing=[chr(c) for c in codes if c not in cmap]
        if missing: raise ValueError('지원하지 않는 문자: '+repr(missing))
        mapping={c:cmap[c] for c in codes}
        names=['.notdef']+sorted(set(mapping.values()))
        base=face.getGlyphSet()
        glyphs={}
        for n in names:
            pen=TTGlyphPen(None)
            base[n].draw(Cu2QuPen(pen,0.8,reverse_direction=True))
            glyphs[n]=pen.glyph()
        fb=FontBuilder(face['head'].unitsPerEm,isTTF=True)
        fb.setupGlyphOrder(names)
        fb.setupCharacterMap(mapping)
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics({n:face['hmtx'][n] for n in names})
        fb.setupHorizontalHeader(ascent=960,descent=-288)
        fb.setupNameTable({'familyName':'SLB Nadaum KR','styleName':weight,
                         'fullName':'SLB Nadaum KR '+weight,'psName':'SLBNadaumKR-'+weight,
                         'copyright':face['name'].getDebugName(0) or '',
                         'licenseDescription':face['name'].getDebugName(13) or ''})
        fb.setupOS2(sTypoAscender=960,sTypoDescender=-288,usWinAscent=1160,usWinDescent=288,
                    usWeightClass=700 if weight=='Bold' else 400)
        fb.setupPost();fb.setupMaxp()
        buf=io.BytesIO();fb.save(buf);buf.seek(0)
        fonts.registerFont(TTFont(weight,buf))

def clean(s):
    return re.sub(r'\s+',' ',str(s)).strip()

def ell(s, weight, size, width):
    s=clean(s)
    if fonts.stringWidth(s,weight,size)<=width:return s
    while s and fonts.stringWidth(s+'…',weight,size)>width:s=s[:-1]
    return s.rstrip()+'…'

def wrap(s, weight, size, width, maxlines=2):
    s=clean(s);lines=[]
    while s:
        if len(lines)==maxlines-1:
            lines.append(ell(s,weight,size,width));break
        if fonts.stringWidth(s,weight,size)<=width:
            lines.append(s);break
        i=0
        while i<len(s) and fonts.stringWidth(s[:i+1],weight,size)<=width:i+=1
        i=max(i,1)
        space=s.rfind(' ',0,i+1)
        if space>0 and space>=i*.6:i=space
        lines.append(s[:i].rstrip());s=s[i:].lstrip()
    return lines

def render(issue):
    date=dt.date.fromisoformat(issue['date'])
    datekey=date.strftime('%Y%m%d')
    items=issue['items']
    if not 3<=len(items)<=10:raise ValueError('3~10건 기사 필요')
    urls=[item['url'] for item in items]
    if len(set(urls))!=len(urls):raise ValueError('중복 원문 URL')
    for i,item in enumerate(items):
        url=urlsplit(item['url'])
        if url.scheme not in ('https','http') or not url.hostname:raise ValueError(f'잘못된 URL {i+1}')
        if not item.get('regions'):raise ValueError(f'지역 누락 {i+1}')
        for k in ['title','source','dateLabel','brief','check','fact','action','category']:
            if not clean(item[k]):raise ValueError(f'누락 {i+1} {k}')
    page=BASE+'?date='+datekey
    author=f'© {date.year} 최학희 | 시니어라이프비즈니스'
    qr_cache={}
    all_chars=''.join([NAME,author,'최학희의 시니어트렌드 | NAD AUM SE KWON','오늘의 질문','핵심 TOP 3','분야별 TOP 10','원문은 QR 또는 제목 클릭','일일 연구 브리핑','오늘의 생각','홈페이지','년월일요일','월화수목금토일','0123456789 / . · : -','출처','원문','제1호','관점','QR','검색','함께',str(date.year)])+''.join(clean(v) for item in items for k,v in item.items() if isinstance(v,str) and k not in ['url','support'])+''.join(''.join(item['regions']) for item in items)+clean(issue.get('question',''))+clean(issue.get('decision',''))
    for weight in ('Bold','Regular'):register_font(weight,all_chars)
    stream=io.BytesIO()
    p=canvas.Canvas(stream,pagesize=A4,pageCompression=1,invariant=1)
    p.setDateFormatter(lambda *_:date.strftime('D:%Y%m%d'))
    p.setTitle(NAME+' | '+date.isoformat());p.setAuthor('최학희 | 시니어라이프비즈니스')
    p.setSubject(issue['question'])
    def box(x,y,w,h,col):
        p.setFillColor(HexColor(col));p.rect(x,H-y-h,w,h,fill=1,stroke=0)
    def text(x,y,s,size,col=INK,bold=False,width=None,right=False):
        weight='Bold' if bold else 'Regular'
        s=clean(s)
        if width:s=ell(s,weight,size,width)
        p.setFont(weight,size);p.setFillColor(HexColor(col))
        if right:p.drawRightString(x,H-y,s)
        else:p.drawString(x,H-y,s)
    def rule(y,col=RULE,sw=.6):
        p.setStrokeColor(HexColor(col));p.setLineWidth(sw);p.line(L,H-y,R,H-y)
    def qr(x,y,size,url):
        w=QrCodeWidget(url,barLevel='M',barFillColor=HexColor(DARK),barWidth=size,barHeight=size)
        b=w.getBounds();d=Drawing(size,size,transform=[size/(b[2]-b[0]),0,0,size/(b[3]-b[1]),0,0])
        d.add(w);renderPDF.draw(d,p,x,H-y-size)
    def urlrect(x,y,w,h,url):
        p.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
    # Masthead
    box(0,0,W,8,DARK)
    text(L,27,'최학희의 시니어트렌드  |  나다움세권',9.5,GREEN,True)
    text(L-1,58,NAME,24,DARK,True,width=400)
    wd='월화수목금토일'[date.weekday()]
    text(R-62,29,f'{date.year}.{date.month:02d}.{date.day:02d}. {wd}요일',10.5,DARK,True,right=True)
    text(R-62,47,f"제 {issue['issueNumber']}호 · 일일 연구 브리핑" if issue.get('issueNumber') else '일일 연구 브리핑',8.9,MUTE,right=True)
    qr(R-55,15,54,page);urlrect(R-55,15,54,54,page)
    box(L,72,R-L,40,DARK)
    text(L+11,96,'오늘의 질문',9.5,'#CFDFCD',True)
    question=wrap(issue['question'],'Bold',12,R-L-99,2)
    for j,s in enumerate(question):
        text(L+81,91+(14*j)+(7 if len(question)==1 else 0),s,12,'#FFFFFF',True)
    def section(y,s):
        text(L,y,s,12.1,DARK,True)
        text(R,y-1,'원문은 QR 또는 제목 클릭',8.3,GREEN,right=True)
        rule(y+5,GREEN,.9)
    section(132,'핵심 TOP 3')
    textx=L+36; qr_x=R-51; tw=qr_x-textx-9
    for i,item in enumerate(items):
        top=i<3
        if i==3:section(339,'분야별 TOP 10')
        y=139+i*62 if top else 346+(i-3)*62.4
        height=62 if top else 62.4
        box(L,y,R-L,height,LIGHT if top else ('#FFFFFF' if i%2 else CREAM))
        text(L+7,y+18,f'{i+1:02d}',13,CLAY if top else GREEN,True)
        title=wrap(item['title'],'Bold',11.0,tw,2)
        for j,s in enumerate(title):text(textx,y+12+j*12,s,11,DARK,True)
        brief=wrap(item['brief'],'Regular',9.0,tw,2 if len(title)==1 else 1)
        yb=y+12+len(title)*12+1
        for j,s in enumerate(brief):text(textx,yb+11*j,s,9,INK)
        if len(title)+len(brief)<=2:
            text(textx,y+38,'관점: '+item['check'],8.7,CLAY if top else GREEN,True,width=tw)
        # Header+brief always retain source and field tags.
        category=' · '.join([*item['regions'],item['category']])
        source=f"{item['source']} · {item['dateLabel']}"
        text(textx,y+53,source,8.25,GREEN,True,width=tw*.60)
        text(qr_x-8,y+53,category,8.1,MUTE,width=tw*.39,right=True)
        qr(qr_x+2,y+7,47,item['url'])
        urlrect(textx,y+1,R-textx,height-2,item['url'])
        rule(y+height,RULE,.5)
    # Decision footer.
    ypos=794 if len(items)>3 else 345
    rule(ypos,DARK,1.1)
    text(L,ypos+14,'오늘의 생각',9.5,CLAY,True)
    decision=wrap(issue['decision'],'Regular',8.6,R-L-82,2)
    for i,s in enumerate(decision):text(L+73,ypos+14+i*10.3,s,8.6,INK)
    text(L,830,author,8.2,MUTE,True)
    text(R,830,'1 / 1',8.2,MUTE,right=True)
    p.showPage();p.save()
    data=stream.getvalue()
    pdf=PdfReader(io.BytesIO(data))
    if len(pdf.pages)!=1:raise RuntimeError('1장 확인 실패')
    actual=[a.get_object()['/A']['/URI'] for a in pdf.pages[0]['/Annots']]
    if sorted(actual)!=sorted(urls+[page]):raise RuntimeError('원문 링크 검증 실패')
    return data

def main():
    a=argparse.ArgumentParser(description=NAME);a.add_argument('input',type=Path);a.add_argument('output',type=Path);a.add_argument('png',type=Path,nargs='?');args=a.parse_args()
    issue=json.loads(args.input.read_text(encoding='utf-8'))
    data=render(issue);args.output.write_bytes(data)
    png=args.png or args.output.with_suffix('.png')
    with fitz.open(stream=data,filetype='pdf') as doc:
        page=doc[0];pix=page.get_pixmap(matrix=fitz.Matrix(2.1,2.1),alpha=False);pix.save(png)
    print(f'{args.output} · {len(data):,} bytes · 1 page · {len(issue["items"])} original source links · {png}')
if __name__=='__main__':main()
