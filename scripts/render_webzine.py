#!/usr/bin/env python3
"""Render a shareable, public-only daily editorial issue. Never input private reports."""
import argparse, datetime, html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageFont

BASE="https://seniorlifebusiness.vercel.app"
CONTACT=BASE+"/contact.html"
FONTROOT=Path("/usr/share/fonts/opentype/noto")
def font(size,bold=False):
    return ImageFont.truetype(str(FONTROOT/("NotoSansCJK-Bold.ttc" if bold else "NotoSansCJK-Regular.ttc")),size,index=1)
def esc(s): return html.escape(str(s or ""),quote=True)
def clean(s): return re.sub(r"\s+"," ",str(s or "")).strip()
def public_url(s):
    s=clean(s)
    if not s:return ""
    u=urlparse(s)
    if u.scheme not in ("https","http") or not u.netloc or u.username or u.password or "senior-projects.hockeychoi.chatgpt.site" in u.netloc or "carebridge-notes.hockeychoi.chatgpt.site" in u.netloc:raise ValueError("Non-public source URL")
    return s
def link(url,label,cls="",new=False):
    if not url:return ""
    return f'<a class="{cls}" href="{esc(url)}"'+(' target="_blank" rel="noopener noreferrer"' if new else '')+f'>{esc(label)}</a>'
def date_labels(ymd):
    d=datetime.datetime.strptime(ymd,"%Y%m%d").date()
    return d.isoformat(),f"{d.year}. {d.month:02d}. {d.day:02d}"
def normalized(data):
    if data.get("public_editorial") is not True:raise ValueError("Only explicitly curated public_editorial=true inputs may be rendered")
    if not re.fullmatch(r"\d{8}",str(data.get("date",""))):raise ValueError("date must be YYYYMMDD")
    date_labels(data["date"])
    result={"public_editorial":True,"date":data["date"],"question":clean(data.get("question")),"lead":clean(data.get("lead")),"items":[]}
    if data.get("issue") is not None:result["issue"]=int(data["issue"])
    if not 1<=len(data.get("items",[]))<=20:raise ValueError("1–20 verified public editorial items required")
    for item in data["items"]:
        x={k:clean(item.get(k)) for k in ("title","summary","detail","insight","source","date","category")}
        x["url"]=public_url(item.get("url"))
        if not x["title"] or not x["source"] or not x["url"]:raise ValueError("Title, public source and direct URL required")
        if x["detail"]==x["summary"]:x["detail"]=""
        result["items"].append(x)
    return result
def meta(title,description,url,image=None,noindex=False):
    tag=f'<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{esc(description)}"><meta name="robots" content="{"noindex,follow" if noindex else "index,follow"}"><title>{esc(title)}</title>'
    tag+=f'<link rel="canonical" href="{esc(url)}"><meta property="og:type" content="article"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(url)}">'
    if image:tag+=f'<meta property="og:image" content="{esc(image)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/jpeg"><meta name="twitter:card" content="summary_large_image">'
    return tag
def prompt_share(url,title):
    return f'<button class="button primary" data-copy="{esc(url)}" type="button">공유 링크 복사</button><button class="button" data-share="{esc(url)}" data-title="{esc(title)}" type="button">카톡·문자 공유</button>'
def wrap_head(brand,hub="../index.html"):
    return f'<header class="mast"><div class="frame"><a class="wordmark home-link" href="../../index.html">{esc(brand)} · 홈</a><a href="{hub}">전체 웹진 보기</a></div></header>'
def fit(draw,s,maxw,n=44,minsize=29,bold=True):
    s=clean(s)
    while n>minsize and draw.textlength(s,font=font(n,bold))>maxw:n-=1
    f=font(n,bold)
    if draw.textlength(s,font=f)>maxw:
        while s and draw.textlength(s+"…",font=f)>maxw:s=s[:-1]
        s+="…"
    return s,f
def artwork(out,config,data,dtlabel):
    w,h=1200,630; ink="#18324A";theme=config["color"];img=Image.new("RGB",(w,h),"#F7F9FA");d=ImageDraw.Draw(img)
    d.rectangle((0,0,1200,142),fill=theme)
    d.text((60,23),config["brand"],font=font(23,True),fill="#FFFFFF")
    date=dtlabel.replace(" ","");datefont=font(24,True);d.text((1140-d.textlength(date,font=datefont),26),date,font=datefont,fill="#FFFFFF")
    titlef,ft=fit(d,config["name"],1080,47,38);d.text((57,58),titlef,font=ft,fill="white")
    d.text((58,166),"DAILY BRIEFING  /  오늘의 핵심 뉴스",font=font(24,True),fill=theme)
    top=data["items"][:3]
    for i,x in enumerate(top):
        y=214+i*114
        d.rounded_rectangle((54,y,1146,y+95),radius=10,fill="#FFFFFF",outline="#DDE5EB",width=2)
        d.rounded_rectangle((69,y+19,124,y+74),radius=10,fill=theme)
        label=f"{i+1:02d}";f=font(28,True);d.text((96-d.textlength(label,font=f)/2,y+26),label,font=f,fill="white")
        txt,f=fit(d,x["title"],980,41,32);d.text((144,y+11),txt,font=f,fill=ink)
        sub=x.get("summary") or x.get("source");sub,f=fit(d,sub,970,23,19,False);d.text((145,y+59),sub,font=f,fill="#52687B")
    d.rectangle((0,573,1200,630),fill="#E8EEF1")
    d.text((56,585),f"{len(data['items'])}개 소식 · 원문 링크 · 웹진에서 바로 읽기",font=font(23,True),fill=theme)
    end="DAILY  WEBZINE";f=font(20,True);d.text((1144-d.textlength(end,font=f),588),end,font=f,fill="#63798D")
    img.save(out,"JPEG",quality=86,optimize=True,subsampling=0)
def source_line(x):
    info=x["source"]+(" · "+x["date"] if x["date"] and x["date"] not in x["source"] else "")
    return f'<div class="source">{esc(info)} · {link(x["url"],"출처 원문",new=True)}</div>'
def story(x,i,top=True):
    marker=f'<span class="n">{i:02d}</span>'
    p=f'<p>{esc(x["summary"])}</p>' if x["summary"] else ""
    if x["detail"]:p+=f'<p>{esc(x["detail"])}</p>'
    if x["insight"]:p+=f'<p class="insight"><b>현장 관점</b> · {esc(x["insight"])}</p>'
    p+=source_line(x)
    if top:return f'<article class="story"><div class="storytop">{marker}<div><h3>{esc(x["title"])}</h3></div></div>{p}</article>'
    return f'<details><summary>{marker}{esc(x["title"])}</summary>{p}</details>'
def pdf_first_block(pdf,page,width,height,name):
    return f'<section class="pdf-first" aria-label="한 장 브리핑 PDF 첫 페이지"><div class="pdf-toolbar"><span>오늘의 브리핑 PDF</span><a href="{esc(pdf)}" target="_blank" rel="noopener noreferrer">PDF 원문 열기</a></div><a class="pdf-view" href="{esc(pdf)}" target="_blank" rel="noopener noreferrer"><img src="{esc(page)}" width="{width}" height="{height}" alt="{esc(name)} 한 장짜리 PDF 브리핑" fetchpriority="high" decoding="async"></a><p class="pdf-note"><span>PDF 지면 그대로 · 다운로드 없이 열람</span><a href="#articles">누적 기사 검색</a></p></section>'
def preview_pdf(source,output,width=1460):
    import fitz
    with fitz.open(source) as document:
        if len(document)<1:raise ValueError("Empty source PDF")
        page=document[0];pix=page.get_pixmap(matrix=fitz.Matrix(width/page.rect.width,width/page.rect.width),alpha=False)
        image=Image.frombytes("RGB",(pix.width,pix.height),pix.samples);image.save(output,"WEBP",quality=90,method=6)
        return image.size
def make_share_pdf(issue,slug,output,config):
    script=Path(__file__).with_name("render_share_pdf.py")
    subprocess.run([sys.executable,str(script),"--input",str(issue),"--slug",slug,"--output",str(output),"--name",config["name"],"--brand",config["brand"],"--accent",config["color"]],check=True)
    return output/"document.pdf",output/"page.webp"
def archive_section():
    return '<section class="catalog-section" id="articles" data-article-catalog="catalog.json" aria-labelledby="catalog-heading"><h2 id="catalog-heading">누적 기사 검색</h2><p class="catalog-sub">발행일·제목·출처를 검색해 지난 소식을 찾아보세요. 제목을 누르면 원문이 열립니다.</p><div class="catalog-controls"><input type="search" data-keyword aria-label="기사 키워드 검색" placeholder="기사 제목·키워드·출처 검색"><select data-date aria-label="발행일 선택"><option value="">전체 날짜</option></select><button class="button" data-reset type="button">초기화</button></div><p class="catalog-count" data-count role="status" aria-live="polite">누적 목록 불러오는 중…</p><ul class="catalog-list" data-results></ul><button class="button catalog-more" data-more type="button" hidden>기사 더 보기</button><noscript><p>검색 기능을 사용하려면 JavaScript가 필요합니다. <a href="index.html">날짜별 이전 호 보기</a></p></noscript></section>'
def merge_catalog(p,slug,date,items,full):
    f=p/"catalog.json"; previous=json.loads(f.read_text()).get("entries",[]) if f.exists() else []
    records={}
    for z in previous:
        if re.fullmatch(r"\d{8}",str(z.get("date"))) and z.get("url"):records[(z["date"],z["title"],z["url"])]=z
    for z in items:
        record={"date":date,"title":z["title"],"summary":z["summary"],"source":z["source"],"category":z["category"],"url":z["url"],"issue_url":full}
        records[(date,z["title"],z["url"])]=record
    entries=sorted(records.values(),key=lambda z:z["date"],reverse=True)
    f.write_text(json.dumps({"project":slug,"entries":entries},ensure_ascii=False,indent=2)+"\n")
def render(root,slug,data,private_output=None,source_pdf=None):
    config=json.loads((root/"briefings/projects.json").read_text())[slug]
    x=normalized(data);date=x["date"];hyph,dtlabel=date_labels(date);fmt={"date":date,"hyphen":hyph,"issue":x.get("issue",0)};name=config["name"]
    if config.get("archive_only"):
        raise ValueError("Legacy combined cleaning webzine is no longer published")
    if config.get("public_teaser"):
        if private_output is None or not private_output.is_absolute() or private_output.resolve().is_relative_to(root.resolve()):
            raise ValueError("Private-project editorial requires --private-output outside the public checkout")
        private_output.mkdir(parents=True,exist_ok=True)
        jpg=private_output/f"{slug}-{date}.jpg"
        issue=private_output/f"{slug}-{date}.json"
        artwork(jpg,config,x,dtlabel)
        issue.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
        sharepdf,sharepage=make_share_pdf(issue,slug,private_output,config)
        return {"project":slug,"date":date,"count":len(x["items"]),"image_path":str(jpg),"issue_path":str(issue),"pdf_path":str(sharepdf),"page_path":str(sharepage),"requires_protected_publish":True}
    if private_output is not None:raise ValueError("Public project does not accept --private-output")
    p=root/"briefings"/slug;p.mkdir(parents=True,exist_ok=True)
    url=f"{BASE}/briefings/{slug}/{date}.html";img=f"{BASE}/briefings/{slug}/{date}.jpg"
    full=(config.get("full") or "").format(**fmt);pdf=(config.get("pdf") or "").format(**fmt)
    if slug=="trustacademy" and not x.get("issue"):raise ValueError("Trust issue number required")
    contact=config.get("contact") or CONTACT
    ogtitle=f"{name} · {dtlabel} 데일리 웹진"
    desc=" / ".join(z["title"] for z in x["items"][:3])
    artwork(p/f"{date}.jpg",config,x,dtlabel)
    normalized_path=p/f"{date}.json"
    normalized_path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
    pagepath=p/f"{date}-page.webp"
    if slug=="dear-senior":
        with tempfile.TemporaryDirectory(prefix="dear-share-") as temp:
            newpdf,newpage=make_share_pdf(normalized_path,slug,Path(temp),config)
            shutil.copyfile(newpdf,p/f"{date}.pdf");shutil.copyfile(newpage,pagepath)
        dimensions=Image.open(pagepath).size
    else:
        if source_pdf is None or not source_pdf.is_file():raise ValueError("Provide exact current public source PDF via --source-pdf; no fake or stale issue")
        dimensions=preview_pdf(source_pdf,pagepath)
    pdf_first=pdf_first_block(pdf,pagepath.name,*dimensions,name)
    merge_catalog(p,slug,date,x["items"],full or url)
    body='<!doctype html><html lang="ko"><head>'+meta(ogtitle,desc,url,img,False)+'<link rel="stylesheet" href="../style.css?v=4"><script defer src="../share.js?v=1"></script><script defer src="../catalog.js?v=1"></script></head><body style="--theme:'+config["color"]+'">'
    body+=wrap_head(config["brand"])+f'<main class="frame"><article class="issue">{pdf_first}'+archive_section()
    body+='<nav class="webzine-exit" aria-label="홈페이지 연결">'+link("../../index.html","홈페이지 돌아가기","button primary")+link("../index.html","다른 웹진 보기","button")+link(contact,config["cta"],"button")+'</nav><footer class="footer">'+esc(config["brand"])+f' | {dtlabel} 발행 · 각 기사 출처 표시 · 외부 링크는 원문으로 이어집니다.</footer></article></main></body></html>'
    (p/f"{date}.html").write_text(body,encoding="utf8")
    manifest=p/"manifest.json"
    prev=json.loads(manifest.read_text()) if manifest.exists() else []
    record={"date":date,"title":x["question"] or x["items"][0]["title"],"count":len(x["items"]),"url":url,"image":img}
    records=sorted([r for r in prev if r["date"]!=date]+[record],key=lambda r:r["date"],reverse=True)
    manifest.write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
    archive_title=f"{name} · 데일리 웹진"
    archive_url=f"{BASE}/briefings/{slug}/index.html"
    archive='<!doctype html><html lang="ko"><head>'+meta(archive_title,config["label"],archive_url,records[0]["image"],config.get("public_teaser",False))+'<link rel="stylesheet" href="../style.css?v=4"><script defer src="../share.js?v=1"></script><script defer src="../catalog.js?v=1"></script></head><body style="--theme:'+config["color"]+'">'+wrap_head(config["brand"])+'<main class="frame hub"><p class="eyebrow">DAILY WEBZINE</p><h1>'+esc(name)+'</h1><p class="sub">'+esc(config["label"])+'</p><div class="archive"><h2>날짜별 브리핑</h2><ul>'
    for r in records:archive+=f'<li><time datetime="{date_labels(r["date"])[0]}">{date_labels(r["date"])[1]}</time><a href="{r["date"]}.html">{esc(r["title"])}</a> · {r["count"]}건</li>'
    archive+='</ul></div><article class="issue">'+archive_section()+'</article><p><a class="button" href="../../index.html">홈페이지 돌아가기</a></p></main></body></html>';(p/"index.html").write_text(archive)
    return record
def hub(root):
    configs=json.loads((root/"briefings/projects.json").read_text())
    doc="<!doctype html><html lang=\"ko\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><meta name=\"description\" content=\"매일 발행하는 분야별 뉴스와 사례. 카톡·문자 공유용 링크를 바로 복사하세요.\"><meta name=\"robots\" content=\"index,follow\"><title>프로젝트별 데일리 웹진 | 시니어라이프비즈니스</title><link rel=\"canonical\" href=\"https://seniorlifebusiness.vercel.app/briefings/\"><meta property=\"og:type\" content=\"article\"><meta property=\"og:title\" content=\"프로젝트별 데일리 웹진 | 시니어라이프비즈니스\"><meta property=\"og:description\" content=\"매일 발행하는 분야별 뉴스와 사례. 카톡·문자 공유용 링크를 바로 복사하세요.\"><meta property=\"og:url\" content=\"https://seniorlifebusiness.vercel.app/briefings/\"><link rel=\"stylesheet\" href=\"style.css?v=2\"><script defer src=\"share.js?v=1\"></script></head><body style=\"--theme:#244B69\"><header class=\"mast\"><div class=\"frame\"><a class=\"wordmark\" href=\"../index.html\">시니어라이프비즈니스 · 홈</a><a href=\"../index.html#senior-projects\">프로젝트 목록</a></div></header><main class=\"frame hub\"><p class=\"eyebrow\">PROJECT DAILY WEBZINE</p><h1>분야별 데일리 웹진</h1><p class=\"sub\">매일 업데이트되는 현장 소식, 고객에게 링크 하나로 공유하세요. 각 웹진은 다운로드 없이 바로 읽을 수 있습니다.</p><div class=\"owner-shortcut\"><div><strong>웹진 공유 관리실</strong><p>비밀번호 로그인 후 공개·비공개 웹진 14개를 한 화면에서 복사하고 공유하세요.</p></div><a class=\"button primary\" href=\"https://senior-projects.hockeychoi.chatgpt.site/share-desk\" rel=\"noreferrer\">14개 통합보기</a></div><div class=\"group-label\">공개 웹진 · 8개</div><div class=\"grid\">"
    for slug,c in configs.items():
        if c.get("archive_only") or c.get("public_teaser"): continue
        p=root/"briefings"/slug/"manifest.json"
        latest=json.loads(p.read_text())[0] if p.exists() else None
        a=f'{slug}/index.html';fallback=latest["url"] if latest else a
        img=latest["image"] if latest else ""
        issue_date=latest["date"] if latest else ""
        stamp=issue_date[:4]+". "+issue_date[4:6]+". "+issue_date[6:] if latest else ""
        label=f'{stamp} · {latest["count"]}건' if latest else "준비 중"
        disabled="" if latest else " disabled"
        action="발행본 보기" if latest else "지난 호 보기"
        doc+=f'<article class="card" data-project="{slug}" data-issue-date="{esc(issue_date)}" style="--theme:{c["color"]}"><a class="cardimg" href="{esc(fallback)}" data-today><img width="1200" height="630" loading="lazy" src="{esc(img)}" alt="{esc(c["name"])} {esc(stamp)} 발행본 썸네일"></a><div class="cardbody"><h2>{esc(c["name"])}</h2><p data-label>{esc(label)}</p><p>{esc(c["label"])}</p><div class="actions"><a class="button primary" data-today href="{esc(fallback)}">{action}</a><button class="button" data-copy="{esc(fallback)}"{disabled}>이 호 링크 복사</button><a class="button" href="{a}">지난 호</a></div><p class="status" role="status"></p></div></article>'
    doc+="</div><div class=\"group-label\">비공개 웹진 · 6개</div><div class=\"locked-card\" aria-label=\"비공개 분야별 리서치\"><div class=\"locked-head\"><span class=\"locked-badge\"><svg width=\"19\" height=\"19\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\"><rect x=\"5\" y=\"10\" width=\"14\" height=\"11\" rx=\"2\"/><path d=\"M8 10V7a4 4 0 0 1 8 0v3\"/></svg> 비공개</span><h2>지역사회 · 파크골프 · 청소관리</h2></div><p>개별 공유 링크는 비밀번호로 로그인한 공유 관리실에서만 확인할 수 있습니다.</p><a class=\"button\" href=\"https://senior-projects.hockeychoi.chatgpt.site/share-desk\" rel=\"noreferrer\">비밀번호 전용 관리실</a></div><p class=\"note\">비공개 웹진의 내용, 썸네일, 날짜별 주소와 내부 자료는 이 목록에서 공개되지 않습니다.</p><nav class=\"actions\" aria-label=\"다른 페이지로 이동\"><a class=\"button primary\" href=\"../index.html\">홈페이지 돌아가기</a><a class=\"button\" href=\"../index.html#senior-projects\">프로젝트 목록</a><a class=\"button\" href=\"../daily.html\">시니어라이프 비즈니스 체크</a></nav></main><script defer src=\"hub.js?v=2\"></script></body></html>"
    (root/"briefings/index.html").write_text(doc, encoding="utf-8")
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--root",type=Path,default=Path("."));parser.add_argument("--project");parser.add_argument("--input",type=Path);parser.add_argument("--private-output",type=Path);parser.add_argument("--source-pdf",type=Path);parser.add_argument("--hub",action="store_true");a=parser.parse_args()
    if a.hub:hub(a.root)
    else:print(json.dumps(render(a.root,a.project,json.loads(a.input.read_text()),a.private_output,a.source_pdf),ensure_ascii=False))
