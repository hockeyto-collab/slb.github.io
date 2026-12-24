(() => {
  'use strict';
  const navTab=document.querySelector('.slb-app-nav a[data-tab="projects"]');
  if (navTab) navTab.setAttribute('aria-current','page');
  const $ = id => document.getElementById(id);
  const el = (tag,txt,cl) => {
    const x=document.createElement(tag);
    if (txt) x.textContent=txt;
    if (cl) x.className=cl;
    return x;
  };
  const link = (title,path,external=false) => {
    const a=el('a',title);
    if (external) {
      if (!/^https?:\/\//i.test(path)) throw Error('Bad source');
      a.rel='noopener noreferrer';
      a.target='_blank';
    }
    a.href=path;
    return a;
  };
  const permalink = i => 'trustacademy.html?issue='+i;
  const file = i => 'trustacademy/'+String(i).padStart(3,'0');
  const display = date => date.replaceAll('-','. ');
  const get = async url => {
    const res=await fetch(url,{cache:'no-store'});
    if (!res.ok) throw Error('Issue unavailable');
    return await res.json();
  };
  function renderText(data,chapters,sourcesList,fine) {
    const book=data.type==='book';
    for (const [i,item] of data.sections.entries()) {
      const block=el('section'), side=el('div',null,'category');
      side.append(el('span',String(i+1).padStart(2,'0')));
      if (!book) side.append(el('b',item.label));
      const copy=el('div'), body=el('p',item.body);
      copy.append(el('h3',item.title),body);
      if (book) {
        const english=el('p',item.en,'english');
        english.lang='en';
        copy.append(english);
      } else {
        const sources=el('span',null,'marks');
        for(const n of (item.refs||[])) {
          const src=data.sources[n-1];
          if (!src) continue;
          const a=link('['+n+']',src.url,true);
          a.setAttribute('aria-label',src.label+' 원문');
          sources.append(a);
        }
        body.append(' ',sources);
        copy.append(el('p',item.ask,'ask'));
      }
      block.append(side,copy);
      chapters.append(block);
    }
    for(const src of data.sources){
      const li=el('li');
      li.append(link(src.label+' ↗',src.url,true));
      sourcesList.append(li);
    }
    fine.textContent=book?'출판사가 공개한 책 소개와 목차를 바탕으로 작성한 한영 요약입니다. 영문 제목과 본문은 아카데미에서 옮겼습니다.':'교육용 자료입니다. 해외 사례는 해당 국가의 제도에 따르며 신탁의 지급 조건과 권한은 계약에 따라 달라집니다.';
    if (book) {
      const li=el('li');
      li.append(link('홈페이지에서 세부 목차 보기 →','publication.html#research-'+(data.no===1?'legacy':'trust')+'-book'));
      sourcesList.append(li);
    }
  }

  const reports=new Map();
  async function issue(row){
    if(!reports.has(row.no)) reports.set(row.no,get(file(row.no)+'.json'));
    try {
      const data=await reports.get(row.no);
      if(data.no!==row.no || data.date!==row.date || data.title!==row.title) throw Error('Issue mismatch');
      return data;
    } catch(err) {
      reports.delete(row.no);
      throw err;
    }
  }
  function expandedText(data){
    const book=data.type==='book', content=el('div',null,'excerpt'+(book?' book':''));
    if(book){
      const title=el('p',data.enTitle,'english');
      title.lang='en';
      content.append(title,el('p',data.credit,'byline'));
      const purchase=document.querySelector('.reading[data-no="'+data.no+'"] + .buy');
      if(purchase) content.append(purchase.cloneNode(true));
    }
    const chapters=el('div',null,'chapters'), sources=el('ol',null,'citations'), fine=el('p',null,'fine');
    renderText(data,chapters,sources,fine);
    const practice=el('section',null,'practice'), notes=el('section',null,'notes');
    practice.append(el('h3','함께 해보기'),el('p',data.exercise));
    notes.append(el('h3',book?'책 소개와 목차':'자료와 원문'),sources,fine);
    content.append(el('p',data.lead,'summary-lead'),chapters,practice,notes);
    return content;
  }
  function archiveRow(row,active,latest){
    const li=el('li'), details=el('details'), summary=el('summary');
    const time=el('time',display(row.date)), title=el('span',row.title);
    time.dateTime=row.date;
    if(row.no===active) summary.setAttribute('aria-current','page');
    if(row.no===latest) title.append(el('small','최신호'));
    summary.append(el('b',row.no+'호'),title,time);
    const preview=el('div'), actions=el('div',null,'archive-actions'), close=el('button','접기 ↑');
    close.type='button';
    close.onclick=()=>{
      details.open=false;
      summary.focus({preventScroll:true});
      summary.scrollIntoView({block:'nearest'});
    };
    actions.append(link(row.no+'호 개별 페이지 →',permalink(row.no)),close);
    details.append(summary,preview,actions);
    // Keep multiple issues open for continuous reading, fetching only on first use.
    let loaded=false;
    details.addEventListener('toggle',async()=>{
      if(!details.open || loaded)return;
      loaded=true;
      preview.setAttribute('aria-busy','true');
      preview.replaceChildren(el('p','본문을 불러오고 있습니다.','byline'));
      try {
        preview.replaceChildren(expandedText(await issue(row)));
      } catch(err) {
        preview.replaceChildren(el('p','본문을 불러오지 못했습니다. 다시 펼치거나 PDF로 읽어 주세요.','byline'));
        loaded=false;
      } finally {preview.removeAttribute('aria-busy');}
    });
    const pdf=link('PDF',file(row.no)+'.pdf');
    pdf.setAttribute('aria-label',row.no+'호 PDF');
    li.append(details,pdf);
    return li;
  }
  function archive(rows,active) {
    const box=$('list'), more=$('more'), step=5;
    const oldest=[...rows].reverse();
    let sorted=oldest, end=0;
    function add(focus=false){
      const page=sorted.slice(end,end+step);
      const items=page.map(row=>archiveRow(row,active,rows[0].no));
      box.append(...items);
      end+=page.length;
      const left=rows.length-end;
      more.hidden=left<=0;
      more.textContent=Math.min(left,step)+'개 더 보기';
      if(focus && items.length)items[0].querySelector('summary').focus();
    }
    function order(first){
      sorted=first?oldest:rows;
      $('first').setAttribute('aria-pressed',String(first));
      $('recent').setAttribute('aria-pressed',String(!first));
      box.replaceChildren();
      end=0;
      add();
    }
    $('total').textContent='총 '+rows.length+'개';
    $('order').hidden=rows.length<2;
    $('first').onclick=()=>{if(sorted!==oldest)order(true);};
    $('recent').onclick=()=>{if(sorted!==rows)order(false);};
    more.onclick=()=>add(true);
    order(true);
  }
  function show(data,rows,pos) {
    const book=data.type==='book', no=data.no, full=new URL(permalink(no),location.href).href;
    document.title='신탁 아카데미 '+no+'호 | '+data.title;
    const report=$('report');
    report.classList.toggle('book',book);
    $('issueNo').textContent=no+'호  ·  '+(book?'책으로 읽는 신탁':'데일리 리포트');
    $('day').dateTime=data.date;
    $('day').textContent=display(data.date);
    $('title').textContent=data.title;
    $('intro').textContent=data.lead;
    $('exercise').textContent=data.exercise;
    $('pdf').href=file(no)+'.pdf';
    $('pdf').download='신탁아카데미_'+no+'호_'+data.date.replaceAll('-','')+'.pdf';
    $('cover').src=book?(no===1?'assets/senior-legacy.webp':'assets/trust-book.webp'):'trustacademy/academy.webp';
    $('cover').alt=book?data.title+' 표지':'신탁 수업에서 책을 들고 질문을 듣는 강사';
    $('topic').textContent=book?'책의 핵심 세 가지':'오늘의 핵심 세 가지';
    if (book) {
      for (const id of ['enTitle','credit']) { $(id).textContent=data[id]; $(id).hidden=false; }
      $('sourcesHeading').textContent='책 소개와 목차';
    }
    if (pos===0) $('latest').setAttribute('aria-current','page');
    const matching=document.querySelector('.reading[data-no="'+no+'"]');
    if (matching) {
      matching.setAttribute('aria-current','page');
      const purchase=matching.parentElement.querySelector('.buy');
      if (book && purchase) $('response').after(purchase.cloneNode(true));
    }
    renderText(data,$('sections'),$('sources'),$('fine'));
    if(rows[pos+1]) $('turn').append(link('← '+rows[pos+1].no+'호 읽기',permalink(rows[pos+1].no)));
    $('turn').append(link('지난호 보기','#archive'));
    if(pos>0) $('turn').append(link(rows[pos-1].no+'호 읽기 →',permalink(rows[pos-1].no)));
    $('share').onclick=async()=>{
      try {
        if (navigator.share) {
          await navigator.share({title:document.title,text:document.title,url:full});
        } else {
          await navigator.clipboard.writeText(full);
          $('response').textContent='이 호의 주소를 복사했습니다.';
        }
      } catch(err) {
        if(err.name!=='AbortError') $('response').replaceChildren(link(full,full));
      }
    };
    $('loading').hidden=true;
    report.hidden=false;
  }
  async function start(){
    const rows=(await get('trustacademy/issues.json')).sort((a,b)=>b.no-a.no);
    const params=new URLSearchParams(location.search);
    const ix=params.has('issue')?rows.findIndex(r=>r.no===Number(params.get('issue'))):0;
    archive(rows,rows[ix]?.no);
    if(ix<0 || !rows[ix]) { $('loading').textContent='해당 호를 찾지 못했습니다. 아래 목록에서 선택해 주세요.'; return; }
    const data=await issue(rows[ix]);
    show(data,rows,ix);
    // Keep a shared issue uninterrupted. On the academy landing page the list follows the lead.
    if(!params.has('issue')){
      document.querySelector('#report .lead').after($('archive'));
      const read=link('본문 읽기 ↓','#topic');
      read.className='read-current';
      $('pdf').before(read);
    }
    if(['#archive','#books','#report','#curriculum','#topic'].includes(location.hash)) $(location.hash.slice(1)).scrollIntoView();
  }
  start().catch(()=>{ $('loading').textContent='본문을 불러오지 못했습니다. 아래 목록의 PDF로 읽어 주세요.'; });
})();
