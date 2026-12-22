/* Common app-style mobile menu, shared by all public SLB pages. */
(() => {
  'use strict';
  if (document.querySelector('.slb-app-nav') || !document.body) return;
  // Functional line icons use a consistent 24px viewBox.
  const icons = {
    home:'<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/>',
    education:'<path d="m2 9 10-5 10 5-10 5L2 9Zm4 2v6c4 3 8 3 12 0v-6M22 9v7"/>',
    consulting:'<rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13c6 2 12 2 18 0M10 13h4"/>',
    research:'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8.5 7h7M8.5 11h7M8.5 15h4M8.5 18h4"/>',
    projects:'<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    lecture:'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M12 16v5M8 21h8m-9-12 3 3 5-5"/>',
    essay:'<path d="M12 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v6M7 8h10M7 12h6M7 16h3"/><path d="m14 20 1-4 5-5 3 3-5 5z"/>',
    books:'<path d="M3 4h6a3 3 0 0 1 3 3v14a4 4 0 0 0-4-3H3zM21 4h-6a3 3 0 0 0-3 3v14a4 4 0 0 1 4-3h5z"/>',
    magazine:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h10M7 12h4v4H7zM14 12h3m-3 4h3"/>'
  };
  function icon(name){
    return '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>';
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
  // Secondary sections are convenient on the home screen without changing the editorial hero.
  const hero=document.querySelector('body.page-home .expert-hero');
  if(hero){
    const quick=document.createElement('nav');
    quick.className='slb-home-shortcuts';quick.setAttribute('aria-label','홈 주요 콘텐츠 바로가기');
    const items=[
      ['lecture','강연','lecture.html'],
      ['essay','최학희의 단상','daily.html#thoughts'],
      ['books','연구·저서','publication.html'],
      ['magazine','매거진','magazine.html']
    ];
    for(const [name,label,href] of items){
      const a=document.createElement('a');a.href=href;
      a.innerHTML='<span class="slb-shortcut-icon">'+icon(name)+'</span><span>'+label+'</span>';
      quick.append(a);
    }
    hero.after(quick);
  }
})();
