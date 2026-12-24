// Add an issue with: node scripts/insnews.mjs YYYY-MM-DD idxno "기사 제목"
// With no arguments, rebuild both static lists from media-data.json.
import { readFileSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const read = file => readFileSync(file, 'utf8');
const data = JSON.parse(read('media-data.json'));
const prefix = '[최학희의 금융경제 이야기] ';
const key = 'insnews-finance';
const base = 'https://www.insnews.co.kr/news/articleView.html?idxno=';
const args = process.argv.slice(2);
if (args.length) {
  const [date, number, title] = args;
  assert(args.length === 3 && /^\d{4}-\d{2}-\d{2}$/.test(date) &&
    new Date(date).toISOString().slice(0,10) === date && /^[1-9]\d*$/.test(number) &&
    title.trim() && !title.startsWith(prefix), '발행일, 기사번호, 회차 제목을 확인하세요.');
  const url = base + number;
  assert(!data.items.some(item => item.url === url), '이미 등록된 기사입니다.');
  data.items.unshift({
    date, dateType:'발행일', publisher:'한국보험신문', title:prefix + title.trim(),
    url, kind:'기고·칼럼', detail:'기고·칼럼', topic:'금융·생활설계',
    id:'media-insnews-' + number, seriesId:key
  });
  data.items.sort((a, b) => b.date.localeCompare(a.date));
}
const issues = data.items.filter(item => item.seriesId === key).sort((a,b) => a.date.localeCompare(b.date));
assert(issues.length && new Set(issues.map(i => i.url)).size === issues.length);
const latest = issues.at(-1);
const seriesIds = new Set(issues.map(i => i.id));
data.homeFeatured = data.homeFeatured.map(id => seriesIds.has(id) ? latest.id : id);
data.period.to = [data.period.to, latest.date].sort().at(-1);
data.updatedAt = [data.updatedAt, data.period.to].sort().at(-1);
const escape = t => t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const dotted = date => date.replaceAll('-', '.');
const links = issues.map(({title, url, date, id}, index) => {
  assert(title.startsWith(prefix) && url.startsWith(base) && /^\d+$/.test(url.slice(base.length)));
  assert(/^[\w-]+$/.test(id) && /^\d{4}-\d{2}-\d{2}$/.test(date));
  return `    <li id="${id}" data-kind="기고·칼럼" data-year="${date.slice(0,4)}">
      <a href="${url}" target="_blank" rel="noopener noreferrer">
        <span class="column-number">${index+1}회</span>
        <span class="column-title">${escape(title.slice(prefix.length))}</span>
        <time datetime="${date}">${dotted(date)}</time>
        <span class="column-read">원문 보기<span class="visually-hidden"> (새 창)</span></span>
      </a>
    </li>`;
}).join('\n');
const block = `<!-- insnews:start -->
<article class="press-series" id="insnews-finance" aria-labelledby="insnews-title">
  <header class="column-heading">
    <p>한국보험신문<span>연재 칼럼</span></p>
    <h3 id="insnews-title">최학희의 <span>금융경제 이야기</span></h3>
  </header>
  <ol class="column-episodes" aria-label="회차별 원문" role="list">
${links}
  </ol>
</article>
<!-- insnews:end -->`;
function render(file) {
  const html = read(file);
  const region = /<!-- insnews:start -->[\s\S]*?<!-- insnews:end -->/g;
  assert.equal(html.match(region)?.length, 1, file);
  return html.replace(region, () => block);
}
const home = render('index.html');
let archive = render('media.html');
const years = [...new Set([...archive.matchAll(/data-year="(\d{4})"/g)].map(m => m[1]))].sort().reverse();
const total = data.items.length + data.programs.length;
assert.equal((archive.match(/data-kind="/g) || []).length, total, '목록과 자료 건수가 일치하지 않습니다.');
archive = archive
  .replace(/(<p class="press-period">)[^<]+/, (_, tag) => tag + dotted(data.period.from) + '–' + dotted(data.period.to))
  .replace(/(<p [^>]*id="press-result"[^>]*>)[^<]+/, (_, tag) => tag + '총 ' + total + '건')
  .replace(/(<select id="press-year">).*?<\/select>/, (_, tag) => tag + '<option value="all">전체 연도</option>' +
    years.map(y => `<option value="${y}">${y}년</option>`).join('') + '</select>');
const sitemap = read('sitemap.xml').replace(/(\/\/seniorlifebusiness\.vercel\.app\/(?:media\.html)?<\/loc><lastmod>)([\d-]+)/g,
  (_, tag, old) => tag + [old, data.updatedAt].sort().at(-1));
writeFileSync('media-data.json', JSON.stringify(data, null, 2) + '\n');
writeFileSync('index.html', home);
writeFileSync('media.html', archive);
writeFileSync('sitemap.xml', sitemap);
