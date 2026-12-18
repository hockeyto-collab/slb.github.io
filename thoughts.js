/* Enhance the server-rendered essay. Text, artwork and the Brunch link work without JavaScript. */
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const feature = $('#thoughts');
  if (!feature) return;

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
  function bindArchive(data) {
    if (!Array.isArray(data)) return;
    const seen = new Set([feature.dataset.id]), others = [];
    for (const item of data) {
      if (!item || !/^[1-9]\d*$/.test(String(item.id)) || seen.has(String(item.id)) ||
          !/^\d{4}-\d{2}-\d{2}$/.test(item.date) || typeof item.title !== 'string' ||
          typeof item.summaryTitle !== 'string') continue;
      seen.add(String(item.id));
      const tags = Array.isArray(item.tags) ? item.tags : [];
      others.push({...item, key: compact([item.title, item.summaryTitle, item.date, ...tags].join(' '))});
    }
    if (!others.length) return;
    const input = $('#th-query'), list = $('#th-list'), more = $('#th-more'), count = $('#th-count');
    const batch = 4;
    let limit = batch;
    function draw() {
      const tokens = input.value.trim().split(/\s+/).map(compact);
      const hits = others.filter(item => tokens.every(term => item.key.includes(term)));
      const fragment = document.createDocumentFragment();
      for (const item of hits.slice(0, limit)) {
        const a = document.createElement('a'), thumb = document.createElement('img');
        const info = document.createElement('div'), time = document.createElement('time');
        const title = document.createElement('b'), summary = document.createElement('span');
        a.href = 'thought-' + item.id + '.html';
        thumb.loading = 'lazy';
        thumb.alt = '';
        thumb.src = 'thoughts/' + item.id + '/cover.webp';
        time.dateTime = item.date;
        time.textContent = item.date.replace(/-/g, '. ');
        title.textContent = item.title;
        summary.textContent = item.summaryTitle;
        info.append(time, title, summary);
        a.append(thumb, info);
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
  }
  fetch('thoughts/archive.json', {cache:'no-cache'})
    .then(response => response.ok ? response.json() : [])
    .then(bindArchive)
    .catch(() => { /* The current essay remains fully readable. */ });
})();
