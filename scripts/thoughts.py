"""Publish editor-verified Brunch essays or in-house originals and their illustrations.
From project root: python3 scripts/thoughts.py BRUNCH_ID [BRUNCH_ID ...] or ORIGINAL_SLUG.
Keep the Brunch archive numeric; standalone originals live in thoughts/originals.json.
Only selected posts need their WebP assets in a sparse checkout.
"""

import json
import re
import sys
from datetime import date
from html import escape as h
from pathlib import Path
from urllib.parse import urlsplit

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


def verify_media(a):
    from PIL import Image, ImageChops
    num = a["id"]
    imgs = []
    for key in (["cover"] if (a.get("directSingleImage") is True or a.get("onePageOriginal") is True) else ["cover", "summary"]) + (["concept"] if a.get("conceptAlt") else []):
        name = f"thoughts/{num}/{key}.webp"
        with Image.open(name) as im:
            if im.format != "WEBP":
                raise ValueError(
                    "Use the two full illustrations, not a list thumbnail: " + name
                )
            im.load()
            imgs.append(im.convert("RGB").resize((48, 48)))
    if any(not ImageChops.difference(left, right).getbbox() for i,left in enumerate(imgs) for right in imgs[i+1:]):
        raise ValueError("The illustrations must be distinct")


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


def latest_order(a):
    # Same-day Brunch entries use their publication sequence; originals remain in the list.
    return (a["date"], isinstance(a["id"], int), a["id"] if isinstance(a["id"], int) else str(a["id"]))


def teaser(a):
    return f"""<a class="th-home" href="thought-{a['id']}.html"><span class="wrap th-home-row">
<img src="thoughts/{a['id']}/cover.webp" width="64" height="64" alt="">
<span class="th-home-kicker">최학희의 단상 {stamp(a)}</span>
<strong>{h(a['title'])}</strong>
<span class="th-home-lede">{h(a['summaryTitle'])}</span>
<span class="th-home-go">단상 전문 보기 {icon('right')}</span>
</span></a>"""

def paragraph_html(paragraphs):
    return "\n".join("<p>" + h(x) + "</p>" for x in paragraphs)


def panel(a, alone=False):
    num = a["id"]
    title = h(a["title"])
    url = HOME + f"thought-{num}.html"
    original = a.get("source") == "original"
    text = paragraph_html(a["paragraphs"])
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

    single = a.get("directSingleImage") is True and not original
    one_page = original and a.get("onePageOriginal") is True
    section_class = ' class="th-original th-single-image"' if one_page else ' class="th-original"' if original else ' class="th-single-image"' if single else ''
    channel = ('<span class="th-original-channel">시니어라이프비즈니스 원저작</span>' if original else
               f'<a class="th-channel" href="{BRUNCH}" target="_blank" rel="noopener noreferrer">브런치 {icon("out")}</a>')
    original_link = ('' if original else
                     f'<a class="th-read" href="{BRUNCH}{num}" target="_blank" rel="noopener noreferrer">브런치 원문 {icon("out")}</a>')
    def original_art(role, label, extra=""):
        src = f"thoughts/{num}/{role}.webp"
        alt = h(a[role + "Alt"])
        download = f"thoughts/{num}/{role}.png"
        return (f'<figure class="th-original-figure {extra}">{art(role,label)}'
                f'<a class="th-direct-download" href="{download}" download="최학희의_단상_{num}_{role}.png">{label} PNG 저장</a></figure>')
    longform = ""
    visual_block = '' if one_page else art('cover','브런치 원본 이미지') if single else art('cover','썸네일') + "\n" + art('summary','한 장 요약')
    if one_page:
        visual_block = original_art('cover', a.get('coverLabel', '한 장 개념도'), 'th-cover-art')
    elif original:
        parts = []
        for i, section in enumerate(a.get("sections", [])):
            heading_level = "h2" if alone else "h4"
            parts.append(f'<section class="th-original-subsection"><{heading_level}>{h(section["heading"])}</{heading_level}>' +
                         paragraph_html(section["paragraphs"]) + '</section>')
            if alone and i == 1 and a.get("conceptAlt"):
                parts.append(original_art('concept', '나다움세권 개념도', 'th-wide-art'))
        if alone:
            parts.append(original_art('summary', '네 컷 한 장 요약', 'th-wide-art'))
        if a.get("sources"):
            parts.append('<section class="th-original-sources"><h3>참고 자료</h3><ul>' +
                         ''.join('<li><a href="' + h(source["url"]) + '" target="_blank" rel="noopener noreferrer">' +
                                 h(source["label"]) + '</a></li>' for source in a["sources"]) + '</ul></section>')
        rest = "\n".join(parts)
        if alone:
            essay = f'<div class="th-text">{text}</div>'
            visual_block = original_art('cover', '썸네일', 'th-cover-art')
            longform = f'<div class="th-longform th-text">{rest}<p class="th-by">{signature}</p></div>'
        else:
            essay = (f'<div class="th-text th-preview">{text}</div>'
                     f'<details class="th-full"><summary>단상 전문 펼쳐보기</summary>'
                     f'<div class="th-text">{rest}</div><p class="th-by">{signature}</p></details>')
            visual_block = original_art('cover', '썸네일') + original_art('summary', '네 컷 한 장 요약')
            if a.get("conceptAlt"):
                visual_block += original_art('concept', '나다움세권 개념도', 'th-wide-art')
    return f"""<section id="thoughts"{section_class} aria-labelledby="th-heading" data-id="{num}">
<div class="wrap">
 <div class="th-heading">
 <{section_tag} id="th-heading">{icon("pen")}최학희의 단상</{section_tag}>
 <span>초고령사회 전환 전략</span>
 {channel if alone else ""}
 </div>
 <article class="th-body">
  <div class="th-essay">
   <div class="th-meta">{stamp(a)} <span>{tags}</span></div>
   <{title_tag} class="th-title">{linked}</{title_tag}>
   {essay}
  </div>
  <div class="th-visuals">
   {visual_block}
  </div>
  {longform}
  <div class="th-actions">
   {full_link}
   {original_link}
   <button type="button" data-th-share data-url="{url}" data-title="{title}" hidden>{icon('share')} 이 글 공유</button>
  </div>
 </article>
 <section id="th-archive" aria-labelledby="th-archive-title" hidden>
  <div class="th-index-head"><h3 id="th-archive-title">전체 단상</h3><input id="th-query" type="search" placeholder="단상 제목·주제·날짜 검색" aria-label="단상 제목·주제·날짜 검색"></div>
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
    from PIL import Image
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
        "image": [cover] if (a.get("directSingleImage") is True or a.get("onePageOriginal") is True) else [cover, cover.replace("cover.webp", "summary.webp")],
        "url": url,
    }
    if a.get("source") == "original":
        schema["copyrightHolder"] = {"@type": "Person", "name": "최학희"}
        schema["copyrightYear"] = int(a["date"][:4])
        if a.get("conceptAlt"):
            schema["image"].append(cover.replace("cover.webp", "concept.webp"))
        if a.get("sources"):
            schema["citation"] = [source["url"] for source in a["sources"]]
    else:
        schema["isBasedOn"] = BRUNCH + str(num)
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
<link rel="stylesheet" href="thoughts.css?v=20270102-reading">
<script defer src="assets/analytics-config.js?v=20261201-ga4"></script>
<script defer src="assets/site-analytics.js?v=20261226-original"></script>
<script defer src="thoughts.js?v=20270102-reading"></script><link rel="stylesheet" href="inquiry.css?v=20261222"/>
<!-- SLB mobile navigation -->
<link rel="stylesheet" href="mobile-app.css?v=20261222-dashboard">
<script defer src="mobile-app.js?v=20261225-project-art"></script>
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


def valid_body(a):
    return (a.get("paragraphs") and a.get("tags") and all(
        type(v) == str and v.strip() for v in a["paragraphs"] + a["tags"]))


def read_originals():
    path = Path("thoughts/originals.json")
    if not path.exists():
        return []
    originals = json.loads(read(path))
    for a in originals:
        key = a.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9-]*-\d{8}", key):
            raise ValueError("Check original ID " + str(key))
        if a.get("source") != "original" or key.rsplit("-",1)[1] != a["date"].replace("-",""):
            raise ValueError("Check original source and date")
        if date.fromisoformat(a["date"]) < date(2026, 12, 17) or not all(
            a.get(k, "").strip() for k in (("title", "summaryTitle", "coverAlt", "signature") if a.get("onePageOriginal") is True else FIELDS + ("signature",))
        ) or not valid_body(a):
            raise ValueError("Missing original attribution, title, illustrations or body")
        if a.get("onePageOriginal") is not True and (not a.get("sections") or not all(
            isinstance(x.get("heading"), str) and x["heading"].strip() and
            x.get("paragraphs") and all(isinstance(p, str) and p.strip() for p in x["paragraphs"])
            for x in a["sections"]
        )):
            raise ValueError("Check original sections")
        for source in a.get("sources", []):
            url = urlsplit(source.get("url",""))
            if (url.scheme not in ("http","https") or not url.hostname or url.username or url.password
                or not source.get("label","").strip()):
                raise ValueError("Check original source reference")
    return originals


def version_assets(src):
    return re.sub(r"(thoughts\.(?:css|js))\?v=[^\"']+", r"\1?v=20270102-reading", src)


def approved_thoughts():
    return json.loads(read("thoughts/archive.json")) + read_originals()


def latest_thought(articles=None, as_of=None):
    articles = approved_thoughts() if articles is None else articles
    candidates = [a for a in articles if as_of is None or a["date"] <= as_of]
    return max(candidates, key=latest_order) if candidates else None


def sync_views(articles=None):
    """Reconcile the homepage, rolling research, current dated issue and future template."""
    articles = approved_thoughts() if articles is None else articles
    latest = latest_thought(articles)
    if latest is None:
        raise ValueError("No approved thoughts")
    index = version_assets(replace_block(read("index.html"), teaser(latest)))
    if 'src="thoughts.js?' not in index:
        index = index.replace('</head>', '<script defer src="thoughts.js?v=20270102-reading"></script>\n</head>', 1)
    daily = version_assets(replace_block(read("daily.html"), panel(latest)))
    output = {
        "index.html": index,
        "daily.html": daily,
        "scripts/daily.template.html": version_assets(replace_block(
            read("scripts/daily.template.html"), panel(latest).replace("$", "$$"))),
    }
    edition = re.search(r'<main[^>]*data-edition="(\d{4}-\d{2}-\d{2})"', daily)
    if edition:
        issue = Path("daily-" + edition[1].replace("-", "") + ".html")
        dated_latest = latest_thought(articles, edition[1])
        if issue.exists() and dated_latest:
            output[str(issue)] = version_assets(replace_block(read(issue), panel(dated_latest)))
    return output


def build(ids):
    archive = "thoughts/archive.json"
    articles = json.loads(read(archive))
    lookup = {}
    for a in articles:
        key = a["id"]
        if type(key) is not int or (key != 2251 and key < 2254) or key in lookup:
            raise ValueError("Check selected Brunch ID or duplicate " + str(key))
        if date.fromisoformat(a["date"]) < date(2026, 12, 17) or not all(
            a.get(k, "").strip() for k in (("title", "summaryTitle", "coverAlt") if a.get("directSingleImage") is True else FIELDS)
        ):
            raise ValueError("Missing attribution, title or image information")
        if not valid_body(a):
            raise ValueError("Check body and tags")
        lookup[key] = a
    articles.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    originals = read_originals()
    for a in originals:
        if a["id"] in lookup:
            raise ValueError("Duplicate original " + a["id"])
        lookup[a["id"]] = a
    latest = latest_thought(articles + originals)
    output = sync_views(articles + originals)
    output[archive] = json.dumps(articles, ensure_ascii=False, indent=2) + "\n"
    index = output["index.html"]
    for key in ids:
        verify_media(lookup[key])
        output[f"thought-{key}.html"] = permalink(lookup[key], index)
        # A standalone original belongs on its own day's dated issue as well as the rolling hub.
        issue = Path("daily-" + lookup[key]["date"].replace("-","") + ".html")
        if issue.exists():
            dated_latest = latest_thought(articles + originals, lookup[key]["date"])
            output[str(issue)] = version_assets(replace_block(read(issue), panel(dated_latest)))
    sitemap = read("sitemap.xml")
    ids_to_list = articles + originals
    ids_to_replace = "|".join(re.escape(str(a["id"])) for a in ids_to_list)
    sitemap = re.sub(
        r" *<url><loc>" + re.escape(ORIGIN) + r"thought-(?:" + ids_to_replace + r")\.html</loc>[^\n]+\n",
        "",
        sitemap,
    )
    urls = "".join(
        f'  <url><loc>{ORIGIN}thought-{a["id"]}.html</loc><lastmod>{a["date"]}</lastmod></url>\n'
        for a in sorted(ids_to_list, key=lambda x: x["date"], reverse=True)
    )
    output["sitemap.xml"] = sitemap.replace("</urlset>", urls + "</urlset>")
    for name, content in output.items():
        Path(name).write_text(content, encoding="utf-8")
    print("Thoughts:", len(ids_to_list), "latest:", latest["title"], "built:", ids)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sync-only"]:
        for name, content in sync_views().items():
            Path(name).write_text(content, encoding="utf-8")
        print("Latest thought synchronized:", latest_thought()["title"])
    else:
        if len(sys.argv) < 2:
            raise SystemExit("Provide a Brunch post ID, original slug or --sync-only")
        build([int(arg) if arg.isdigit() else arg for arg in sys.argv[1:]])
