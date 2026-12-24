"""Publish an editor-verified Brunch essay and its two illustrations.
From project root run: python3 scripts/thoughts.py BRUNCH_ID [BRUNCH_ID ...]
Only the selected posts need their WebP assets in a sparse checkout.
"""

import json
import re
import sys
from datetime import date
from html import escape as h
from pathlib import Path
from PIL import Image, ImageChops

HOME = "https://seniorlifebusiness.vercel.app/"
ORIGIN = HOME
BRUNCH = "https://brunch.co.kr/@hockeyto/"
FIELDS = ("title", "summaryTitle", "coverAlt", "summaryAlt")


def read(name):
    return Path(name).read_text(encoding="utf-8")


def replace_block(src, body):
    output, count = re.subn(
        r"<!--thoughts:start-->.*?<!--thoughts:end-->",
        lambda _: "<!--thoughts:start-->\n" + body + "\n<!--thoughts:end-->",
        src,
        flags=re.S,
    )
    if count != 1:
        raise ValueError("Expected a single thoughts marker")
    return output


def verify_media(num):
    imgs = []
    for key in ["cover", "summary"]:
        name = f"thoughts/{num}/{key}.webp"
        with Image.open(name) as im:
            if im.format != "WEBP":
                raise ValueError(
                    "Use the two full illustrations, not a list thumbnail: " + name
                )
            im.load()
            imgs.append(im.convert("RGB").resize((48, 48)))
    if not ImageChops.difference(*imgs).getbbox():
        raise ValueError("The illustration and the summary must be distinct")


def icon(kind):
    path = {
        "right": "M3 12h17m-6-6 6 6-6 6",
        "close": "M5 5l14 14M5 19 19 5",
        "out": "M5 19 19 5M6 5h13v13",
        "share": "M12 14V3M7 8l5-5 5 5M6 11H4v10h16V11h-2",
        "zoom": "M16 16l5 5M6 10h8m-4-4v8M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0",
        "pen": "M12 19l-7 1 1-7L17 2l6 6-11 11ZM14 5l6 6M6 13l6 6M3 22l5-5",
    }[kind]
    return f'<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{path}"/></svg>'


def stamp(a):
    return '<time datetime="{}">{}</time>'.format(
        a["date"], a["date"].replace("-", ". ")
    )


def teaser(a):
    return f"""<a class="th-home" href="daily.html#thoughts"><span class="wrap th-home-row">
<img src="thoughts/{a['id']}/cover.webp" width="64" height="64" alt="">
<span class="th-home-kicker">최학희의 단상</span>
<strong>{h(a['title'])}</strong>
<span class="th-home-lede">{h(a['summaryTitle'])}</span>
<span class="th-home-go">단상 읽기 {icon('right')}</span>
</span></a>"""


def panel(a, alone=False):
    num = a["id"]
    title = h(a["title"])
    url = HOME + f"thought-{num}.html"
    text = "\n".join("<p>" + h(x) + "</p>" for x in a["paragraphs"])
    signature = h(a.get("signature") or "최학희")
    essay = f'<div class="th-text">{text}</div>\n   <p class="th-by">{signature}</p>'
    if not alone and len(a["paragraphs"]) > 1:
        first = "<p>" + h(a["paragraphs"][0]) + "</p>"
        rest = "\n".join("<p>" + h(x) + "</p>" for x in a["paragraphs"][1:])
        essay = (f'<div class="th-text th-preview">{first}</div>\n'
                 f'   <details class="th-full"><summary>단상 전문 펼쳐보기</summary>'
                 f'<div class="th-text">{rest}</div><p class="th-by">{signature}</p></details>')
    full_link = "" if alone else f'<a class="th-permalink" href="thought-{num}.html">단상 전문 페이지</a>'
    tags = " · ".join(h(word) for word in a["tags"][:2])
    section_tag = "p" if alone else "h2"
    title_tag = "h1" if alone else "h3"
    linked = title if alone else f'<a href="thought-{num}.html">{title}</a>'
    loading = "eager" if alone else "lazy"

    def art(role, label):
        src = f"thoughts/{num}/{role}.webp"
        alt = h(a[role + "Alt"])
        return f"""<a class="th-art" data-label="{label}" href="{src}" aria-label="{label} 크게 보기">
<img src="{src}" alt="{alt}" loading="{loading}" decoding="async">
<span>{label}<span>크게 보기 {icon('zoom')}</span></span></a>"""

    return f"""<section id="thoughts" aria-labelledby="th-heading" data-id="{num}">
<div class="wrap">
 <div class="th-heading">
 <{section_tag} id="th-heading">{icon("pen")}최학희의 단상</{section_tag}>
 <span>초고령사회 전환 전략</span>
 <a class="th-channel" href="https://brunch.co.kr/@hockeyto" target="_blank" rel="noopener noreferrer">브런치 {icon('out')}</a>
 </div>
 <article class="th-body">
  <div class="th-essay">
   <div class="th-meta">{stamp(a)} <span>{tags}</span></div>
   <{title_tag} class="th-title">{linked}</{title_tag}>
   {essay}
  </div>
  <div class="th-visuals">
   {art('cover','썸네일')}
   {art('summary','한 장 요약')}
  </div>
  <div class="th-actions">
   {full_link}
   <a class="th-read" href="{BRUNCH}{num}" target="_blank" rel="noopener noreferrer">브런치 원문 {icon('out')}</a>
   <button type="button" data-th-share data-url="{url}" data-title="{title}" hidden>{icon('share')} 이 글 공유</button>
  </div>
 </article>
 <section id="th-archive" aria-labelledby="th-archive-title" hidden>
  <div class="th-index-head"><h3 id="th-archive-title">다른 단상</h3><input id="th-query" type="search" placeholder="단상 제목·주제·날짜 검색" aria-label="단상 제목·주제·날짜 검색"></div>
  <span class="visually-hidden" id="th-count" role="status"></span><div id="th-list"></div><button type="button" id="th-more" hidden>더 보기</button>
 </section>
</div>
<dialog id="th-view" aria-labelledby="th-view-title">
 <div class="th-tools"><h2 id="th-view-title">한 장 요약</h2><button type="button" data-th-zoom>확대</button><a data-th-original target="_blank" rel="noopener">새 창</a><a data-th-download download>저장</a><button type="button" data-th-close aria-label="이미지 닫기" autofocus>{icon('close')}</button></div>
 <div class="th-viewport"><img alt=""/></div>
</dialog>
<dialog id="th-share" aria-labelledby="th-share-title">
 <div class="th-tools"><h2 id="th-share-title">이 글 공유</h2><button type="button" data-th-close aria-label="공유 닫기">{icon('close')}</button></div>
 <p>{title}</p>
 <input readonly aria-label="단상 공유 주소" value="{url}">
 <div class="th-actions"><button type="button" data-th-copy>주소 복사</button><button type="button" data-th-native hidden>앱으로 공유</button></div>
 <p role="status" data-th-msg></p>
</dialog>
</section>"""


def permalink(a, index):
    header = re.search(r'<header class="site-header">.*?</header>', index, re.S)[0]
    header = header.replace(' aria-current="page"', "").replace(
        'class="daily-nav"', 'class="daily-nav" aria-current="page"'
    )
    footer = re.search(r'<footer class="site-footer">.*?</footer>', index, re.S)[0]
    num = a["id"]
    title = h(a["title"]) + " | 최학희의 단상"
    desc = h(a["summaryTitle"] + " · " + a["paragraphs"][0].replace("\n", " ")[:120])
    url = HOME + f"thought-{num}.html"
    cover = HOME + f"thoughts/{num}/cover.webp"
    card = HOME + f"thoughts/{num}/share.jpg"
    with Image.open(f"thoughts/{num}/cover.webp") as source:
        width, height = source.size
        source.convert("RGB").save(
            f"thoughts/{num}/share.jpg", quality=92, optimize=True, subsampling=0
        )
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": a["title"],
        "datePublished": a["date"],
        "inLanguage": "ko",
        "author": {"@type": "Person", "name": "최학희", "url": HOME},
        "image": [cover, cover.replace("cover.webp", "summary.webp")],
        "url": url,
        "isBasedOn": BRUNCH + str(num),
    }
    schema.update({'@id':url+'#article','author':{'@id': 'https://seniorlifebusiness.vercel.app/#choi-hockey', '@type': 'Person', 'name': '최학희', 'url': 'https://seniorlifebusiness.vercel.app/profile.html'},'publisher':{'@id': 'https://seniorlifebusiness.vercel.app/#organization', '@type': 'Organization', 'name': '시니어라이프비즈니스', 'url': 'https://seniorlifebusiness.vercel.app/'}})
    ld = json.dumps(schema, ensure_ascii=False).replace("<", r"\u003c")
    return f"""<!doctype html>
<html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="canonical" href="{url}">
<meta name="author" content="최학희"><meta name="description" content="{desc}">
<meta property="og:type" content="article"><meta property="og:site_name" content="최학희의 시니어트렌드">
<meta property="og:locale" content="ko_KR"><meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{card}"><meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{width}"><meta property="og:image:height" content="{height}">
<meta property="og:image:alt" content="{h(a['coverAlt'])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{card}">
<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="style.css?v=teaching-model-20261127">
<link rel="stylesheet" href="institutional.css?v=20261212-1">
<link rel="stylesheet" href="daily-entry.css?v=20261218">
<link rel="stylesheet" href="daily.css?v=20261218">
<link rel="stylesheet" href="thoughts.css?v=1">
<script defer src="assets/analytics-config.js?v=20261201-ga4"></script>
<script defer src="assets/site-analytics.js?v=20261218-thoughts"></script>
<script defer src="thoughts.js?v=1"></script><link rel="stylesheet" href="inquiry.css?v=20261222"/>
<!-- SLB mobile navigation -->
<link rel="stylesheet" href="mobile-app.css?v=20261222-dashboard">
<script defer src="mobile-app.js?v=20261222-dashboard"></script>
</head>
<body class="institutional page-daily th-page"><a class="skip-link" href="#main-content">본문 바로가기</a>
{header}
<main class="dt" id="main-content">
<div class="wrap dt-top"><div class="dt-title"><a href="daily.html" lang="en">Daily Trend Research</a> <span>최학희의 시니어트렌드</span></div><a href="daily.html#thoughts" class="th-latest">최신 단상 {icon('right')}</a></div>
{panel(a,True)}
<a class="th-next" href="daily.html"><span class="wrap"><span>매일 아침, 시니어트렌드 10건을 한눈에</span><strong>데일리 리서치 읽기 {icon('right')}</strong></span></a>
</main>
{footer}
</body></html>
"""


def build(ids):
    archive = "thoughts/archive.json"
    articles = json.loads(read(archive))
    lookup = {}
    for a in articles:
        key = a["id"]
        if type(key) is not int or (key != 2251 and key < 2254) or key in lookup:
            raise ValueError("Check selected Brunch ID or duplicate " + str(key))
        if date.fromisoformat(a["date"]) < date(2026, 12, 17) or not all(
            a.get(k, "").strip() for k in FIELDS
        ):
            raise ValueError("Missing attribution, title or image information")
        if (
            not a.get("paragraphs")
            or not a["tags"]
            or not all(
                type(v) == str and v.strip() for v in a["paragraphs"] + a["tags"]
            )
        ):
            raise ValueError("Check body and tags")
        lookup[key] = a
    articles.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    latest = articles[0]
    index = replace_block(read("index.html"), teaser(latest))
    output = {
        archive: json.dumps(articles, ensure_ascii=False, indent=2) + "\n",
        "index.html": index,
    }
    block = panel(latest)
    output["daily.html"] = replace_block(read("daily.html"), block)
    # Keep a static copy in the daily template. Its morning build needs no new dependencies.
    template = "scripts/daily.template.html"
    output[template] = replace_block(read(template), block.replace("$", "$$"))
    for key in ids:
        verify_media(key)
        output[f"thought-{key}.html"] = permalink(lookup[key], index)
    sitemap = read("sitemap.xml")
    sitemap = re.sub(
        r" *<url><loc>" + re.escape(ORIGIN) + r"thought-\d+\.html</loc>[^\n]+\n",
        "",
        sitemap,
    )
    urls = "".join(
        f'  <url><loc>{ORIGIN}thought-{a["id"]}.html</loc><lastmod>{a["date"]}</lastmod></url>\n'
        for a in articles
    )
    output["sitemap.xml"] = sitemap.replace("</urlset>", urls + "</urlset>")
    for name, content in output.items():
        Path(name).write_text(content, encoding="utf-8")
    print("Thoughts:", len(articles), "latest:", latest["title"], "built:", ids)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Provide the Brunch post ID")
    build([int(arg) for arg in sys.argv[1:]])
