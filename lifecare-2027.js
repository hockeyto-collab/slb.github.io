(() => {
  const card = document.querySelector('.pnu27');
  if (!card) return;
  const start = Date.parse('2026-12-24T10:00:00+09:00');
  const end = Date.parse('2027-01-07T00:00:00+09:00');
  const teaser = card.hasAttribute('data-pnu27-teaser');
  const when = card.querySelector('[data-pnu27-date]');
  const university = card.querySelector('[data-pnu27-apply]');
  const note = card.querySelector('[data-pnu27-state]');
  let clock;
  function refresh() {
    clearTimeout(clock);
    const now = Date.now();
    const closed = card.hasAttribute("data-pnu27-closed") || now >= end;
    const open = !closed && now >= start && now < end;
    if (teaser) card.hidden = closed;
    card.classList.toggle('pnu27-open', open);
    if (when) when.textContent = closed ? '모집 마감' : open ? '1월 6일 신청 마감' : '12월 24일 10시 접수 시작';
    if (university) {
      university.hidden = closed;
      university.firstChild.textContent = open ? '교육원 수강신청 ' : '교육원 강좌 보기 ';
    }
    if (note) note.textContent = closed ? '이 과정은 신청이 마감되었습니다.'
      : open ? '교육원 ‘더 굿 스쿨’에서 이 강좌를 선택해 주세요.'
      : '신청 예정 · 12월 24일 오전 10시부터 접수합니다.';
    if (!closed) clock = setTimeout(refresh, Math.min(86400000, (open ? end : start) - now + 100));
  }
  refresh();
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
  const share = card.querySelector('[data-pnu27-share]');
  if (!share) return;
  const url = 'https://seniorlifebusiness.vercel.app/lifecare-2027.html';
  const title = '토요일 네 번, 내 첫 돌봄 앱 | 부산대 교육과정 · 모집 마감';
  share.setAttribute('aria-live','polite');
  share.textContent = navigator.share ? '교육 공유하기' : '공유 링크 복사';
  share.addEventListener('click', async event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (navigator.share) {
      try { await navigator.share({title, url}); return; }
      catch (error) { if (error.name === 'AbortError') return; }
    }
    try {
      await navigator.clipboard.writeText(url);
      share.textContent = '링크 복사 완료';
      setTimeout(() => {share.textContent = navigator.share ? '교육 공유하기' : '공유 링크 복사';}, 2200);
    } catch { window.prompt('교육 안내 링크를 복사해 주세요.', url); }
  });
})();
