(() => {
  'use strict';
  const one = id => document.getElementById(id);
  const canonical = document.body.dataset.link;
  const questions = Array.from(document.querySelectorAll('#prompts input'));
  const headline = one('headline').innerText.replace(/\s+/g, ' ');
  const entries = Array.from(document.querySelectorAll('details.news'));
  const status = one('next');
  function showNext() {
    const open = questions.filter(c => !c.checked);
    one('counter').textContent = (questions.length-open.length)+' / '+questions.length;
    status.textContent = open.length ? open[0].dataset.next : status.dataset.done;
    one('copy-msg').replaceChildren();
  }
  async function copy(txt, target, success) {
    const box = one(target);
    try {
      await navigator.clipboard.writeText(txt);
      box.textContent = success;
    } catch (err) {
      const content = document.createElement('textarea');
      content.readOnly = true;
      content.value = txt;
      content.setAttribute('aria-label', '직접 복사할 내용');
      box.replaceChildren('아래 내용을 선택해 복사해 주세요.',content);
      content.focus();
      content.select();
    }
  }
  questions.forEach(x => x.addEventListener('change', showNext));
  showNext();
  one('copy').addEventListener('click', () => {
    const open = questions.filter(c => !c.checked);
    const agenda = open.length ? open.map((c,i)=> (i+1)+'. '+c.nextElementSibling.querySelector('strong').textContent+' '+c.dataset.next).join('\n') : status.dataset.done;
    copy(['[에이지테크 회의 안건] '+headline,agenda,'최학희의 에이지테크 데일리 브리핑',canonical+'#check'].join('\n\n'),'copy-msg','회의 안건과 브리핑 주소를 복사했습니다.');
  });
  one('share').addEventListener('click', async () => {
    const link=canonical+'?via=share';
    if (navigator.share) {
      try {
        await navigator.share({title:headline, text:'최학희의 에이지테크 데일리 브리핑 · '+headline, url:link});
        return;
      } catch(err) {
        if (err.name==='AbortError') return;
      }
    }
    copy(link,'share-msg','이번 호 링크를 복사했습니다.');
  });
  const expand = one('expand');
  function sync() { expand.textContent=entries.every(e=>e.open) ? '모두 접기' : '모두 펼치기'; }
  if(expand) {
    entries.forEach(e=>e.addEventListener('toggle',sync));
    expand.addEventListener('click',()=>{
      const flag = !entries.every(e=>e.open);
      entries.forEach(e=>{e.open=flag;});
      sync();
    });
  }
  document.body.classList.add('active');
  // Old issues also show later dates. The five baked-in links work offline.
  fetch('agetech/issues.json',{cache:'no-cache'}).then(r=>r.json()).then(rows=>{
    if(!Array.isArray(rows)||!rows.length||!rows.every(r=>/^\d{4}-\d\d-\d\d$/.test(r.date)&&typeof r.question==='string'))return;
    const list=one('past'),more=one('more');
    let i=0;
    function append() {
      const end=Math.min(i+5,rows.length);
      for(;i<end;i++) {
        const r=rows[i],a=document.createElement('a'),li=document.createElement('li');
        const time=document.createElement('time'),mark=document.createElement('span');
        time.dateTime=r.date;
        time.textContent=r.date.replace(/-/g,'.');
        mark.setAttribute('aria-hidden','true');
        mark.textContent='↗';
        a.href='agetech-'+r.date.replace(/-/g,'')+'.html';
        a.append(time,document.createTextNode(' '+r.question),mark);
        li.append(a);list.append(li);
      }
      more.hidden=i>=rows.length;
    }
    list.replaceChildren();append();more.addEventListener('click',append);
  }).catch(()=>{});
})();
