/* Search only this project's already approved public-source article catalog. */
(function(){
  const norm=v=>String(v||'').normalize('NFKC').toLowerCase().trim();
  const dateLabel=d=>/^\d{8}$/.test(d)?d.slice(0,4)+'. '+d.slice(4,6)+'. '+d.slice(6):'';
  const safeUrl=v=>{try{const u=new URL(v);return /^https?:$/.test(u.protocol)&&!u.username&&!u.password?u.href:''}catch{return ''}};
  const create=(tag,text,klass)=>{const e=document.createElement(tag);if(text)e.textContent=text;if(klass)e.className=klass;return e};
  document.querySelectorAll('[data-article-catalog]').forEach(async section=>{
    const input=section.querySelector('[data-keyword]'),select=section.querySelector('[data-date]'),results=section.querySelector('[data-results]'),status=section.querySelector('[data-count]'),more=section.querySelector('[data-more]'),reset=section.querySelector('[data-reset]');
    if(!input||!select||!results||!status||!more)return;
    let entries=[],limit=20;
    function list(){
      const terms=norm(input.value).split(/\s+/).filter(Boolean),date=select.value;
      const f=entries.filter(x=>(!date||x.date===date)&&terms.every(t=>norm([x.title,x.source,x.category,x.summary,x.date,dateLabel(x.date),dateLabel(x.date).replaceAll(' ','')].join(' ')).includes(t)));
      status.textContent=entries.length+'건 누적 · '+f.length+'건 검색'+(f.length>limit?' · '+limit+'건 표시':'');
      results.replaceChildren();
      if(!f.length){results.append(create('li','검색 결과가 없습니다. 다른 검색어나 날짜로 찾아보세요.','catalog-empty'))}
      f.slice(0,limit).forEach(x=>{
        const li=create('li','','catalog-row'),dateEl=create('time',dateLabel(x.date),'catalog-date'),body=create('div','','catalog-body'),a=create('a',x.title,'catalog-title');
        dateEl.dateTime=x.date.slice(0,4)+'-'+x.date.slice(4,6)+'-'+x.date.slice(6);a.href=x.url;a.target='_blank';a.rel='noopener noreferrer';body.append(a);
        const meta=create('div','','catalog-meta');meta.append(create('span',x.source+(x.category?' · '+x.category:'')));
        if(x.issue_url){const issue=create('a','해당 호 보기','catalog-issue');issue.href=x.issue_url;issue.target='_blank';issue.rel='noopener noreferrer';meta.append(issue)}
        body.append(meta);li.append(dateEl,body);results.append(li)
      });
      more.hidden=f.length<=limit;
    }
    input.addEventListener('input',()=>{limit=20;list()});select.addEventListener('change',()=>{limit=20;list()});more.addEventListener('click',()=>{limit+=20;list()});
    if(reset)reset.addEventListener('click',()=>{input.value='';select.value='';limit=20;list();input.focus()});
    try{
      const r=await fetch(section.dataset.articleCatalog,{cache:'no-store'});if(!r.ok)throw Error();
      const d=await r.json(),seen=new Set();if(!Array.isArray(d.entries))throw Error();
      entries=d.entries.filter(x=>x&&/^\d{8}$/.test(x.date)&&typeof x.title==='string'&&x.title&&typeof x.source==='string'&&safeUrl(x.url)).map(x=>({date:x.date,title:x.title,source:x.source,url:safeUrl(x.url),category:x.category||'',summary:x.summary||'',issue_url:safeUrl(x.issue_url)})).filter(x=>{const id=x.date+'|'+x.title+'|'+x.url;if(seen.has(id))return false;seen.add(id);return true}).sort((a,b)=>b.date.localeCompare(a.date));
      const dates=[...new Set(entries.map(x=>x.date))];dates.forEach(d=>{const o=create('option',dateLabel(d));o.value=d;select.append(o)});
      list();
    }catch{status.textContent='누적 목록을 불러오지 못했습니다.';results.replaceChildren(create('li','새로고침 후 다시 확인해 주세요.','catalog-empty'));more.hidden=true}
  });
})();
