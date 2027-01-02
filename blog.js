(() => {
  const input = document.querySelector('#bl-find input');
  if (input) {
    const list = [...document.querySelectorAll('#bl-list a')];
    const more = document.getElementById('bl-more');
    const compact = s => s.normalize('NFC').toLowerCase().replace(/[\s./-]+/g, '');
    const batch = 10;
    let limit = batch;
    function filter() {
      const keys = input.value.trim().split(/\s+/).map(compact);
      const results = list.filter(a => keys.every(k => compact(a.textContent).includes(k)));
      list.forEach(a => a.hidden = true);
      results.slice(0, limit).forEach(a => a.hidden = false);
      more.hidden = results.length <= batch;
      more.textContent = limit < results.length ? '더 보기' : '접기';
      document.getElementById('bl-empty').hidden = results.length !== 0;
      return results;
    }
    input.parentElement.hidden = false;
    input.addEventListener('input', () => { limit = batch; filter(); });
    more.addEventListener('click', () => {
      const index = limit;
      limit = more.textContent === '접기' ? batch : limit + batch;
      filter()[limit === batch ? 0 : index]?.focus();
    });
    filter();
  }
  const share = document.getElementById('bl-share');
  if (share) {
    share.hidden = false;
    share.addEventListener('click', async () => {
      const href = document.querySelector('link[rel="canonical"]').href;
      try {
        await navigator.clipboard.writeText(href);
        document.getElementById('bl-msg').textContent='글 주소를 복사했습니다.';
      } catch { window.prompt('이 주소를 복사해 주세요.', href); }
    });
  }
})();
