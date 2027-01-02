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
    if (!feature && !$('#rd-previous')) return;
  }

  const rolling = !document.body.classList.contains('th-page') && /(?:^|\/)daily\.html$/.test(location.pathname);
  if (rolling && feature && newerThan(latest, feature.dataset.id, feature.querySelector('.th-meta time')?.dateTime)) {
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

  feature?.querySelectorAll('.th-full').forEach(detail => {
    detail.addEventListener('toggle', () => {
      detail.querySelector('summary').textContent = detail.open ? '단상 전문 접기' : '단상 전문 펼쳐보기';
    });
  });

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

  // The featured essay is already readable. Show earlier essays in groups of five.
  const archive = $('#th-archive'), homeList = $('#rd-previous');
  if (!archive && !homeList) return;
  function compact(value) {
    return value.normalize('NFC').toLowerCase().replace(/(\d)[년월일]/g, '$1').replace(/[\s./-]+/g, '');
  }
  function button(id, label, target) {
    const b = document.createElement('button');
    b.id = id;
    b.type = 'button';
    b.textContent = label;
    b.setAttribute('aria-controls', target.id);
    return b;
  }
  const batch = 5;
  function readingList(list, entries, input, toggle, more, count, expanded) {
    let limit = batch;
    const controls = document.createElement('div');
    controls.className = 'th-controls';
    const fold = button('th-fold', '목록 접기', list);
    const pane = homeList || document.createElement('div');
    if (!homeList) {
      pane.id = 'th-pane';
      list.before(pane);
      pane.append(list);
    }
    controls.append(more, fold);
    pane.append(controls);
    toggle.setAttribute('aria-controls', pane.id);
    function draw() {
      const query = (input?.value || '').trim().replace(/(\d)\s*([년월./-])\s*(?=\d)/g, '$1$2');
      const tokens = query.split(/\s+/).map(compact);
      const hits = entries.filter(item => tokens.every(term => item.key.includes(term)));
      const shown = Math.min(limit, hits.length);
      toggle.setAttribute('aria-expanded', String(expanded));
      toggle.textContent = expanded ? '단상 접기' : (homeList ? '단상 모아보기' : '단상 펼치기');
      pane.hidden = !expanded;
      if (!expanded) { count.textContent = '총 ' + hits.length + '편'; return; }
      const fragment = document.createDocumentFragment();
      for (const item of hits.slice(0, shown)) {
        const a = document.createElement('a'), time = document.createElement('time');
        const title = document.createElement('b');
        a.href = 'thought-' + item.id + '.html';
        time.dateTime = item.date;
        time.textContent = item.date.replace(/-/g, '. ');
        title.textContent = item.title;
        if (homeList) {
          a.append(time, title);
        } else {
          const frame = document.createElement('div'), thumb = document.createElement('img');
          const info = document.createElement('div'), summary = document.createElement('span');
          frame.className = 'th-thumb';
          thumb.loading = 'lazy';
          thumb.alt = '';
          thumb.src = 'thoughts/' + item.id + '/cover.webp';
          frame.append(thumb);
          summary.textContent = item.summaryTitle;
          info.append(time, title, summary);
          a.append(frame, info);
        }
        fragment.append(a);
      }
      if (!hits.length) fragment.append('검색 결과가 없습니다. 다른 단어나 날짜를 입력해 보세요.');
      list.replaceChildren(fragment);
      more.hidden = shown >= hits.length;
      more.textContent = Math.min(batch, hits.length - shown) + '편 더 보기';
      count.textContent = hits.length + '편 중 ' + shown + '편';
    }
    function collapse() {
      expanded = false;
      limit = batch;
      draw();
      toggle.focus({preventScroll:true});
      toggle.scrollIntoView({block:'nearest'});
    }
    input?.addEventListener('input', () => { expanded = true; limit = batch; draw(); });
    more.addEventListener('click', () => {
      const start = limit;
      limit += batch;
      draw();
      list.children[start]?.focus();
    });
    fold.addEventListener('click', collapse);
    toggle.addEventListener('click', () => {
      if (expanded) collapse();
      else { expanded = true; draw(); }
    });
    function reveal() {
      if (archive && location.hash === '#th-archive') {
        expanded = true;
        draw();
        archive.scrollIntoView({block:'start'});
      }
    }
    if (archive) {
      archive.hidden = false;
      window.addEventListener('hashchange', reveal);
      document.querySelectorAll('a[href="#th-archive"]').forEach(a => a.addEventListener('click', reveal));
    }
    draw();
    reveal();
  }

  const dated = $('.dt-top .dt-latest') && $('main[data-edition]');
  const current = feature?.dataset.id || home?.getAttribute('href')?.match(/thought-([^/]+)\.html$/)?.[1];
  const seen = new Set([String(current)]);
  const older = [];
  function collect(items) {
    for (const item of items) {
      if (!item || seen.has(String(item.id)) || (dated && item.date > dated.dataset.edition) ||
          !/^\d{4}-\d{2}-\d{2}$/.test(item.date) || typeof item.title !== 'string' ||
          typeof item.summaryTitle !== 'string') continue;
      const slug = /^([a-z][a-z0-9-]*)-(\d{8})$/.exec(item.id);
      if (slug ? slug[2] !== item.date.replace(/-/g, '') || !['original','sns'].includes(item.source)
               : !/^[1-9]\d*$/.test(String(item.id))) continue;
      seen.add(String(item.id));
      const tags = Array.isArray(item.tags) ? item.tags : [];
      older.push({...item, key:compact([item.title,item.summaryTitle,item.date,...tags].join(' '))});
    }
  }
  collect(indices[0] || []);
  collect(indices[1] || []);
  if (homeList) {
    if (older.length) {
      const toggle = button('rd-open', '단상 모아보기', homeList);
      toggle.className = 'rd-more';
      $('#rd-open').replaceWith(toggle);
      const count = document.createElement('span'), list = document.createElement('div');
      count.setAttribute('role', 'status');
      list.id = 'rd-list';
      homeList.append(count, list);
      readingList(list, older.sort(compare), null, toggle, button('rd-more', '', list), count, false);
    }
    return;
  }
  const [research, sns] = await Promise.all([
    readIndex('thoughts/research.json'), readIndex('thoughts/sns.json')
  ]);
  collect(sns || []);
  if (older.length) {
    const list=$('#th-list'), count=$('#th-count'), more=$('#th-more');
    const toggle = button('th-toggle', '단상 접기', list);
    const bar = document.createElement('div');
    bar.className = 'th-list-summary';
    $('#th-archive-title').textContent = '다른 단상';
    count.classList.remove('visually-hidden');
    more.setAttribute('aria-controls',list.id);
    list.before(bar);
    bar.append(count, toggle);
    readingList(list,older.sort(compare),$('#th-query'),toggle,more,count,true);
  }
  // Preserve the one-page research links without counting them as personal essays.
  const reports = $('#rd-reports') || document.createElement('div');
  for (const item of (research || [])) {
    if (!item || !/^[a-z][a-z0-9-]*-\d{8}$/.test(item.id) || seen.has(String(item.id)) ||
        typeof item.title !== 'string' || (dated && item.date > dated.dataset.edition)) continue;
    const a=document.createElement('a');
    a.href='thought-'+item.id+'.html';
    a.textContent='한 장 리서치 · '+item.title;
    reports.append(a);
  }
  if (reports.childElementCount) {
    if (!reports.isConnected) archive.after(reports);
    reports.className='rd-reports';
    reports.firstElementChild.id='thought-research';
    if (location.hash === '#thought-research') reports.firstElementChild.scrollIntoView();
  }
})();
