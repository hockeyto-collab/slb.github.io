/* Local browser marker only. This page does not load or send analytics. */
(function (window, document) {
  'use strict';
  var key = 'slb_owner_device';
  var names = { laptop: '내 노트북', phone: '내 휴대폰', other: '내 다른 기기' };
  var status = document.getElementById('owner-status');
  var feedback = document.getElementById('owner-feedback');
  var clear = document.getElementById('owner-device-clear');
  var buttons = Array.prototype.slice.call(document.querySelectorAll('[data-owner-device]'));
  if (!status || !feedback || !clear) return;

  // Device labels belong to the origin on which they were set. Never pass
  // an owner marker in shareable URLs or silently register a second site.
  var other = document.getElementById('other-site-settings');
  if (other) {
    if (window.location.origin === 'https://seniorlifebusiness.vercel.app') {
      other.href = 'https://hockeyto-collab.github.io/slb.github.io/analytics-settings.html';
      other.textContent = '기존 GitHub 주소에서 등록하기 ↗';
      other.hidden = false;
    } else if (window.location.origin === 'https://hockeyto-collab.github.io') {
      other.href = 'https://seniorlifebusiness.vercel.app/analytics-settings.html';
      other.textContent = '공식 Vercel 주소에서 등록하기 ↗';
      other.hidden = false;
    }
  }

  function valid(value) {
    return Object.prototype.hasOwnProperty.call(names, value) ? value : '';
  }
  function message(text) {
    feedback.textContent = text;
    feedback.hidden = !text;
  }
  function render(value, saved) {
    value = valid(value);
    status.textContent = value ? '내 점검 · ' + names[value] : '일반 방문 · 미등록 브라우저';
    if (saved) status.textContent += ' (저장 완료)';
    status.setAttribute('data-state', value ? 'owner' : 'general');
    buttons.forEach(function (button) {
      button.disabled = false;
      button.setAttribute('aria-pressed', String(button.getAttribute('data-owner-device') === value));
    });
    clear.disabled = false;
  }
  function refresh() {
    try {
      render(window.localStorage.getItem(key), false);
      message('');
    } catch (ignore) {
      status.textContent = '이 브라우저의 저장된 표시를 확인할 수 없습니다.';
      status.setAttribute('data-state', 'unavailable');
      buttons.forEach(function (button) { button.disabled = true; });
      clear.disabled = true;
      message('브라우저의 사이트 저장소가 차단되어 있습니다. 저장소 사용을 허용한 뒤 새로고침하거나 다른 일반 브라우저에서 등록해 주세요.');
    }
  }
  function save(value) {
    if (value && !valid(value)) return;
    try {
      if (value) window.localStorage.setItem(key, value);
      else window.localStorage.removeItem(key);
      var stored = window.localStorage.getItem(key);
      if ((value && stored !== value) || (!value && stored !== null)) throw new Error('Storage not persisted');
      render(stored, true);
      message('');
    } catch (ignore) {
      refresh();
      message('설정을 저장하지 못했습니다. 브라우저의 사이트 저장소 허용 여부를 확인해 주세요.');
    }
  }
  buttons.forEach(function (button) {
    button.addEventListener('click', function () { save(button.getAttribute('data-owner-device')); });
  });
  clear.addEventListener('click', function () { save(''); });
  window.addEventListener('pageshow', refresh);
  window.addEventListener('storage', function (event) {
    if (event.key === key || event.key === null) refresh();
  });
  refresh();
})(window, document);
