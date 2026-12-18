"""Build a one-page PDF and a 4:5 card from the public issue. Run from the repository root.
python3 scripts/daily_print.py daily/YYYYMMDD/issue.json
Requires Noto Sans CJK, fonttools, reportlab, pymupdf, qrcode, Pillow and zxing-cpp.
Use a working copy. Only replace the local files after the QR and link checks pass.
"""

from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
import json, sys
from functools import lru_cache
from io import BytesIO
import qrcode
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import registerFont, stringWidth
from reportlab.pdfbase.ttfonts import TTFont as PDFfont
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
import fitz, zxingcpp
from PIL import Image
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

source = Path(sys.argv[1])
issue = json.loads(source.read_text(encoding="utf-8"))
day = date.fromisoformat(issue["date"])
stamp = day.strftime("%Y. %m. %d.  ") + "월화수목금토일"[day.weekday()] + "요일"
serial = issue["number"]
items = issue["items"]
home = "https://seniorlifebusiness.vercel.app/"
book = home + "publication.html"
latest = home + "daily.html"
if [i["category"] for i in items] != ["global"] * 4 + ["business"] * 3 + ["life"] * 3:
    raise ValueError("Expected 4 global, 3 business and 3 lifestyle entries")
if [items[n - 1]["category"] for n in issue["highlights"]] != [
    "global",
    "business",
    "life",
]:
    raise ValueError("Highlight one story from each section")
work = TemporaryDirectory()
tmp = Path(work.name)
cover_art = Image.open("assets/trend-2027.webp").convert("RGB")
cover_art.thumbnail((360, 480), Image.Resampling.LANCZOS)


def prepare():
    text = (
        Path(__file__).read_text()
        + json.dumps(issue, ensure_ascii=False)
        + stamp
        + "₩☆▶★「」↗→·○《》『』"
    )
    for w in ["Bold", "Regular"]:
        name = "SLBBrief" + w
        font = TTFont(
            "/usr/share/fonts/opentype/noto/NotoSansCJK-" + w + ".ttc", fontNumber=1
        )
        cmap = font.getBestCmap()
        missing = {
            c
            for c in json.dumps(issue, ensure_ascii=False)
            if not c.isspace() and ord(c) not in cmap
        }
        if missing:
            raise ValueError(f"Unsupported glyphs {missing}")
        cmap = {ord(c): cmap[ord(c)] for c in sorted(set(text)) if ord(c) in cmap}
        order = [".notdef"] + sorted(set(cmap.values()) - {".notdef"})
        orig = font.getGlyphSet()
        glyphs = {}
        for gn in order:
            pen = TTGlyphPen(None)
            orig[gn].draw(Cu2QuPen(pen, max_err=0.6, reverse_direction=True))
            glyphs[gn] = pen.glyph()
        fb = FontBuilder(font["head"].unitsPerEm, isTTF=True)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics({n: font["hmtx"][n] for n in order})
        fb.setupHorizontalHeader(ascent=880, descent=-120)
        fb.setupNameTable(
            {
                "familyName": "SLB Brief",
                "styleName": w,
                "psName": name,
                "fullName": "SLB Brief " + w,
                "uniqueFontIdentifier": name,
                "copyright": font["name"].getDebugName(0) or "Noto Sans CJK",
            }
        )
        fb.setupOS2(
            sTypoAscender=880,
            sTypoDescender=-120,
            usWinAscent=1160,
            usWinDescent=288,
            usWeightClass=700 if w == "Bold" else 400,
        )
        fb.setupPost()
        fb.save(tmp / (w + ".ttf"))


prepare()
for name, font in [("r", "Regular"), ("b", "Bold"), ("ib", "Bold")]:
    registerFont(PDFfont(name, str(tmp / (font + ".ttf"))))


# Fit lines at word boundaries. Reject overlong copy instead of truncating a fact.
def lines(text, face, size, width, maximum):
    words = text.split()
    for pct in range(100, 83, -2):
        pt = size * pct / 100

        @lru_cache(None)
        def fit(pos, count):
            if pos == len(words):
                return 0, []
            if count == 0:
                return float("inf"), []
            result = float("inf"), []
            for end in range(pos + 1, len(words) + 1):
                line = " ".join(words[pos:end])
                used = stringWidth(line, face, pt)
                if used > width:
                    break
                rest, tail = fit(end, count - 1)
                score = rest + (width - used) ** 2
                if score < result[0]:
                    result = score, [line] + tail
            return result

        _, parts = fit(0, maximum)
        if parts:
            return pt, parts
    raise ValueError("Shorten this text for the page: " + text)


def byline(item):
    return (
        item["country"]
        + " · "
        + item["source"]
        + "   "
        + item["published"][5:].replace("-", ".")
        + (" 갱신" if item.get("updated") else "")
    )


navy = "#102B46"
navy2 = "#163550"
ink = "#183249"
muted = "#49647B"
rule = "#CFDDE6"
paper = "#FFFFFF"
warm = "#FFD33E"
blue = "#115EAE"
faint = "#E8F3FD"
teal = "#09675F"
rust = "#8B471E"
c = None


def init(filename, size):
    global c, W, H
    W, H = size
    c = canvas.Canvas(str(filename), pagesize=size, pageCompression=1, invariant=1)
    c.setTitle("시니어라이프 비즈니스 체크 | " + stamp + " | 최학희의 시니어트렌드")
    c.setAuthor("최학희 · 시니어라이프비즈니스")
    c.setSubject("글로벌 트렌드 4건 · 비즈니스 트렌드 3건 · 라이프스타일 3건")
    c.setCreator("시니어라이프비즈니스")
    c.setLineJoin(1)
    c.setLineCap(1)


def box(x, y, w, h, col, rad=0):
    c.setFillColor(HexColor(col))
    if rad:
        c.roundRect(x, H - y - h, w, h, rad, fill=1, stroke=0)
    else:
        c.rect(x, H - y - h, w, h, fill=1, stroke=0)


def ln(x1, y1, x2, y2, col, width=0.5):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(width)
    c.line(x1, H - y1, x2, H - y2)


def arr(x, y, col, s=4.8, sw=0.95):
    ln(x, y, x + s, y - s, col, sw)
    ln(x + s * 0.16, y - s, x + s, y - s, col, sw)
    ln(x + s, y - s * 0.17, x + s, y - s, col, sw)


def tx(x, y, msg, s=11, f="r", cl=ink, align="l", gap=0.0, cap=None, sc=100):
    width = (stringWidth(msg, f, s) + (len(msg) - 1) * gap) * sc / 100
    if cap and width > cap:
        newsc = sc * cap / width
        if newsc < 80:
            raise ValueError("Shorten label: " + msg)
        sc = newsc
        width = cap
    if align == "c":
        x -= width / 2
    elif align == "r":
        x -= width
    c.setFillColor(HexColor(cl))
    o = c.beginText(x, H - y)
    o.setFont(f, s)
    o.setHorizScale(sc)
    o.setCharSpace(gap)
    o.textOut(msg)
    c.drawText(o)
    return width


def a(x, y, w, h, url):
    c.linkURL(url, (x, H - y - h, x + w, H - y), relative=0, thickness=0)


def qr(x, y, w):
    cd = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=9, border=4
    )
    cd.add_data(home)
    cd.make(fit=True)
    m = cd.get_matrix()
    box(x, y, w, w, paper)
    u = w / len(m)
    c.setFillColor(HexColor("#071D30"))
    cp = c.beginPath()
    for i, row in enumerate(m):
        j = 0
        while j < len(row):
            if not row[j]:
                j += 1
                continue
            k = j + 1
            while k < len(row) and row[k]:
                k += 1
            cp.rect(x + j * u, H - y - (i + 1) * u, (k - j) * u + 0.015, u + 0.02)
            j = k
    c.drawPath(cp, fill=1, stroke=0)


def cover(x, y, h):
    w = cover_art.width / cover_art.height * h
    c.drawImage(ImageReader(cover_art), x, H - y - h, w, h, mask="auto")
    return w


def signature(x, y, s=1):
    # Series signature
    box(x, y, 13.4 * s, 13.4 * s, navy, 2 * s)
    ln(x + 3.2 * s, y + 6.6 * s, x + 5.7 * s, y + 9.1 * s, warm, 1.7 * s)
    ln(x + 5.7 * s, y + 9.1 * s, x + 10.4 * s, y + 3.9 * s, warm, 1.7 * s)
    tx(
        x + 19 * s,
        y + 11.1 * s,
        "최학희의 시니어트렌드",
        11.5 * s,
        "b",
        navy,
        gap=-0.18 * s,
    )


def sheet():
    name = tmp / "brief.pdf"
    init(name, A4)
    m = 23.5
    rt = W - m
    w = W - m * 2
    signature(m, 18)
    tx(rt, 29.4, stamp, 11.7, "b", navy, "r")
    tx(m - 1, 60.5, "시니어라이프 비즈니스 체크", 25.4, "b", navy, gap=-0.85)
    tx(rt, 59.7, "DAILY BRIEF    /    NO. " + serial, 9.1, "ib", blue, "r", gap=0.35)
    box(m, 73, w, 48, "#FFF7DD")
    box(m, 73, 3.5, 48, warm)
    tx(m + 13, 93, "오늘의 질문", 10.4, "b", "#7B5010", gap=-0.2)
    tx(m + 78, 93, issue["question"], 15, "b", navy, gap=-0.35, cap=451)
    tx(m + 78, 110.7, issue["lede"], 10.9, "r", ink, gap=-0.15, cap=451)
    start = 131
    rh = 53.4
    bh = 21.6
    xh = m + 33
    xb = m + 181
    btn = rt - 69.5
    sections = [
        (0, 4, "글로벌 트렌드", navy, blue),
        (4, 7, "비즈니스 트렌드", "#11516A", "#105E7B"),
        (7, 10, "라이프스타일", "#14645E", teal),
    ]
    for ss, (lo, hi, title, bg, ac) in enumerate(sections):
        box(m, start, w, bh, bg)
        tx(m + 9, start + 14.9, title, 11.25, "b", paper, gap=-0.17)
        tx(xb, start + 14.4, "주요 내용", 9.8, "b", paper, gap=-0.15)
        tx(btn + 32, start + 14.4, "원문", 9.8, "b", paper, "c")
        start += bh
        for j in range(lo, hi):
            item = items[j]
            title_pt, heads = lines(
                item.get("short", item["title"]), "b", 11.8, xb - xh - 7, 2
            )
            body_pt, body = lines(
                item.get("abstract", item["summary"]), "r", 10.85, btn - xb - 6, 3
            )
            if (j - lo) % 2:
                box(m, start, w, rh, "#F5F8FB")
            tx(m + 15, start + 30.8, f"{j+1:02}", 12, "ib", ac, "c", gap=-0.22)
            for i, h in enumerate(heads):
                tx(
                    xh,
                    start + 15.8 + 14.0 * i,
                    h,
                    title_pt,
                    "b",
                    navy,
                    gap=-0.3,
                    cap=xb - xh - 7,
                )
            tx(
                xh,
                start + 44.25,
                byline(item),
                8.65,
                "r",
                muted,
                gap=-0.12,
                cap=xb - xh - 6,
            )
            for i, b in enumerate(body):
                tx(
                    xb,
                    start + 15.95 + 14.5 * i,
                    b,
                    body_pt,
                    "r",
                    ink,
                    gap=-0.17,
                    cap=btn - xb - 6,
                )
            box(btn, start + 15.2, 64, 23.3, faint if ss != 2 else "#E0F1ED", 4.4)
            tx(btn + 28, start + 30.4, "자세히 보기", 9.55, "b", ac, "c", gap=-0.21)
            arr(btn + 52, start + 29.3, ac, 4.75, 1.0)
            a(m + 1, start + 0.7, w - 2, rh - 1.4, item["url"])
            start += rh
            ln(
                m,
                start,
                rt,
                start,
                rule if j + 1 != hi else bg,
                0.55 if j + 1 != hi else 0.78,
            )
        start += 6.0
    ft = start + 5.5
    if ft + 72 > H:
        raise ValueError("Footer overflow")
    cw = cover(m - 1.8, ft + 2.2, 66)
    tx(
        m + 60,
        ft + 22.8,
        "시니어트렌드를 읽어주는 사람, 최학희",
        12.65,
        "b",
        navy,
        gap=-0.31,
    )
    tx(m + 60, ft + 41.0, "『시니어 트렌드 2027』 저자", 10.5, "r", muted, gap=-0.16)
    tx(m + 60, ft + 57.1, "시니어라이프비즈니스 대표", 10.2, "r", muted, gap=-0.16)
    a(m - 2, ft + 1, cw + 3, 67, book)
    q = 72
    ln(rt - 258, ft + 8, rt - 258, ft + 61, rule, 0.8)
    tx(rt - q - 4, ft + 18.6, "최학희 공식 홈페이지", 12.2, "b", blue, "r", gap=-0.18)
    L = tx(
        rt - q - 4,
        ft + 35.1,
        "seniorlifebusiness.vercel.app",
        10.3,
        "ib",
        blue,
        "r",
        gap=-0.15,
    )
    ln(rt - q - 4 - L, ft + 38, rt - q - 4, ft + 38, blue, 0.56)
    qr(rt - q + 3, ft - 1.4, q)
    a(rt - 252, ft - 1, 176, 43, home)
    a(rt - q + 2, ft - 1, q + 1, 72, home)
    tx(rt - q - 4, ft + 56, "데일리 최신호와 지난 호 보기  →", 10.3, "b", teal, "r")
    a(rt - 252, ft + 43, 176, 22, latest)
    c.showPage()
    c.save()
    return name


def row(y, n, tag, co, src, title, lines, textsize):
    tx(m, y + 17, n, 13.2, "ib", co)
    ln(m + 26, y + 7, m + 26, y + 17, co, 1)
    tx(m + 36, y + 17, tag, 12.75, "b", co, gap=-0.18)
    tx(rt, y + 17, src, 11.25, "r", muted, "r", gap=-0.12, cap=360)
    tx(m - 1, y + 49, title, 20.3, "b", navy, gap=-0.42, cap=540)
    for i, b in enumerate(lines):
        tx(m, y + 75 + 21.3 * i, b, textsize, "r", ink, gap=-0.28, cap=538)


def card():
    init(tmp / "social.pdf", (600, 750))
    signature(m, 22.5, 1.2)
    tx(rt, 35.3, stamp, 12.8, "b", navy, "r")
    tx(m - 1, 78.3, "시니어라이프 비즈니스 체크", 28.2, "b", navy, gap=-0.8)
    tx(rt, 77.6, "NO. " + serial, 11.2, "ib", blue, "r", gap=0.25)
    box(m, 98, w, 132, navy)
    box(m, 98, 5, 132, warm)
    tx(m + 20, 125, "오늘의 질문", 12.5, "b", warm)
    pt, headline = lines(issue["question"], "b", 26, 505, 2)
    for j, part in enumerate(headline):
        y = 184 + (j - (len(headline) - 1) / 2) * 35
        length = tx(m + 20, y, part, pt, "b", paper, gap=-0.52)
    ln(m + 21, y + 8, m + 19 + length, y + 8, warm, 2.1)
    for j, (n, tag, accent) in enumerate(
        zip(
            issue["highlights"],
            ["글로벌 트렌드", "비즈니스 트렌드", "라이프스타일"],
            [blue, "#105E7B", teal],
        )
    ):
        item = items[n - 1]
        pt, body = lines(item["note"], "r", 15.3, 538, 2)
        row(
            246 + j * 127,
            f"{j+1:02}",
            tag,
            accent,
            byline(item),
            item["pick"],
            body,
            pt,
        )
        if j < 2:
            ln(m, 360 + j * 127, rt, 360 + j * 127, rule, 0.8)
    ln(m, 614, rt, 614, navy, 1.3)
    cover(m - 1, 635, 89)
    tx(m + 73, 653, "시니어트렌드를 읽어주는 사람, 최학희", 15.1, "b", navy, gap=-0.3)
    tx(
        m + 73,
        675,
        "『시니어 트렌드 2027』 저자  ·  시니어라이프비즈니스 대표",
        11.55,
        "r",
        muted,
        gap=-0.18,
    )
    tx(m + 73, 701, "오늘의 10건과 원문은 공식 홈페이지에서", 13.6, "b", teal, gap=-0.2)
    tx(m + 73, 722, "seniorlifebusiness.vercel.app", 12.6, "ib", blue, gap=-0.13)
    qr(rt - 99, 626, 106)
    c.showPage()
    c.save()


m = 30
rt = 570
w = 540
sheet()
card()
with fitz.open(tmp / "brief.pdf") as pdf:
    if len(pdf) != 1 or [x.get("uri") for x in pdf[0].get_links()] != [
        i["url"] for i in items
    ] + [book, home, home, latest]:
        raise ValueError("Check PDF links and length")
    proof = pdf[0].get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes("png")
with fitz.open(tmp / "social.pdf") as card_doc:
    png = card_doc[0].get_pixmap(matrix=fitz.Matrix(3.6, 3.6)).tobytes("png")
for img in [proof, png]:
    if home not in [
        code.text for code in zxingcpp.read_barcodes(Image.open(BytesIO(img)))
    ]:
        raise ValueError("Homepage QR verification failed")
source.with_name("brief.pdf").write_bytes((tmp / "brief.pdf").read_bytes())
source.with_name("summary.png").write_bytes(png)
print("Checked 1 page, 10 original sources, book, home, daily links, both QR codes.")
work.cleanup()
