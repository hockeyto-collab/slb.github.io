'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const types = ['서울','부산','경남','경북','대구','울산','기타 국내','해외'];
  const compact = iso => iso.replaceAll('-', '');
  const displayDate = iso => iso.replaceAll('-', '. ') + '.';
  const issueLink = iso => 'seniormice.html?date=' + compact(iso);
  const pdfPath = iso => 'seniormice/' + compact(iso) + '.pdf';
  const no = i => String(i+1).padStart(2,'0');
  const el = (tag,cls,value) => {
    const n = document.createElement(tag);
    if(cls) n.className = cls;
    if(value != null) n.textContent = value;
    return n;
  };
  const link = (url,text,cls) => {
    const n=el('a',cls,text);
    n.href=url;
    return n;
  };
  const pdf = (n,date) => {
    n.href = pdfPath(date);
    n.download = '시니어MICE_데일리_경영리포트_'+compact(date)+'.pdf';
    n.setAttribute('aria-label', displayDate(date)+' PDF 다운로드');
    return n;
  };
  const source = (item,more=false) => {
    const url=new URL(more?item.support:item.url);
    if(!['https:','http:'].includes(url.protocol)) throw Error('URL');
    const a=link(url.href,more?'관련 자료':'원문 보기');
    a.target='_blank';
    a.rel='noopener noreferrer';
    a.setAttribute('aria-label', item.title+' '+a.textContent+' (새 창)');
    return a;
  };
  async function load(path) {
    const stamp=path==='issues'?'?v='+Math.floor(Date.now()/60000):'';
    const r=await fetch('seniormice/'+path+'.json'+stamp,{cache:'no-store'});
    if(!r.ok) throw Error('Issue unavailable');
    return await r.json();
  }
  function archive(rows,iso) {
    let shown=0;
    function append(){
      const chunk=rows.slice(shown,shown+(shown?12:5));
      for(const row of chunk){
        const li=el('li'), a=link(issueLink(row.date),'','editionlink');
        const d=el('time','',displayDate(row.date));
        d.dateTime=row.date;
        a.append(d,el('b','',row.question));
        if(row.date===iso) a.setAttribute('aria-current','page');
        li.append(a,pdf(link('#','PDF 다운로드','pdf'),row.date));
        $('dates').append(li);
      }
      shown+=chunk.length;
      $('more').hidden=shown>=rows.length;
    }
    $('more').addEventListener('click',append);
    append();
    $('archive').hidden=false;
  }
  function filter(items,site){
    let count=0;
    Array.from($('news').children).forEach((node,i)=>{
      node.hidden=site!=='전체'&&!items[i].regions.includes(site);
      if(!node.hidden) count++;
    });
    for(const b of $('filters').children) b.setAttribute('aria-pressed',String(site===b.textContent));
    $('count').textContent = count+'건';
  }
  function renderNews(items){
    items.forEach((item,i)=>{
      const article=el('article','story');
      article.id='article-'+(i+1);
      article.tabIndex=-1;
      const topic=el('div','topic',no(i)+'　'+item.category);
      topic.append(el('span','',item.regions.join(' · ')));
      const body=el('div');
      const advice=el('p','advice');
      advice.append(el('strong','','기획 제안'),document.createTextNode(item.action));
      body.append(el('h3','',item.title),el('p','',item.fact),advice);
      const links=el('div','story-links');
      const byline=el('div','byline',item.source+' ');
      const d=el('span','when',item.dateLabel);
      byline.append(d);
      links.append(byline,source(item));
      if(item.support) links.append(source(item,true));
      article.append(topic,body,links);
      $('news').append(article);
      if(i<3){
        const a=link('#'+article.id,'','pick');
        const status=el('div','rank');
        status.append(el('b','',no(i)),el('span','',item.status||item.category));
        a.append(status,el('h3','',item.title),el('p','',item.brief),el('div','take',item.check));
        a.addEventListener('click',()=>filter(items,'전체'));
        $('top').append(a);
      }
    });
    for(const type of ['전체',...types]){
      if(type!=='전체' && !items.some(row=>row.regions.includes(type))) continue;
      const b=el('button','',type);
      b.type='button';
      b.setAttribute('aria-controls','news');
      b.addEventListener('click',()=>filter(items,type));
      $('filters').append(b);
    }
    $('jump').textContent='기사 '+items.length+'건 보기';
    $('jump').addEventListener('click',()=>filter(items,'전체'));
    filter(items,'전체');
  }
  function setupShare(edition){
    const url=new URL(issueLink(edition.date),location.href).href;
    const title='시니어MICE 데일리 경영리포트 · '+displayDate(edition.date);
    $('share').onclick=async()=>{
      $('message').replaceChildren();
      if(navigator.share){
        try { await navigator.share({title,text:edition.question,url});return; }
        catch(e){if(e.name==='AbortError')return;}
      }
      try {
        await navigator.clipboard.writeText(url);
        $('message').textContent='이 날짜의 리포트 주소를 복사했습니다.';
      } catch {
        const field=el('input');
        field.readOnly=true;
        field.value=url;
        field.setAttribute('aria-label','복사할 리포트 주소');
        $('message').append('아래 주소를 복사해 주세요.',field);
        field.select();
      }
    };
  }
  async function main(){
    const request=new URLSearchParams(location.search).get('date');
    const rows=await load('issues');
    if(!Array.isArray(rows)||!rows.length||!rows.every(v=>/^\d{4}-\d\d-\d\d$/.test(v.date))) throw Error('Archive');
    rows.sort((a,b)=>b.date.localeCompare(a.date));
    const row=request===null?rows[0]:rows.find(r=>compact(r.date)===request);
    archive(rows,row?.date);
    if(!row) {
      $('loading').replaceChildren('이 날짜에는 발행된 리포트가 없습니다. ',link('seniormice.html','최신 호 보기'));
      return;
    }
    const data=await load(compact(row.date));
    if(data.date!==row.date||!data.items||data.items.length<3)throw Error('Invalid edition');
    $('day').dateTime=data.date;
    $('day').textContent=displayDate(data.date)+' '+('일월화수목금토'[new Date(data.date+'T12:00:00Z').getUTCDay()])+'요일';
    $('latest').hidden=row.date===rows[0].date;
    document.title=data.question+' | 시니어MICE 데일리 경영리포트 · '+displayDate(data.date);
    $('question').textContent=data.question.replace(/한 장/g,'한\u00a0장');
    $('lead').textContent=data.lead;
    if(data.decision){
      $('desktext').textContent=data.decision;
      $('desk').hidden=false;
    }
    if(data.coverage){
      $('coverage').textContent=data.coverage;
      $('coverage').hidden=false;
    }
    pdf($('download'),data.date);
    $('readpdf').href=pdfPath(data.date);
    setupShare(data);
    renderNews(data.items);
    $('issue').hidden=false;
    $('loading').hidden=true;
    if(location.hash) requestAnimationFrame(()=>$(location.hash.slice(1))?.scrollIntoView());
  }
  window.addEventListener('hashchange',()=>{
    if(/^#article-\d+$/.test(location.hash)){
      const article=$(location.hash.slice(1));
      if(article && article.hidden){
        $('jump').click();
        location.hash=article.id;
      }
    }
  });
  main().catch(()=>{
    $('loading').replaceChildren('리포트를 불러오지 못했습니다. ',link(location.href,'다시 시도'));
  });
})();
