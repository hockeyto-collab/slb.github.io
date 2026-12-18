"""Render the 1200 x 630 Daily Trend Research masthead. Needs Pillow and Noto Sans CJK."""
import argparse
from datetime import date
from itertools import combinations
import json
from math import cos, sin, pi
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont


def face(name, size, fallback, index=0):
    path = Path('/usr/share/fonts/truetype/artifacts') / name
    if not path.is_file():
        path, index = subprocess.check_output(
            ['fc-match', '-f', '%{file}|%{index}', fallback], text=True).split('|')
    return ImageFont.truetype(str(path), size * SCALE, index=int(index))


def korean(size):
    return face('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
                size, 'Noto Sans CJK KR:weight=bold', 1)


def lines(title):
    # Find balanced lines at word boundaries. Avoid breaking short Korean phrases.
    words = title.split()
    for size in range(74, 39, -2):
        font = korean(size)
        widths = [font.getlength(x) / SCALE for x in words]
        gap = font.getlength(' ') / SCALE
        for n in [1, 2, 3]:
            candidates = []
            for cuts in combinations(range(1, len(words)), n-1):
                parts = list(zip((0,)+cuts, cuts+(len(words),)))
                spans = [sum(widths[i:j])+(j-i-1)*gap for i,j in parts]
                if max(spans) > 746:
                    continue
                penalty = sum(160**2 for k in cuts if words[k] in ('수','한','것','더','할','내'))
                candidates.append((penalty + sum((w-sum(spans)/n)**2 for w in spans), parts))
            if candidates:
                return size, [' '.join(words[i:j]) for i,j in min(candidates)[1]]
    raise ValueError("Shorten the question for the share card.")


SCALE = 3
navy, ivory, gold, mint = '#102a3a', '#fffcf3', '#edc17b', '#95dacf'


def render(issue, output):
    paper = Image.new('RGB', (1200*SCALE, 630*SCALE), navy)
    p = ImageDraw.Draw(paper)

    def label(x, y, text, font, color=ivory, anchor='lm'):
        p.text((x*SCALE, y*SCALE), text, font=font, anchor=anchor, fill=color)

    def curve(points, color, thickness=1):
        p.line([(x*SCALE,y*SCALE) for x,y in points],fill=color,width=round(thickness*SCALE))

    # Engraved globe and orbital arc are decorative, with no geographical markers.
    def ellipse(a, b, shift, theta, color, stroke=1):
        def point(t):
            x, y = a*cos(t), b*sin(t) + shift
            return 1072+x*cos(theta)-y*sin(theta), 340+x*sin(theta)+y*cos(theta)
        curve([point(i*pi/180) for i in range(361)], color, stroke)
        return point

    for k in range(-5,6):
        t = k*pi/12
        ellipse(221*cos(t), 44*cos(t), 216*sin(t), -.42, '#225263')
    for k in range(6):
        ellipse(221*sin(k*pi/12), 221, 0, -.42, '#347477')
    ellipse(221, 221, 0, 0, '#66afa6', 1.6)
    ring = ellipse(310, 97, 0, -.92, '#c9a677', 1.6)
    for t in (1.92,3.7):
        x,y=ring(t)
        p.ellipse([(x-6)*SCALE,(y-6)*SCALE,(x+6)*SCALE,(y+6)*SCALE], fill=gold)
    curve([(66,42),(66,55)],gold,7)
    curve([(66,59),(66,88)],mint,7)
    label(86,63,'최학희의 시니어트렌드',korean(28))
    label(1138,63,"NO. %s    /    %s" % (issue['number'], date.fromisoformat(issue['date']).strftime('%Y. %m. %d')),
          face("inter/Inter_700Bold.ttf",23,'DejaVu Sans:weight=bold'),mint,'rm')
    curve([(62,113),(1138,113)],'#56737b')
    label(63,164,'Daily Trend Research',face("lora/Lora_400Regular_Italic.ttf",43,'Liberation Serif:style=Italic'),gold)
    size, title = lines(issue['question'])
    font = korean(size)
    for i, text in enumerate(title):
        label(59,350+(i-(len(title)-1)/2)*size*1.28,text,font)
    curve([(64,536),(126,536)], gold, 3)
    label(63,573,'글로벌 트렌드   ·   비즈니스 트렌드   ·   라이프스타일',korean(25),mint)
    paper.resize((1200,630), Image.Resampling.LANCZOS).save(output,quality=90,optimize=True,subsampling=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('issue', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    render(json.loads(args.issue.read_text(encoding='utf-8')),args.out or args.issue.with_name('share.jpg'))
