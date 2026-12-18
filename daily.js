/* The edition, sources and downloads are already present in the HTML. */
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const page = $('main.dt');
  if (!page) return;

  const rows = all('.dt-row[data-area]');
  const filters = all('.dt-filter [data-choice]');
  function filter(area) {
    filters.forEach(b => b.setAttribute('aria-pressed', b.dataset.choice === area));
    rows.forEach(row => { row.hidden = area !== 'all' && row.dataset.area !== area; });
    $('#filter-result').textContent = '기사 ' + rows.filter(row => !row.hidden).length + '건을 표시합니다.';
  }
  filters.forEach(b => b.addEventListener('click', () => filter(b.dataset.choice)));
  $('.dt-filter').hidden = false;
  function reveal(hash) {
    const target = rows.find(row => '#' + row.id === hash);
    if (target && target.hidden) {
      filter('all');
      target.scrollIntoView();
    }
  }
  all('.dt-pick').forEach(link => link.addEventListener('click', () => reveal(link.hash)));
  window.addEventListener('hashchange', () => reveal(location.hash));
  window.addEventListener('pageshow', () => reveal(location.hash));

  const size = $('.dt-size');
  function resize(large) {
    page.classList.toggle('large', large);
    size.setAttribute('aria-pressed', large);
    size.textContent = large ? '기본 크기' : '글자 크게';
  }
  try { resize(localStorage.getItem('slb_daily_large') === '1'); } catch { resize(false); }
  size.addEventListener('click', () => {
    const large = !page.classList.contains('large');
    resize(large);
    try { localStorage.setItem('slb_daily_large', large ? '1' : '0'); } catch { /* private browsing */ }
  });
  size.hidden = false;

  const menu = $('details.mobile-menu');
  if (menu) {
    document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
    menu.addEventListener('keydown', e => {
      if (e.key === 'Escape') { menu.open = false; menu.querySelector('summary').focus(); }
    });
  }

  const { url, latest } = page.dataset;
  const title = $('#question').textContent.trim();
  const poster = $('#poster'), sheet = $('#share-sheet'), input = sheet.querySelector('input');
  const native = $('[data-native]'), note = $('#copy-note'), notice = $('#notice');
  const modern = typeof sheet.showModal === 'function';
  let timer;
  function notify(text) {
    clearTimeout(timer);
    notice.textContent = text;
    timer = setTimeout(() => { notice.textContent = ''; }, 3200);
  }
  function openSheet(link) {
    if (!modern) {
      window.prompt('아래 주소를 복사해 주세요.', link);
      return;
    }
    input.value = link;
    $('#share-title').textContent = link === latest ? '최신호 주소' : '이 호 공유하기';
    sheet.querySelector('p').textContent = link === latest ? '매일 가장 최근에 발행된 호가 열립니다.' : title;
    note.textContent = '';
    if (!sheet.open) sheet.showModal();
  }
  async function copy(link) {
    try {
      await navigator.clipboard.writeText(link);
      if (sheet.open) note.textContent = '주소를 복사했습니다.';
      else notify('최신호 주소를 복사했습니다.');
    } catch {
      openSheet(link);
      if (!modern) return;
      input.focus();
      input.select();
      input.setSelectionRange(0, input.value.length);
      note.textContent = '선택한 주소를 직접 복사해 주세요.';
    }
  }
  if (modern) {
    for (const modal of [poster, sheet]) {
      modal.addEventListener('click', e => {
        if (e.target !== modal) return;
        const r = modal.getBoundingClientRect();
        if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) modal.close();
      });
    }
    all('.zoom').forEach(link => link.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      poster.showModal();
    }));
  }
  all('[data-share]').forEach(b => {
    b.hidden = false;
    b.addEventListener('click', () => openSheet(url));
  });
  all('[data-copy]').forEach(b => {
    b.hidden = false;
    b.addEventListener('click', () => copy(b.dataset.copy === 'latest' ? latest : input.value));
  });
  input.addEventListener('click', () => input.select());
  if (typeof navigator.share === 'function') {
    native.hidden = false;
    native.addEventListener('click', async () => {
      try {
        await navigator.share({title: input.value === latest ? '최학희의 Daily Trend Research' : title, url: input.value});
        sheet.close();
      } catch (e) {
        if (e.name !== 'AbortError') note.textContent = '주소를 복사해 공유해 주세요.';
      }
    });
  }

  function compact(value) {
    return value.normalize('NFC').toLowerCase().replace(/(\d)[년월일]/g, '$1').replace(/[\s./-]/g, '');
  }
  function buildArchive(data) {
    const entries = data.filter(x => x && /^\d{4}-\d{2}-\d{2}$/.test(x.date)
      && /^\d+$/.test(x.number) && typeof x.question === 'string');
    if (!entries.length || !entries.some(x => x.date === page.dataset.edition)) return;
    const search = $('#search'), results = $('#results'), more = $('#more');
    const batch = 5;
    let limit = batch;
    const indexed = entries.map(x => ({ ...x, key: compact([x.date, x.question, x.terms, '제' + x.number + '호'].join(' ')) }));
    function draw() {
      const tokens = search.value.trim().split(/\s+/).map(compact);
      const found = indexed.filter(x => tokens.every(token => x.key.includes(token)));
      const nodes = document.createDocumentFragment();
      for (const x of found.slice(0, limit)) {
        const a = document.createElement('a'), time = document.createElement('time');
        const label = document.createElement('b'), num = document.createElement('span');
        a.href = 'daily-' + x.date.replaceAll('-', '') + '.html';
        time.dateTime = x.date;
        time.textContent = x.date.replaceAll('-', '. ');
        label.textContent = x.question;
        num.textContent = '제' + x.number + '호  ›';
        a.append(time, label, num);
        nodes.append(a);
      }
      if (!found.length) nodes.append('검색 결과가 없습니다. 날짜나 다른 키워드로 찾아보세요.');
      results.replaceChildren(nodes);
      more.hidden = found.length <= limit;
      $('#search-count').textContent = '발행호 ' + found.length + '건 중 ' + Math.min(limit, found.length) + '건 표시';
    }
    search.addEventListener('input', () => { limit = batch; draw(); });
    more.addEventListener('click', () => {
      const start = limit;
      limit += batch;
      draw();
      results.children[start]?.focus();
    });
    draw();
    $('#archive-search').hidden = false;
  }
  fetch('daily/archive.json', { cache: 'no-cache' })
    .then(res => res.ok ? res.json() : [])
    .then(buildArchive)
    .catch(() => { /* Keep the server-rendered link for this edition. */ });
})();
