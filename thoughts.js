/* Enhance the server-rendered essay. Text, artwork links and original source work without JavaScript. */
(async () => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  let feature = $('#thoughts');
  const home = $('.slb-home-thoughts .th-home');
  if (!feature && !home) return;

  // A newly approved article might be published by another editor before the
  // static views are rebuilt. Use the same public editorial indexes, never
  // the news/research suggestions, to reconcile the two entry points.
  const compare = (a, b) => b.date.localeCompare(a.date) ||
    Number(/^\d+$/.test(String(b.id))) - Number(/^\d+$/.test(String(a.id))) ||
    (Number(b.id) - Number(a.id) || String(b.id).localeCompare(String(a.id)));
  async function readIndex(path) {
    try {
      const response = await fetch(path, {cache:'no-cache'});
      const items = response.ok ? await response.json() : null;
      return Array.isArray(items) ? items : null;
    } catch { return null; }
  }
  const indices = await Promise.all([
    readIndex('thoughts/archive.json'), readIndex('thoughts/originals.json')
  ]);
  const approved = indices.every(Array.isArray) ? [...indices[0], ...indices[1]].filter(item =>
    item && /^\d{4}-\d{2}-\d{2}$/.test(item.date) &&
    typeof item.title === 'string' && typeof item.summaryTitle === 'string' &&
    (typeof item.id === 'number' && Number.isInteger(item.id) && item.id > 0 ||
      typeof item.id === 'string' && /^[a-z][a-z0-9-]*-\d{8}$/.test(item.id) &&
      item.source === 'original' && item.id.endsWith(item.date.replace(/-/g, '')))
  ).sort(compare) : [];
  const latest = approved[0];
  const newerThan = (candidate, id, date) => candidate && candidate.date >= (date || '') &&
    String(candidate.id) !== String(id) && (!date || compare(candidate, {id, date}) < 0);
  if (home) {
    const time = home.querySelector('time'), title = home.querySelector('strong');
    const lede = home.querySelector('.th-home-lede'), image = home.querySelector('img');
    const id = home.getAttribute('href')?.match(/thought-([^/]+)\.html$/)?.[1] ||
      image?.getAttribute('src')?.match(/thoughts\/([^/]+)\/cover\.webp$/)?.[1];
    if (time && title && lede && image && newerThan(latest, id, time.dateTime)) {
      // The original approved page must exist before presenting a new link.
      try {
        const response = await fetch('thought-' + latest.id + '.html', {cache:'no-cache'});
        const doc = response.ok ? new DOMParser().parseFromString(await response.text(), 'text/html') : null;
        if (doc?.querySelector('#thoughts')?.dataset.id === String(latest.id)) {
          home.href = 'thought-' + latest.id + '.html';
          time.dateTime = latest.date;
          time.textContent = latest.date.replace(/-/g, '. ');
          title.textContent = latest.title;
          lede.textContent = latest.summaryTitle;
          image.src = 'thoughts/' + latest.id + '/cover.webp';
        }
      } catch { /* Keep the working static card. */ }
    }
    if (!feature) return;
  }

  const rolling = !document.body.classList.contains('th-page') && /(?:^|\/)daily\.html$/.test(location.pathname);
  if (rolling && newerThan(latest, feature.dataset.id, feature.querySelector('.th-meta time')?.dateTime)) {
    try {
      const response = await fetch('thought-' + latest.id + '.html', {cache:'no-cache'});
      const doc = response.ok ? new DOMParser().parseFromString(await response.text(), 'text/html') : null;
      const next = doc?.querySelector('#thoughts');
      if (next?.dataset.id === String(latest.id) && next.querySelector('.th-title') &&
          next.querySelector('.th-actions') && next.querySelector('#th-archive')) {
        // Adapt the published full article to a research feature, retaining its
        // original media, source links, and share dialog.
        const title = next.querySelector('.th-title');
        const h3 = doc.createElement('h3'), link = doc.createElement('a');
        h3.className = 'th-title'; link.href = 'thought-' + latest.id + '.html';
        link.textContent = latest.title; h3.append(link); title.replaceWith(h3);
        const heading = next.querySelector('#th-heading');
        if (heading?.tagName !== 'H2') {
          const h2 = doc.createElement('h2'); h2.id = 'th-heading';
          h2.append(...heading.childNodes); heading.replaceWith(h2);
        }
        next.querySelector('.th-original-channel, .th-channel')?.remove();
        const full = doc.createElement('a');
        full.className = 'th-permalink'; full.href = 'thought-' + latest.id + '.html';
        full.textContent = '단상 전문 페이지';
        next.querySelector('.th-actions').prepend(full);
        next.querySelector('#th-archive-title').textContent = '전체 단상';
        if (next.querySelector('.th-essay .th-text')?.children.length > 1) {
          const text = next.querySelector('.th-essay .th-text');
          const detail = doc.createElement('details'), summary = doc.createElement('summary');
          const rest = doc.createElement('div');
          detail.className = 'th-full'; summary.textContent = '단상 전문 펼쳐보기';
          rest.className = 'th-text';
          while (text.children.length > 1) rest.append(text.children[1]);
          text.classList.add('th-preview');
          detail.append(summary, rest); text.after(detail);
          const signature = next.querySelector('.th-essay .th-by');
          if (signature) detail.append(signature);
        }
        const replacement = document.importNode(next, true);
        feature.replaceWith(replacement);
        feature = replacement;
      }
    } catch { /* Keep the working static feature and archive. */ }
  }

  function setupDialog(dialog) {
    if (!dialog || typeof dialog.showModal !== 'function') return null;
    let opener;
    dialog.querySelectorAll('[data-th-close]').forEach(b => {
      b.addEventListener('click', () => dialog.close());
    });
    dialog.addEventListener('close', () => {
      if (opener?.isConnected) opener.focus({preventScroll: true});
    });
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const r = dialog.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right ||
          event.clientY < r.top || event.clientY > r.bottom) dialog.close();
    });
    return trigger => {
      opener = trigger;
      dialog.showModal();
    };
  }

  const viewer = $('#th-view'), showArt = setupDialog(viewer);
  if (showArt) {
    const image = viewer.querySelector('img'), heading = viewer.querySelector('h2');
    const original = viewer.querySelector('[data-th-original]');
    const download = viewer.querySelector('[data-th-download]');
    const zoom = viewer.querySelector('[data-th-zoom]');
    function setZoom(on) {
      viewer.classList.toggle('is-zoomed', on);
      zoom.setAttribute('aria-pressed', String(on));
      zoom.textContent = on ? '화면에 맞춤' : '원본 크기';
      if (!on) {
        viewer.scrollTop = viewer.scrollLeft = 0;
        image.parentElement.scrollTop = image.parentElement.scrollLeft = 0;
      }
    }
    const toggle = () => setZoom(!viewer.classList.contains('is-zoomed'));
    zoom.addEventListener('click', toggle);
    image.addEventListener('click', toggle);
    feature.querySelectorAll('a.th-art[href]').forEach(link => {
      link.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.defaultPrevented) return;
        event.preventDefault();
        heading.textContent = link.dataset.label;
        image.alt = link.querySelector('img').alt;
        image.src = original.href = download.href = link.href;
        original.target = '_blank';
        original.rel = 'noopener noreferrer';
        const filename = new URL(link.href).pathname.split('/').pop();
        download.download = '최학희의_단상_' + feature.dataset.id + '_' + filename;
        setZoom(false);
        showArt(link);
      });
    });
  }

  const sheet = $('#th-share'), showShare = setupDialog(sheet);
  const share = $('[data-th-share]');
  if (share && share.dataset.url) {
    const {url, title} = share.dataset;
    share.hidden = false;
    if (!showShare) {
      share.addEventListener('click', () => window.prompt('이 글의 주소를 복사해 주세요.', url));
    } else {
      const input = sheet.querySelector('input'), message = sheet.querySelector('[data-th-msg]');
      const native = sheet.querySelector('[data-th-native]');
      share.addEventListener('click', () => {
        input.value = url;
        message.textContent = '';
        showShare(share);
      });
      input.addEventListener('click', () => input.select());
      sheet.querySelector('[data-th-copy]').addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(url);
          message.textContent = '글 주소를 복사했습니다.';
        } catch {
          input.focus();
          input.select();
          input.setSelectionRange(0, url.length);
          message.textContent = '선택한 주소를 직접 복사해 주세요.';
        }
      });
      if (typeof navigator.share === 'function') {
        native.hidden = false;
        native.addEventListener('click', async () => {
          try {
            await navigator.share({title, url});
            sheet.close();
          } catch (error) {
            if (error.name !== 'AbortError') message.textContent = '주소를 복사해 공유해 주세요.';
          }
        });
      }
    }
  }

  const archive = $('#th-archive');
  if (!archive) return;
  function compact(value) {
    return value.normalize('NFC').toLowerCase().replace(/(\d)[년월일]/g, '$1').replace(/[\s./-]+/g, '');
  }
  // Brunch posts, in-house research and standalone originals share a reading list.
  function bindArchive([essays, research, originals, sns]) {
    const seen = new Set([feature.dataset.id]), others = [];
    const dated = $('.dt-top .dt-latest') && $('main[data-edition]');
    for (const item of [...research, ...sns, ...originals, ...essays]) {
      if (!item || seen.has(String(item.id)) || (dated && item.date > dated.dataset.edition) ||
          !/^\d{4}-\d{2}-\d{2}$/.test(item.date) || typeof item.title !== 'string' ||
          typeof item.summaryTitle !== 'string') continue;
      const slug = /^([a-z][a-z0-9-]*)-(\d{8})$/.exec(item.id);
      if (slug ? slug[2] !== item.date.replace(/-/g, '') : !/^[1-9]\d*$/.test(String(item.id))) continue;
      const original = item.source === 'original', social = item.source === 'sns';
      if ((original || social) && !slug) continue;
      const report = Boolean(slug && !original && !social);
      seen.add(String(item.id));
      const tags = Array.isArray(item.tags) ? item.tags : [];
      const thumbnail = report ? slug[2] + '-' + slug[1] + '/share.jpg' : item.id + '/cover.webp';
      const kind = social ? 'SNS 단상' : report ? '한 장 리서치' : '';
      others.push({...item, thumbnail, kind, report, key: compact([item.title, item.summaryTitle, item.date, kind, ...tags].join(' '))});
    }
    others.sort((a,b) => b.date.localeCompare(a.date) || Number(/^\d+$/.test(String(b.id))) - Number(/^\d+$/.test(String(a.id))) || (Number(b.id) - Number(a.id) || String(b.id).localeCompare(String(a.id))));
    if (!others.length) return;
    const input = $('#th-query'), list = $('#th-list'), more = $('#th-more'), count = $('#th-count');
    const batch = 15;
    let limit = batch;
    const firstReport = others.findIndex(item => item.report);
    if (location.hash === '#thought-research') limit = Math.max(limit, firstReport + 1);
    function draw() {
      // Treat a spaced date as one search term so "20" cannot match the year 2026.
      const query = input.value.trim().replace(/(\d)\s*([년월./-])\s*(?=\d)/g, '$1$2');
      const tokens = query.split(/\s+/).map(compact);
      const hits = others.filter(item => tokens.every(term => item.key.includes(term)));
      const fragment = document.createDocumentFragment();
      for (const item of hits.slice(0, limit)) {
        const a = document.createElement('a'), thumb = document.createElement('img');
        const info = document.createElement('div'), time = document.createElement('time');
        const title = document.createElement('b'), summary = document.createElement('span');
        a.href = 'thought-' + item.id + '.html';
        thumb.loading = 'lazy';
        thumb.alt = '';
        thumb.src = 'thoughts/' + item.thumbnail;
        time.dateTime = item.date;
        time.textContent = item.date.replace(/-/g, '. ');
        title.textContent = item.title;
        summary.textContent = item.summaryTitle;
        info.append(time);
        if (item.kind) {
          const kind = document.createElement('small');
          kind.textContent = item.kind;
          info.append(kind);
          if (item.report) a.className = 'th-research';
          if (item === others[firstReport]) a.id = 'thought-research';
        }
        info.append(title, summary);
        const frame = document.createElement('div');
        frame.className = 'th-thumb';
        frame.append(thumb);
        a.append(frame, info);
        fragment.append(a);
      }
      if (!hits.length) fragment.append('검색 결과가 없습니다. 다른 단어나 날짜를 입력해 보세요.');
      list.replaceChildren(fragment);
      more.hidden = hits.length <= limit;
      count.textContent = '단상 ' + hits.length + '편 중 ' + Math.min(limit, hits.length) + '편 표시';
    }
    input.addEventListener('input', () => { limit = batch; draw(); });
    more.addEventListener('click', () => {
      const start = limit;
      limit += batch;
      draw();
      list.children[start]?.focus();
    });
    draw();
    archive.hidden = false;
    if (location.hash === '#thought-research') $('#thought-research')?.scrollIntoView();
  }
  const [research, sns] = await Promise.all([
    readIndex('thoughts/research.json'), readIndex('thoughts/sns.json')
  ]);
  bindArchive([indices[0] || [], research || [], indices[1] || [], sns || []]);
})();
