// Used only by the two public report readers. The visible issue owns the URL and filename.
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const trust = !!byId('pdf');
  const download = byId(trust ? 'pdf' : 'download');
  const share = byId('share');
  if (!download || !share) return;

  const open = document.createElement('button');
  open.type = 'button';
  open.id = 'sms-open';
  open.setAttribute('aria-haspopup', 'dialog');
  open.setAttribute('aria-controls', 'pdf-message');
  open.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-8l-6 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z"/><path d="M8 9h8M8 13h5"/></svg>문자로 전달';
  share.before(open);
  share.parentElement.classList.add('report-actions');

  const panel = document.createElement('dialog');
  panel.id = 'pdf-message';
  panel.setAttribute('aria-labelledby', 'sms-title');
  panel.innerHTML = `
    <div class="sms-head">
      <h2 id="sms-title">문자로 전달</h2>
      <button type="button" id="sms-close" aria-label="닫기" autofocus>
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>
      </button>
    </div>
    <label for="sms-text">보낼 문구와 PDF 링크</label>
    <textarea id="sms-text" rows="5" readonly spellcheck="false"></textarea>
    <div class="sms-options">
      <a id="sms-link">문자 앱 열기</a>
      <button type="button" id="sms-copy">문구 복사</button>
    </div>
    <p class="sms-hint">문자 앱에서 받는 분을 선택하고 전송하세요. 문구가 비어 있으면 복사해 붙여 넣으세요.</p>
    <p id="sms-feedback" role="status"></p>
    <div class="sms-attachment">
      <strong>파일로 보내려면</strong>
      <div class="sms-options">
        <a id="sms-save" download>PDF 다운로드</a>
        <button type="button" id="sms-file" hidden>PDF 파일 공유</button>
      </div>
      <p class="sms-hint">파일 첨부가 어려운 경우 위의 PDF 링크를 보내세요.</p>
    </div>`;
  document.body.append(panel);

  const field = byId('sms-text');
  const feedback = byId('sms-feedback');
  const sendFile = byId('sms-file');
  const sms = byId('sms-link');
  const save = byId('sms-save');
  const appleMobile = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const mobile = appleMobile || /Android|Mobile/.test(navigator.userAgent);
  sms.hidden = !mobile;
  if (!mobile) {
    panel.querySelector('.sms-hint').textContent = '문구를 복사해 메시지에 붙여 넣으세요. 휴대폰에서는 문자 앱을 바로 열 수 있습니다.';
  }

  let file, pending;
  // Prepare the file before the share tap so the native chooser retains user activation.
  async function prepareFile(url, name, signal) {
    if (!navigator.canShare || !navigator.share || !window.File) return;
    try {
      const probe = new File([], name, {type:'application/pdf'});
      if (!navigator.canShare({files:[probe]})) return;
      sendFile.hidden = false;
      sendFile.disabled = true;
      sendFile.textContent = 'PDF 준비 중…';
      let response = await fetch(url, {signal});
      if (!response.ok) {
        const retry = new URL(url);
        retry.searchParams.set('v', byId('day').dateTime.replaceAll('-', ''));
        response = await fetch(retry, {cache:'no-store', signal});
        if (response.ok && !signal.aborted) save.href = retry.href;
      }
      if (!response.ok) throw Error('Unavailable');
      const blob = await response.blob();
      if (await blob.slice(0, 5).text() !== '%PDF-') throw Error('Invalid PDF');
      const pdf = new File([blob], name, {type:'application/pdf'});
      if (signal.aborted) return;
      if (!navigator.canShare({files:[pdf]})) {
        sendFile.hidden = true;
        return;
      }
      file = pdf;
      sendFile.textContent = 'PDF 파일 공유';
      sendFile.disabled = false;
    } catch {
      if (!signal.aborted) {
        sendFile.hidden = true;
        feedback.textContent = '파일 공유를 준비하지 못했습니다. PDF 다운로드를 이용해 주세요.';
      }
    }
  }

  open.onclick = () => {
    const date = byId('day').dateTime;
    const title = byId(trust ? 'title' : 'question').textContent;
    const label = trust ? '신탁 아카데미 ' + byId('issueNo').textContent.split('·')[0].trim() : '시니어 금융 데일리 브리핑';
    const pdf = download.href;
    field.value = '[최학희의 ' + label + ' · ' + date + ']\n' + title + '\n' + pdf;
    // Some message handlers ignore the body. Keep the same plain text available to copy.
    sms.href = (appleMobile ? 'sms:&body=' : 'sms:?body=') + encodeURIComponent(field.value);
    save.href = pdf;
    save.download = download.download;
    feedback.textContent = '';
    sendFile.hidden = true;
    if (panel.showModal) panel.showModal();
    else { panel.setAttribute('open',''); byId('sms-close').focus(); }
    field.style.height = 'auto';
    field.style.height = (field.scrollHeight + 2) + 'px';
    field.scrollTop = 0;
    panel.scrollTop = 0;
    pending = new AbortController();
    prepareFile(pdf, download.download, pending.signal);
  };

  byId('sms-copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(field.value);
      feedback.textContent = '문구와 PDF 링크를 복사했습니다.';
    } catch {
      field.focus();
      field.select();
      field.setSelectionRange(0, field.value.length);
      feedback.textContent = '선택된 문구를 길게 누르거나 복사 메뉴를 이용해 주세요.';
    }
  };
  sendFile.onclick = async () => {
    if (!file) return;
    feedback.textContent = '';
    try {
      await navigator.share({files:[file]});
    } catch (error) {
      if (error.name !== 'AbortError') feedback.textContent = '이 기기에서는 PDF를 내려받아 직접 첨부하거나 링크를 보내세요.';
    }
  };
  panel.onclose = () => {
    pending?.abort();
    file = null;
    open.focus({preventScroll:true});
  };
  byId('sms-close').onclick = () => {
    if (panel.close) panel.close();
    else { panel.removeAttribute('open'); panel.onclose(); }
  };
})();
