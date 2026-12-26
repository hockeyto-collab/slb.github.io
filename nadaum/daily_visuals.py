#!/usr/bin/env python3
"""Render NAV-ready daily share square images from a JSON issue and approved artwork.
Usage: python daily_visuals.py YYYYMMDD.json project-cover.webp output_dir
Optional issue.visual: {axes:[{axis,title,lines:[...]}...],quote:"..."}.
If omitted, headline and TOP3 brief are reused; no article pictures are fetched.
"""
import argparse
from datetime import date
from pathlib import Path
import json, re
from PIL import Image, ImageDraw, ImageFont, ImageOps
S=2
W=H=1080
PAPER='#F7F3E8'; DARK='#254638'; INK='#253C33'; GREEN='#4A6E58'; PALE='#E8EDE1'; CLAY='#995A43'; MUTE='#6D746A'; RULE='#B9C7B5'
FF='/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc'
def font(size,bold=False):return ImageFont.truetype(FF.format('Bold' if bold else 'Regular'),size*S,index=1)
def clean(s):return re.sub(r'\s+',' ',str(s)).strip()
def lines(s,size,width,bold=False,maxrows=3):
    f=font(size,bold); s=clean(s); out=[]
    def fits(t):return f.getlength(t)<=width*S
    while s:
        if len(out)==maxrows-1:
            if fits(s):out.append(s);break
            while s and not fits(s+'…'):s=s[:-1]
            out.append(s.rstrip()+'…');break
        if fits(s):out.append(s);break
        i=0
        while i<len(s) and fits(s[:i+1]):i+=1
        i=max(i,1);space=s.rfind(' ',0,i+1)
        if space>i*.55:i=space
        out.append(s[:i].rstrip());s=s[i:].lstrip()
    return out
class Card:
    def __init__(self):
        self.im=Image.new('RGB',(W*S,H*S),PAPER);self.d=ImageDraw.Draw(self.im)
    def txt(self,x,y,t,n,fill=INK,bold=False,a='lt'):
        self.d.text((int(x*S),int(y*S)),str(t),font=font(n,bold),fill=fill,anchor=a)
    def block(self,x,y,t,n,width,fill=INK,bold=False,maxrows=3,leading=1.28):
        ln=lines(t,n,width,bold,maxrows)
        for j,s in enumerate(ln):self.txt(x,y+j*n*leading,s,n,fill,bold)
        return len(ln)
    def rect(self,x,y,w,h,fill,outline=None,rad=12):
        self.d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=rad*S,fill=fill,outline=outline,width=S)
    def rule(self,y,x1=48,x2=1032,col=RULE):
        self.d.line((x1*S,y*S,x2*S,y*S),fill=col,width=S)
    def art(self,im,x,y,w,h,center=(.5,.5),rad=15):
        fitted=ImageOps.fit(im.convert('RGB'),(w*S,h*S),Image.Resampling.LANCZOS,centering=center)
        mask=Image.new('L',fitted.size,0);ImageDraw.Draw(mask).rounded_rectangle((0,0,fitted.width-1,fitted.height-1),radius=rad*S,fill=255)
        self.im.paste(fitted,(x*S,y*S),mask)
    def footer(self,year,right):
        self.rule(1000)
        self.txt(48,1021,f'© {year} 최학희  |  시니어라이프비즈니스',22,MUTE,True)
        self.txt(1032,1022,right,20,MUTE,a='rt')
    def save(self,path):
        out=self.im.resize((W,H),Image.Resampling.LANCZOS)
        out.save(path,optimize=True)
        return out

def render(issue,art,dir):
    dt=date.fromisoformat(issue['date']); key=dt.strftime('%Y%m%d')
    date_label=f'{dt.year}.{dt.month:02d}.{dt.day:02d}'
    issue_number=issue.get('issueNumber')
    issue_label=f'제 {issue_number}호' if issue_number else 'DAILY RESEARCH'
    visual=issue.get('visual',{})
    quote=visual.get('quote','좋아하는 일이 관계가 되고, 관계가 나의 역할이 된다.')
    axes=visual.get('axes')
    if not axes:
        axes=[{'axis':it.get('category','주요 이슈'),'title':it['title'],'lines':[it['brief']]} for it in issue['items'][:3]]
    c=Card()
    c.txt(48,37,'최학희의 시니어트렌드  |  데일리 리서치',23,GREEN,True)
    c.txt(1032,37,f'{date_label}  ·  {issue_label}',22,CLAY,True,'rt')
    c.txt(45,85,'나다움세권',88,DARK,True)
    c.rect(48,199,984,157,DARK,rad=18)
    c.txt(69,220,'오늘의 질문',22,'#BBD0B8',True)
    c.block(69,255,issue['question'],46,930,'#FFFFFF',True,2,1.13)
    c.art(art,48,376,984,603,center=(.5,.36))
    c.footer(dt.year,'오늘의 핵심 썸네일')
    c.save(dir/(key+'-cover.png'))

    # Quote card: independent, generous typography, clearly conceptual.
    z=Card();z.txt(48,42,'최학희의 시니어트렌드 | 나다움세권',24,GREEN,True)
    z.txt(1032,43,date_label,21,MUTE,a='rt')
    z.txt(48,101,'“',112,CLAY,True)
    quote_lines=[]
    parts=quote.split(',',1)
    if len(parts)==2 and len(parts[0])<23:
        quote_lines=lines(parts[0]+',',60,955,True,2)+lines(parts[1],60,955,True,2)
    else:
        quote_lines=lines(quote,60,955,True,4)
    for i,t in enumerate(quote_lines): z.txt(48,205+74*i,t,60,DARK,True)
    y=max(466,206+74*len(quote_lines)+20)
    z.art(art,48,y,984,984-y,center=(.5,.43))
    z.footer(dt.year,'나다움세권 · 개념 인용')
    z.save(dir/(key+'-quote.png'))

    # Three evidence axes. No source photos; all typography and original pictogram-like nodes.
    a=Card();a.txt(48,37,'최학희의 시니어트렌드  |  한 장 요약',23,GREEN,True)
    a.txt(1032,37,date_label,21,CLAY,True,'rt')
    a.txt(48,86,'나다움세권 핵심 3',68,DARK,True)
    a.txt(48,168,'공간에서 관계로, 취향에서 역할로',31,GREEN,True)
    a.rule(219)
    for i,axis in enumerate(axes):
        y=239+i*245
        a.rect(48,y,984,224, '#E6EDE1' if i!=1 else '#F1E4D7', outline='#C9CEBF',rad=22)
        a.rect(67,y+19,67,55,DARK if i!=1 else CLAY,rad=12)
        a.txt(100,y+33,f'{i+1:02d}',26,'#FFFFFF',True,'mt')
        a.txt(157,y+21,axis['axis'],32,CLAY if i==1 else DARK,True)
        title=axis['title']; wid=846
        n=a.block(68,y+83,title,33,wid,DARK,True,2,1.15)
        by=y+83+39*n+8
        bs=' · '.join(axis.get('lines') or [])
        a.block(68,by,bs,25,925,INK,False,2 if n==1 else 1,1.17)
    a.footer(dt.year,'핵심 사례 3')
    a.save(dir/(key+'-top3.png'))

def main():
    p=argparse.ArgumentParser();p.add_argument('issue',type=Path);p.add_argument('art',type=Path);p.add_argument('out',type=Path)
    p=p.parse_args();p.out.mkdir(parents=True,exist_ok=True)
    data=json.loads(p.issue.read_text(encoding='utf8'));render(data,Image.open(p.art),p.out)
if __name__=='__main__':main()
