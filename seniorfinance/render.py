#!/usr/bin/env python3
"""Render one senior finance issue. Usage: python render.py YYYYMMDD.json YYYYMMDD.pdf
Requires reportlab, fonttools, qrcode, pypdf and the system Noto Sans CJK TTCs.
The Korean face is subset and converted to TrueType in memory for portable PDFs.
"""
import argparse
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

NAVY, TEAL, COPPER = '#102F50', '#125894', '#A64C26'
INK, GRAY, RULE, MINT = '#223B47', '#506573', '#C6D7D7', '#EDF4FB'
W, H = A4
LEFT, RIGHT = 25, W - 25
NAME = '시니어 금융 데일리 브리핑'
BY = '최학희 · 시니어라이프비즈니스'
BASE = 'https://seniorlifebusiness.vercel.app/seniorfinance.html'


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


def render(issue):
    date = dt.date.fromisoformat(issue['date'])
    page = BASE + '?date=' + date.strftime('%Y%m%d')
    items = issue['items']
    if not 4 <= len(items) <= 10:
        raise ValueError('기사 4~10건을 입력해 주세요.')
    links = [item['url'] for item in items]
    if len(set(links)) != len(links):
        raise ValueError('중복 원문 URL을 확인해 주세요.')
    for item in items:
        url = urlsplit(item['url'])
        if url.scheme not in ('https', 'http') or not url.hostname:
            raise ValueError('유효한 원문 URL을 입력해 주세요.')
        if dt.date.fromisoformat(item['date']) > date:
            raise ValueError('기사일이 발행일 이후입니다.')
        for key in ['title','source','country','brief','check','action','fact','category']:
            if not item[key].strip():
                raise ValueError('누락 항목 '+key)
        if not item['topics'] or not set(item['topics']) <= {'연금','주거·생활비','세금·신탁','소비자 보호','해외 사례'}:
            raise ValueError('금융 주제를 확인해 주세요.')
    if not all(i.get('status') for i in items[:3]):
        raise ValueError('핵심 3건의 현황을 입력해 주세요.')
    # Gather the exact characters used by both weights before drawing.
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
                box(x, y+2.7, length, 0.48, '#78A6CD')
                pdf.linkURL(link, (x-3, H-y-5, x+length+2, H-y+size+5),
                            relative=0, thickness=0)
            return length

        def tick(x, y):
            pdf.setStrokeColor(HexColor(TEAL))
            pdf.setLineWidth(1.22)
            pdf.setLineCap(1)
            pdf.line(x, H-y+3.1, x+2.05, H-y+0.8)
            pdf.line(x+2.05, H-y+0.8, x+7.05, H-y+6.6)

        def qr(x, y, size):
            qr_code = qrcode.QRCode(border=4, error_correction=qrcode.constants.ERROR_CORRECT_M)
            qr_code.add_data(page)
            qr_code.make(fit=True)
            matrix = qr_code.get_matrix()
            step = size/len(matrix)
            for r, row in enumerate(matrix):
                bits = ''.join(map(str, map(int, row)))
                for run in re.finditer('1+', bits):
                    box(x+step*run.start(), y+step*r, step*len(run[0]), step+.02, NAVY)
            pdf.linkURL(page,(x,H-y-size,x+size,H-y),relative=0,thickness=0)

        # Masthead and the question for the morning meeting.
        box(LEFT, 19, 24, 3, COPPER)
        label(LEFT, 36, BY, 10, TEAL, True)
        label(LEFT-1, 66, NAME, 24, NAVY, True)
        wd = '월화수목금토일'[date.weekday()]
        label(RIGHT-60, 36, f'{date.year}. {date.month:02d}. {date.day:02d}. {wd}요일',
              11.2, NAVY, True, right=True)
        label(RIGHT-60, 61, '웹에서 전체 보기', 9.3, TEAL, True, right=True)
        if draw:
            qr(RIGHT-55, 13, 60)
        box(LEFT, 80, RIGHT-LEFT, 37, NAVY)
        label(LEFT+12, 102.1, '오늘의 질문', 10, '#B0DCFF', True)
        box(LEFT+76, 92, .6, 13, '#72A3AD')
        label(LEFT+88, 103.2, issue['question'], 13.1, '#FFFFFF', True,
              RIGHT-LEFT-99, minimum=10)

        def section(y, title, note):
            label(LEFT, y, title, 13.3, NAVY, True)
            label(RIGHT-2, y-1, note, 8.8, GRAY, right=True)
            box(LEFT, y+7, RIGHT-LEFT, 1.1, TEAL)

        section(140, '오늘의 핵심 TOP 3', '출처를 누르면 원문이 열립니다.')
        mark_x, text_x, edge = LEFT + 8, LEFT + 38, RIGHT - 9
        for index, item in enumerate(items):
            top = index < 3
            if index == 3:
                section(370, '이어서 볼 주요 기사', '연금 · 주거와 생활비 · 세금과 신탁 · 소비자 보호')
            height = 66 if top else min(85, 419/(len(items)-3))
            y = 148+66*index if top else 378+height*(index-3)
            if top:
                box(LEFT, y, RIGHT-LEFT, height, MINT)
            box(LEFT, y+height-.6, RIGHT-LEFT, .6, RULE)
            mid = y + height/2
            row_top, row_bot = mid-(13.5 if top else 12.2), mid+(19 if top else 18.5)
            label(mark_x, row_top+.2, f'{index+1:02d}', 13.8 if top else 11.7,
                  COPPER if top else TEAL, True)
            published = dt.date.fromisoformat(item['date'])
            source = f"{item['country']} · {item['source']}  {'확인 ' if item.get('dateType')=='확인' else ''}{published:%m.%d}"
            source_width = label(edge, row_top-1, source, 8.9, TEAL, False, 170,
                                 right=True, minimum=7.8, link=item['url'])
            label(text_x, row_top, item['title'], 12.3 if top else 11.5, NAVY, True,
                  edge-source_width-text_x-10, minimum=9.7)
            label(text_x, mid+3.4, item['brief'], 10.6, INK, False, edge-text_x, minimum=9.3)
            group_width = label(edge, row_bot, item['category'], 8.5, GRAY, False, 138, right=True)
            tick(text_x+1, row_bot)
            label(text_x+13, row_bot, item['check'], 10, TEAL, True,
                  edge-group_width-text_x-23, minimum=8.5)

        box(LEFT, 805, RIGHT-LEFT, .8, NAVY)
        tick(LEFT, 821)
        label(LEFT+13, 821, '확인할 일', 8.8, TEAL, True)
        label(LEFT+72, 821, '일반 정보 제공용입니다. 금융상품의 가입 조건과 세금은 개인별로 해당 기관에 확인해 주세요.', 8.6, GRAY)
        label(RIGHT, 821, '1 / 1', 9, NAVY, True, right=True)
        pdf.showPage()
        pdf.save()
    data = stream.getvalue()
    saved = PdfReader(io.BytesIO(data))
    if len(saved.pages) != 1:
        raise RuntimeError('한 장으로 출력되지 않았습니다.')
    uris = [a.get_object()['/A']['/URI'] for a in saved.pages[0]['/Annots']]
    if sorted(uris) != sorted(links + [page]):
        raise RuntimeError('원문 링크를 다시 확인해 주세요.')
    return data


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=NAME)
    ap.add_argument('input', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    issue = json.loads(args.input.read_text(encoding='utf-8'))
    data = render(issue)
    args.output.write_bytes(data)
    print(f'{args.output} · {len(data):,} bytes · A4 1장 · 원문 {len(issue["items"])}건')
