/* Common app-style mobile menu, shared by all public SLB pages. */
(() => {
  'use strict';
  if (document.querySelector('.slb-app-nav') || !document.body) return;
  // Functional line icons use a consistent 24px viewBox.
  const icons = {
    home:'<path class="slb-plane" d="m3.2 10.2 8.8-7 8.8 7V20a1 1 0 0 1-1 1H15v-6a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v6H4.2a1 1 0 0 1-1-1Z"/><path d="m2 11.1 10-8 10 8"/>',
    education:'<path d="M5.5 10.5v6.2q6.5 5.3 13 0v-6.2M22 9v6"/><path class="slb-plane" d="m1.8 8.4 10.2-5 10.2 5-10.2 5Z"/>',
    consulting:'<path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><rect class="slb-plane" x="2.4" y="7" width="19.2" height="13.9" rx="2.7"/><path d="M2.5 11.5a23 23 0 0 0 19 0M11 13.7h2"/>',
    research:'<path class="slb-plane" d="M4.3 5A2.5 2.5 0 0 1 6.8 2.5h10.4A2.5 2.5 0 0 1 19.7 5v13.3a2.6 2.6 0 0 1-2.5 2.7H6.8a2.5 2.5 0 0 1-2.5-2.5Z"/><path d="M8 7h8M8 11h5.2M8 15h3.4"/><circle cx="16.7" cy="15.6" r="3" fill="white"/><path d="m19 18 3 3"/>',
    projects:'<rect class="slb-plane" x="3" y="3" width="7.3" height="7.3" rx="2.1"/><rect x="13.7" y="3" width="7.3" height="7.3" rx="2.1"/><rect x="3" y="13.7" width="7.3" height="7.3" rx="2.1"/><rect class="slb-plane" x="13.7" y="13.7" width="7.3" height="7.3" rx="2.1"/>',
    lecture:'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v5M8 21h8m-9-12 3 3 5-5"/>',
    essay:'<path d="M12 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v6M7 8h10M7 12h6M7 16h3"/><path d="m14 20 1-4 5-5 3 3-5 5z"/>',
    books:'<path d="M3 4h6a3 3 0 0 1 3 3v14a4 4 0 0 0-4-3H3zM21 4h-6a3 3 0 0 0-3 3v14a4 4 0 0 1 4-3h5z"/>',
    magazine:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h10M7 12h4v4H7zM14 12h3m-3 4h3"/>'
  };
  function icon(name){
    return '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>';
  }
  const mainItems = [
    ['home','홈','index.html','홈'],
    ['education','교육','education.html','교육 과정'],
    ['consulting','컨설팅','consulting.html','사업 컨설팅'],
    ['research','리서치','daily.html','데일리 리서치'],
    ['projects','프로젝트','index.html#senior-projects','시니어프로젝트']
  ];
  const route = () => location.pathname.split('/').pop() || 'index.html';
  const isHome = () => route() === 'index.html';
  function active(){
    const name=route();
    if(isHome())return location.hash==='#senior-projects'?'projects':'home';
    if(/^(education|lecture)\.html$/.test(name))return 'education';
    if(/^(consulting|services)\.html$/.test(name))return 'consulting';
    if(/^(daily(?:-\d+)?|thought-[\w-]+|publication|magazine|media)\.html$/.test(name))return 'research';
    if(/^(agetech(?:-\d+)?|seniorcare(?:-\d+)?|seniorfinance(?:-\d+)?|welldying(?:-\d+)?)\.html$/.test(name))return 'projects';
    return '';
  }
  const menu=document.createElement('nav');
  menu.className='slb-app-nav';menu.setAttribute('aria-label','하단 바로가기');
  const inner=document.createElement('div');inner.className='slb-app-inner';
  for(const [name,label,href,full] of mainItems){
    const a=document.createElement('a');a.href=href;a.dataset.tab=name;
    a.setAttribute('aria-label',full);
    a.innerHTML=icon(name)+'<span>'+label+'</span>';
    inner.append(a);
  }
  menu.append(inner);document.body.append(menu);
  document.body.classList.add('slb-mobile-ready');
  function update(){
    const current=active();
    for(const a of inner.querySelectorAll('a')) {
      if(a.dataset.tab===current)a.setAttribute('aria-current',current==='projects'&&isHome()?'location':'page');
      else a.removeAttribute('aria-current');
    }
  }
  update();
  addEventListener('hashchange',update);
  addEventListener('popstate',update);
  // Compact, page-specific wayfinding on the content pages, not extra pages or fake tabs.
  const contextLinks={
    'education.html':[['교육 과정','#course-overview'],['워크숍 방식','#workshop-education'],['생활 리서치','#senior-lifestyle']],
    'consulting.html':[['현장 실증','#field-pilot'],['컨설팅 방식','#advisory'],['결과물 사례','#consulting-examples']],
    'lecture.html':[['강연 현장','#lecture-field-records'],['출연 영상','#youtube']],
    'publication.html':[['시니어트렌드 2027','#research-trend-2027'],['한 장 리서치','#thought-research'],['생활리서치','#everyday-senior-life'],['교육·컨설팅 문의','contact.html']],
    'magazine.html':[['마케팅','#magazine-marketing'],['비즈니스','#magazine-business'],['시장의 빈틈','#magazine-gap-01'],['교육·컨설팅 문의','contact.html']],
    'media.html':[['연재 칼럼','#insnews-finance'],['2026년 기록','#year-2026'],['이전 기록','#year-2025']]
  };
  const entry=document.querySelector('.institutional main > .hero.simple');
  const links=contextLinks[route()];
  if(entry&&links&&!document.getElementById("consulting-types")){
    const nav=document.createElement('nav');
    nav.className='slb-context-nav';nav.setAttribute('aria-label','이 페이지의 주요 내용');
    for(const [label,href] of links){
      if(href.startsWith('#')&&!document.getElementById(href.slice(1)))continue;
      const link=document.createElement('a');link.href=href;link.textContent=label;
      if(href==='contact.html')link.className='slb-context-contact';
      nav.append(link);
    }
    entry.after(nav);
  }
  if(/^(agetech(?:-\d+)?|seniorcare(?:-\d+)?|seniorfinance(?:-\d+)?|welldying(?:-\d+)?)\.html$/.test(route())){
    document.body.classList.add('slb-project-page');
  }
  // A single quiet inquiry route on long editorial/project pages.
  const researchPage=/^(daily(?:-\d+)?|thought-[\w-]+|publication|magazine|media|agetech(?:-\d+)?|seniorcare(?:-\d+)?|seniorfinance(?:-\d+)?|welldying(?:-\d+)?)\.html$/.test(route());
  const main=document.querySelector('main');
  if(researchPage&&main&&!document.querySelector('.ask-service-end, .home-inquiry, #consult')){
    const inquiry=document.createElement('aside');
    inquiry.className='slb-research-contact';
    inquiry.setAttribute('aria-label','교육·컨설팅 문의');
    inquiry.innerHTML='<div><strong>우리 조직의 과제에 적용해 보세요.</strong><span>최학희의 기업·기관 맞춤 교육과 시니어 비즈니스 컨설팅</span></div><a href="contact.html">교육·컨설팅 문의 <span aria-hidden="true">→</span></a>';
    main.append(inquiry);
  }
  // Direct links to preserved home records still open their expandable sections.
  function openHomeAnchor(){
    if(!isHome()||!location.hash)return;
    let target;
    try{target=document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch(_){return}
    if(!target)return;
    let ancestor=target.parentElement,opened=false;
    while(ancestor){if(ancestor.tagName==='DETAILS'&&!ancestor.open){ancestor.open=true;opened=true}ancestor=ancestor.parentElement}
    if(opened)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
  }
  if(isHome()){openHomeAnchor();addEventListener('hashchange',openHomeAnchor)}
})();
