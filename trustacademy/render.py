"""Print a Trust Academy JSON issue as an A4 handout.

Usage: python3 trustacademy/render.py trustacademy/003.json trustacademy/003.pdf
Needs Chromium, Noto CJK, playwright, qrcode[pil], and pymupdf.
"""
import base64
import io
import json
import shutil
import sys
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit

import fitz
import qrcode
from playwright.sync_api import sync_playwright


def purchase_urls(data):
    """Kyobo print and eBook editions listed on the site's publication page."""
    if data["type"] != "book":
        return ()
    editions = {
        1: ("S000202631130", "E000005265034"),
        2: ("S000219144223", "E000012575329"),
    }.get(int(data["no"]))
    if not editions:
        return ()
    return (f"https://product.kyobobook.co.kr/detail/{editions[0]}",
            f"https://ebook-product.kyobobook.co.kr/dig/epd/ebook/{editions[1]}")


CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{--ink:#122f43;--green:#09665b;--copper:#965327;--rule:#cbd8d5;font-size:17px}
body{width:210mm;height:296mm;padding:11mm 14mm 10mm;font-family:"Noto Sans CJK KR",sans-serif;
 color:var(--ink);letter-spacing:-.03em;word-break:keep-all;overflow-wrap:anywhere;line-height:1.5;
 print-color-adjust:exact;-webkit-print-color-adjust:exact}
main{height:100%;display:flex;flex-direction:column}
a{color:inherit;text-decoration:none}
header,footer{display:flex;justify-content:space-between;align-items:center}
header{border-top:4px solid var(--ink);padding:.6rem 0;border-bottom:1px solid var(--ink)}
.brand{display:flex;align-items:center;gap:.8rem;font-size:1.14rem;font-weight:700;letter-spacing:-.05em}
.brand span{font:700 .68rem Arial,sans-serif;letter-spacing:.16em;color:var(--green)}
.issue{font-weight:700;font-size:.82rem}
time{padding-left:.8rem;margin-left:.8rem;border-left:1px solid var(--rule);
 font:normal .8rem Arial,sans-serif;letter-spacing:.05em}
article{flex:auto;display:flex;flex-direction:column}
.intro{padding:1.25rem 0 .96rem}
h1{font:700 2.05rem/1.38 "Noto Serif CJK KR",serif;letter-spacing:-.065em;text-wrap:balance}
.daily h1{font-size:1.76rem}
.enTitle{font:italic 1.38rem/1.3 "Liberation Serif",serif;letter-spacing:0;color:var(--green);margin-top:.25rem}
.credit{margin-top:.55rem;font-size:.83rem;color:#47616a}
.lead{font-size:1.03rem;line-height:1.55;margin-top:.6rem;color:#243e4b}
section{display:flex;align-items:center;gap:1rem;padding:.8rem 0;flex:auto;border-top:1px solid var(--rule)}
aside{flex:0 0 7rem;align-self:flex-start;color:var(--green);font-size:.9rem;font-weight:700}
aside span{display:block;font:normal 1.9rem/1.12 "Liberation Serif",serif;font-variant-numeric:lining-nums;
 letter-spacing:-.03em;color:var(--copper);margin-bottom:.26rem}
.book aside{flex:0 0 3rem}
h2{font-size:1.17rem;line-height:1.42;letter-spacing:-.045em}
.body{font-size:.97rem;color:#203b48;margin-top:.28rem;line-height:1.53}
.ask,.en{color:var(--green);margin-top:.34rem}
.ask{font-size:.9rem;font-weight:700}
.en{font:normal 1.04rem/1.32 "Liberation Serif",serif;letter-spacing:0;word-break:normal}
.exercise{background:#f7f4ea;border-left:3px solid var(--copper);padding:.8rem 1rem;display:flex;gap:1rem;
 align-items:baseline;margin-top:.2rem}
.exercise b{color:var(--copper);white-space:nowrap;font-size:.9rem}
.exercise p{font-weight:700;font-size:.97rem}
footer{border-top:1px solid var(--ink);padding:.65rem 0 0;margin-top:1.1rem;gap:.6rem}
.refs{flex:1;min-width:0}
.refs b{font-size:.8rem}
.links{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.2rem .65rem;margin-top:.3rem}
.book .links{grid-template-columns:1fr}
.book .with-store{grid-template-columns:1fr auto;align-items:center;gap:1rem}
.store{display:flex;gap:.85rem;align-items:center;white-space:nowrap;font-size:.77rem;
 color:#48606c;border-left:1px solid var(--rule);padding-left:1.15rem}
.links a{font-size:.77rem;text-decoration:underline;text-underline-offset:3px;
 text-decoration-color:#7aafa6;color:var(--green)}
.note{font-size:.73rem;margin-top:.55rem;color:#48606c}
.qr{display:flex;flex-direction:column;align-items:center;font-size:.71rem;color:var(--green);font-weight:700}
.qr img{width:23mm;height:23mm}
"""


def issue_link(data):
    return f'https://seniorlifebusiness.vercel.app/trustacademy.html?issue={int(data["no"])}'


def html(data):
    book = data["type"] == "book"
    url = issue_link(data)
    image = io.BytesIO()
    qrcode.make(url, box_size=8, border=4).save(image, format="PNG")
    encoded = base64.b64encode(image.getvalue()).decode("ascii")
    if len(data["sections"]) != 3 or not data["sources"]:
        raise ValueError("Three sections and at least one source are required")
    items, links = [], []
    for i, item in enumerate(data["sections"], 1):
        label = "" if book else esc(item["label"])
        sub = (f'<p class="en" lang="en">{esc(item["en"])}</p>' if book
               else f'<p class="ask">{esc(item["ask"])}</p>')
        refs = " ".join(f"[{int(i)}]" for i in item.get("refs", []))
        refs = f'<small style="color:#48606c;white-space:nowrap"> {refs}</small>' if refs else ""
        items.append(f"""<section><aside><span>{i:02d}</span>{label}</aside>
        <div><h2>{esc(item['title'])}</h2><p class="body">{esc(item['body'])}{refs}</p>{sub}</div></section>""")
    for index, src in enumerate(data["sources"], 1):
        parts = urlsplit(src["url"])
        if parts.scheme not in ("https", "http") or not parts.netloc:
            raise ValueError("Invalid source URL")
        prefix = "" if book else f"[{index}] "
        links.append(f'<a href="{esc(src["url"])}">{prefix}{esc(src["label"])} ↗</a>')
    credits = store = ""
    purchase = purchase_urls(data)
    if purchase:
        store = f"""<span class="store">교보문고
          <a href="{purchase[0]}">종이책 구매 ↗</a>
          <a href="{purchase[1]}">eBook 구매 ↗</a></span>"""
    if book:
        credits = f"""<div lang="en" class="enTitle">{esc(data['enTitle'])}</div>
        <div class="credit">{esc(data['credit'])}</div>"""
    return f"""<!doctype html><html lang="ko"><meta charset="utf-8">
    <title>신탁 아카데미 {int(data['no'])}호 | {esc(data['title'])}</title>
    <style>{CSS}</style><body class="{'book' if book else 'daily'}"><main>
    <header><a href="{url}" class="brand">신탁 아카데미<span>TRUST ACADEMY</span></a>
    <div class="issue">{'책으로 읽는 신탁' if book else '데일리 리포트'} · {int(data['no'])}호<time>{esc(data['date']).replace('-', '. ')}</time></div></header>
    <article><div class="intro"><h1>{esc(data['title'])}</h1>{credits}
    <p class="lead">{esc(data['lead'])}</p></div>{''.join(items)}
    <div class="exercise"><b>함께 해보기</b><p>{esc(data['exercise'])}</p></div></article>
    <footer><div class="refs"><b>{'도서 정보' if book else '자료와 원문'}</b>
    <div class="links{' with-store' if store else ''}">{''.join(links)}{store}</div>
    <p class="note">교육용 자료입니다. 신탁의 조건과 효력은 국가와 계약에 따라 달라집니다.</p></div>
    <a class="qr" href="{url}"><img alt="이 호의 QR 코드" src="data:image/png;base64,{encoded}">웹에서 읽기</a></footer>
    </main></body></html>"""


def render(data, path):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("/tmp/chromium") or shutil.which("chromium"))
        page = browser.new_page()
        page.emulate_media(media="print")
        page.set_content(html(data))
        page.evaluate("document.fonts.ready")
        # Use the largest type that leaves all text, references and the QR in bounds.
        size = page.evaluate("""() => {
          const main = document.querySelector("main");
          for (let n = 18; n >= 13; n -= .25) {
            document.documentElement.style.fontSize = n + "px";
            if (main.scrollHeight <= main.clientHeight && main.scrollWidth <= main.clientWidth) return n;
          }
        }""")
        if not size:
            raise ValueError("Shorten this issue to fit on one A4 page")
        pdf = page.pdf(format="A4", print_background=True, prefer_css_page_size=True)
        browser.close()
    with fitz.open(stream=pdf, filetype="pdf") as doc:
        if len(doc) != 1:
            raise ValueError("Expected one page")
        seen = {link.get("uri") for link in doc[0].get_links()}
        expected = {issue_link(data), *purchase_urls(data), *(s["url"] for s in data["sources"])}
        if not expected.issubset(seen):
            raise ValueError("Missing PDF link annotations")
        path.write_bytes(doc.tobytes(garbage=4, deflate=True))
    print(f"{path} | A4 | {size:g}px | {path.stat().st_size} bytes")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: render.py issue.json issue.pdf")
    render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]))
