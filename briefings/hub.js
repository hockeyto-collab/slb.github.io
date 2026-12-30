/* Public webzine cards retain a dated, truthful fallback if a manifest is slow or unavailable. */
(async function () {
  const base = 'https://seniorlifebusiness.vercel.app/briefings/';
  const parts = new Intl.DateTimeFormat('en', {timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
  const today = ['year','month','day'].map(k=>parts.find(p=>p.type===k).value).join('');
  const pretty = d => d.slice(0,4)+'. '+d.slice(4,6)+'. '+d.slice(6);
  await Promise.all([...document.querySelectorAll('[data-project]')].map(async card=>{
    const status=card.querySelector('[role=status]');
    try {
      const slug=card.dataset.project;
      if(!/^(nadaum|agetech|seniorfinance|seniorcare|welldying|trustacademy|seniormice|dear-senior)$/.test(slug))return;
      const r=await fetch(slug+'/manifest.json',{cache:'no-store'});
      if(!r.ok)throw Error('manifest');
      const [x]=await r.json();
      if(!x||!/^\d{8}$/.test(x.date)||x.date>today||
         (card.dataset.issueDate && x.date<card.dataset.issueDate)||
         x.url!==base+slug+'/'+x.date+'.html'||x.image!==base+slug+'/'+x.date+'.jpg'||
         !Number.isInteger(x.count)||x.count<1)throw Error('invalid issue');
      const im=card.querySelector('img'),label=card.querySelector('[data-label]'),button=card.querySelector('[data-copy]');
      const links=card.querySelectorAll('[data-today]'),name=card.querySelector('h2').textContent;
      links.forEach(a=>a.href=x.url);
      card.querySelector('a.button[data-today]').textContent=x.date===today?'오늘 웹진':'최근 발행본';
      im.src=x.image;im.alt=name+' '+pretty(x.date)+' 발행본 썸네일';
      label.textContent=pretty(x.date)+' · '+x.count+'건';
      button.dataset.copy=x.url;button.disabled=false;
      card.dataset.issueDate=x.date;
    }catch{
      if(status && !status.textContent)status.textContent='최신호 확인이 지연됩니다. 표시된 발행일을 확인해 주세요.';
    }
  }));
})();
