/* Common app-style mobile menu, shared by all public SLB pages. */
(() => {
  'use strict';
  if (document.querySelector('.slb-app-nav') || !document.body) return;
  // SLB navigation artwork. Keep the silhouette stable between the thin and
  // solid states. Small coloured faces echo the two blues in the wordmark.
  const body = 'fill="var(--slb-paper, #fff)"';
  const tint = 'fill="var(--slb-tint, #c8e8fb)"';
  const accent = 'stroke="var(--slb-detail, #0976ac)"';
  const inset = 'stroke="var(--slb-inset, currentColor)"';
  const gem = 'fill="var(--slb-detail, #0976ac)" stroke="none"';
  const icons = {
    home: `<path ${body} d="M3.8 9.46V19.1c0 1 .8 1.9 1.9 1.9h12.6c1.1 0 1.9-.9 1.9-1.9v-9.64L12 2.6Z" stroke="none"/><path d="M3.8 9.46V19.1c0 1 .8 1.9 1.9 1.9h12.6c1.1 0 1.9-.9 1.9-1.9V9.46"/>
      <path ${tint} d="M9.3 21v-6a2.7 2.7 0 1 1 5.4 0v6Z"/>
      <path d="m1.9 11.1 8.8-7.6a2 2 0 0 1 2.6 0l8.8 7.6"/> `,
    education: `<path ${body} d="M5.2 10v6.4q0 1.1.9 1.7c3.7 2.4 8.1 2.4 11.8 0q.9-.6.9-1.7V10Z"/>
      <path ${tint} d="M1.5 8.5 11.1 4a2.2 2.2 0 0 1 1.8 0l9.6 4.5-9.6 4.6a2 2 0 0 1-1.8 0Z"/>
      <path ${accent} d="M21.9 9v5.8"/><circle ${gem} cx="21.9" cy="15.2" r="1.24"/>`,
    consulting: `<path d="M8.3 6.7V5c0-1.2.9-2 2-2h3.4c1.1 0 2 .8 2 2v1.7"/>
      <rect ${body} x="2.4" y="6.7" width="19.2" height="14.1" rx="2.8"/>
      <path ${tint} d="M2.4 10.6V9.5a2.8 2.8 0 0 1 2.8-2.8h13.6a2.8 2.8 0 0 1 2.8 2.8v1.1c0 .9-.5 1.7-1.4 2a29.4 29.4 0 0 1-16.4 0 2.1 2.1 0 0 1-1.4-2Z"/>
      <rect x="10" y="12.1" width="4" height="3.7" rx="1" fill="#fff" stroke-width="1.5"/>`,
    research: `<path ${body} d="M10.6 20.8H5.8a2.5 2.5 0 0 1-2.5-2.5V5.2a2.5 2.5 0 0 1 2.5-2.5H16a2.5 2.5 0 0 1 2.5 2.5V10l-5 8.6Z" stroke="none"/>
      <path d="M10.6 20.8H5.8a2.5 2.5 0 0 1-2.5-2.5V5.2a2.5 2.5 0 0 1 2.5-2.5H16a2.5 2.5 0 0 1 2.5 2.5v3.5"/>
      <path ${inset} d="M7 7.2h7.7M7 11h3.1"/>
      <circle cx="15.8" cy="15.2" r="4.45" ${tint}/><path stroke-width="2.3" d="m19.1 18.5 3 3"/>`,
    projects: `<rect ${body} x="2.8" y="3.2" width="7.1" height="7.1" rx="1.95"/>
      <rect ${body} x="2.8" y="14" width="7.1" height="7.1" rx="1.95"/>
      <rect ${body} x="13.6" y="14" width="7.1" height="7.1" rx="1.95"/>
      <rect ${accent} ${tint} width="6.9" height="6.9" x="14" y="2.95" rx="1.7" transform="rotate(45 17.45 6.4)"/>`,
    lecture: `<rect ${body} x="2.6" y="4" width="18.8" height="13.2" rx="2.1"/><path d="M12 17.2V21m-4 0h8"/>
      <path ${accent} d="m6.5 12.7 3.6-3.5 3.1 2.4 4.3-4"/>`,
    daily: `<path ${body} d="M4 4.7a2 2 0 0 1 2-2h8.1L20 8.5v10.8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2Z"/>
      <path ${tint} d="M14 2.8v4.1c0 1 .7 1.8 1.7 1.8H20Z"/><path d="M8 12.5h8M8 16.7h5"/><path ${accent} d="M8 8.4h2"/>`,
    pen: `<path ${body} d="m3.1 20.9 1.7-6.5L16.2 3a1.8 1.8 0 0 1 2.6 0L21 5.2a1.8 1.8 0 0 1 0 2.6L9.6 19.2Z"/>
      <path ${tint} d="m13.7 5.5 2.5-2.5a1.8 1.8 0 0 1 2.6 0L21 5.2a1.8 1.8 0 0 1 0 2.6l-2.5 2.5Z"/><path d="m4.8 14.4 4.8 4.8"/>`,
    books: `<path ${body} d="M12 6C9.7 4.5 5.4 3.8 2.4 4.5V19c2.9-.6 6.9.1 9.6 1.5 2.7-1.4 6.7-2.1 9.6-1.5V4.5c-3-.7-7.3 0-9.6 1.5Z"/>
      <path d="M12 6v14.5"/><path ${accent} ${tint} stroke-width="1.35" d="M15.6 4.7v6.2l1.6-1.3 1.6.8V4.3Z"/>`,
    magazine: `<path ${body} d="M3 4h15v14.6c0 1.2.8 2.1 1.9 2.1H5.3c-1.3 0-2.3-1-2.3-2.3Z"/><path d="M21.5 7.3v11.5c0 1-.7 1.9-1.7 1.9M6.5 8h8M13 12h1.6M13 16.5h1.6"/>
      <rect x="6.3" y="11.6" width="4" height="5.2" rx=".65" ${tint} ${accent} stroke-width="1.3"/>`,
    media: `<rect x="8" y="2.3" width="8" height="13.1" rx="4" ${body}/><path ${tint} d="M8 10h8v1.3a4 4 0 0 1-8 0Z"/>
      <path d="M4.4 10.9a7.6 7.6 0 1 0 15.2 0M12 18.6v3M8.5 21.6h7"/>`,
    mail: `<rect x="2.1" y="4.6" width="19.8" height="14.8" rx="2.8" ${body}/>
      <path ${tint} d="M2.6 6a2.7 2.7 0 0 1 2.3-1.4h14.2A2.7 2.7 0 0 1 21.4 6l-8.1 6.6a2 2 0 0 1-2.6 0Z"/>`,
    folder: `<path ${tint} d="M2.2 15.8V6.2A2.2 2.2 0 0 1 4.4 4h4.2L11 6.5h8.2c1.4 0 2.6 1.1 2.6 2.5v6.8Z"/>
      <rect x="2.2" y="9.5" width="19.6" height="10.6" rx="2" ${body}/><path ${accent} d="M6.2 14h5.6"/>`,
    question: `<path ${body} d="M5 17.5a9.3 9.3 0 1 1 4.2 2.7l-6.1 1.2Z"/>
      <path ${accent} stroke-width="2" d="M9.1 9.1c.2-3.9 6-3.6 5.9-.2 0 2.5-3 2.1-3 4.3"/><circle ${gem} cx="12" cy="16.3" r="1.15"/>`,
    report: `<rect ${body} x="3.4" y="2.8" width="17.2" height="18.4" rx="2.4"/><path d="M7.4 7h9.2"/>
      <path ${accent} stroke-width="2.3" d="M7.8 16.7v-2.3m4.2 2.3v-4.3m4.2 4.3v-6.3"/>`,
    calendar: `<rect ${body} x="2.7" y="5" width="18.6" height="16" rx="2.4"/><path d="M7.6 2.6V7m8.8-4.4V7M2.8 10h18.4"/>
      <path ${accent} d="m8.5 15 2.4 2.2 4.6-4.5"/>`,
    library: `<path ${body} d="M2.3 4.1h4.5v16H2.3zM7 5.6h4.6v14.5H7Z"/>
      <path ${tint} d="m12.6 5 4.5-1.2 4.4 15.4-4.5 1.2Z"/><path d="M2.3 8H7m0 8.6h4.6"/>`,
    ai: `<path ${body} d="M14.5 16v-.8c0-2.6 2.8-3.3 2.8-7a6.5 6.5 0 1 0-13 0c0 3.7 2.9 4.4 2.9 7v.8Z" transform="translate(0 1)"/>
      <path d="M8.8 21h4.1M10.8 17v-5.9L8.7 9m2.1 2.1L13 9"/>
      <path ${tint} ${accent} stroke-width="1.3" d="M19.2 1.6c.3 2.6.9 3.3 3.5 3.8-2.6.6-3.2 1.2-3.5 3.9-.5-2.7-1.1-3.3-3.6-3.9 2.5-.5 3.1-1.2 3.6-3.8Z"/>`,
    venture: `<path ${body} d="m3 13.8 6.5-6.5 4.1 4.2 7.1-7.1M14.4 4.4h6.3v6.2"/>
      <path d="M4 20.5v-2.2M9.5 20.5v-6.2M15 20.5v-3.4"/><path ${accent} stroke-width="2.7" d="M20.5 20v-5.6"/>`,
    care: `<path ${body} d="M12 21S2.1 15.5 2.1 8.9a5.5 5.5 0 0 1 9.9-3.3 5.5 5.5 0 0 1 9.9 3.3C21.9 15.5 12 21 12 21Z"/>
      <path ${accent} stroke-width="2.3" d="M9.2 11.1h5.6M12 8.3v5.6"/>`,
    dialogue: `<path ${tint} d="M12 10h7.1a2.5 2.5 0 0 1 2.5 2.5v8.8l-4-2.6H12a2.5 2.5 0 0 1-2.5-2.5v-3.7A2.5 2.5 0 0 1 12 10Z"/>
      <path ${body} d="M5.1 3h9.1A2.8 2.8 0 0 1 17 5.8v5.3a2.8 2.8 0 0 1-2.8 2.8H7L2.3 17V5.8A2.8 2.8 0 0 1 5.1 3Z"/>
      <path ${accent} d="M6.4 7.1h6.4M6.4 10h3.8"/>`,
    trust: `<path ${body} d="m12 2.2 8.3 3.2v5.4c0 5.5-3.3 8.8-8.3 11-5-2.2-8.3-5.5-8.3-11V5.4Z"/>
      <path ${accent} stroke-width="2" d="m8.3 11.5 2.5 2.6 5.2-5.4"/>`,
    life: `<circle ${body} cx="12" cy="12" r="9.3"/><path ${tint} d="m7.5 16.5 2.7-6.3 6.3-2.7-2.7 6.3Z"/><path ${accent} d="m10.5 10.5 3 3"/>`,
    strategy: `<circle ${body} cx="10.9" cy="13.1" r="8.6"/><circle cx="10.9" cy="13.1" r="4.5"/><path ${accent} d="M10.9 13.1 17 7"/>
      <path ${tint} ${accent} d="M17 7V4.8l3-3V4h2.2l-3 3Z"/>`,
    marketing: `<path ${body} d="M8.8 15.5H5.5a3.8 3.8 0 0 1 0-7.6h3.3l9.3-4.8v17.2Z"/><path ${tint} d="m5.3 15.5 1.6 5.6h3.6l-1.7-5.6Z"/>
      <path d="M8.8 7.9v7.6"/><path ${accent} d="M21.2 9.6q1.4 2 0 4.1"/>`,
    manual: `<rect ${body} x="4.4" y="4.5" width="15.2" height="17" rx="2.2"/>
      <rect x="8" y="2.5" width="8" height="4.2" rx="1.3" ${tint}/><path ${accent} d="m8.5 13.2 2.4 2.4 4.8-5"/>`,
    forecast: `<path d="M2.8 3.9v14.5c0 1 .8 1.8 1.8 1.8h16.6M6 14.5l4.7-5.1 3.3 2.1"/>
      <path ${accent} d="m14 11.5 6.7-7.1" stroke-dasharray="1.5 3.1"/><circle cx="20" cy="5.1" r="2" ${tint} ${accent}/>`,
    customers: `<circle ${tint} cx="9" cy="7.8" r="4"/><path ${body} d="M2.2 20c0-3.6 2.7-6 6.8-6s6.8 2.4 6.8 6Z"/>
      <path d="M16 4.5c4.7.1 4.7 6.8 0 6.9m1.8 3.1c2.4.7 4 2.5 4 5.5h-2.3"/>`,
    app: `<rect ${body} x="5.4" y="2" width="13.2" height="20" rx="2.8"/><path d="M10.7 18.7h2.6"/>
      <rect ${tint} ${accent} stroke-width="1.45" x="9.1" y="7" width="5.8" height="5.8" rx="1.2" transform="rotate(45 12 9.9)"/>`,
    menu: `<path stroke-width="2.25" d="M2 7.4h20M9 16.6h13"/><path stroke-width="2.25" ${accent} d="M2 16.6h2.5"/>`,
    lock: `<path d="M7.2 10V7a4.8 4.8 0 0 1 9.6 0v3"/><rect x="4.2" y="10" width="15.6" height="11.2" rx="2.8" ${body}/><path ${accent} d="M12 14.2V17"/>`,
    next: '<path d="M3 12h17.5m-6.9-6.9 6.9 6.9-6.9 6.9"/>',
    external: '<path d="M5.4 18.6 18.6 5.4H8.1m10.5 0v10.5"/>',
    phone: `<path ${body} d="M6 2.9c1.7-.3 2.1 1 2.7 2.4L10 8.6l-2.3 2.3a13.1 13.1 0 0 0 5.4 5.4l2.3-2.3 3.3 1.3c1.5.6 2.8 1 2.4 2.7l-.4 1.8c-.2 1-1 1.7-2 1.6C10.1 20.5 3.5 13.9 2.6 5.3c-.1-1 .6-1.8 1.6-2Z"/><path ${accent} d="M14.6 3.2a8 8 0 0 1 6.2 6.2M14.5 7a4.4 4.4 0 0 1 2.5 2.5"/>`,
    download: '<path d="M12 2.5v12.3m-4.8-4.7 4.8 4.8 4.8-4.8M3.4 14.6v3.6c0 1.4 1 2.6 2.5 2.6h12.2c1.5 0 2.5-1.2 2.5-2.6v-3.6"/>',
    share: '<path d="M12 15V2.6L7.5 7.1M12 2.6l4.5 4.5M7 10.5H5.8a2 2 0 0 0-2 2V19a2 2 0 0 0 2 2h12.4a2 2 0 0 0 2-2v-6.5a2 2 0 0 0-2-2H17"/>',
    copy: '<rect x="8" y="7.7" width="12.6" height="13.7" rx="2.5"/><path d="M4.1 16.2q-1-.5-1-2.2V5.2a2.4 2.4 0 0 1 2.4-2.4h8.4q1.5 0 2.1 1.2"/>',
    zoom: '<circle cx="10" cy="10" r="7.4"/><path d="m15.5 15.5 5.8 5.8M7.2 10h5.6M10 7.2v5.6"/>',
    close: '<path d="m5.5 5.5 13 13M5.5 18.5l13-13"/>'
  };
  function icon(name){
    return '<svg class="slb-mark" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>';
  }
  const mainItems = [
    ['home','홈','index.html','홈'],
    ['education','교육','education.html','교육 과정'],
    ['consulting','컨설팅','consulting.html','사업 컨설팅'],
    ['media','강연·언론','lecture.html','강연 현장·출연 동영상·언론 기고'],
    ['research','리서치','daily.html','데일리 리서치'],
    ['projects','프로젝트','index.html?v=20261226-nadaum#senior-projects','시니어프로젝트']
  ];
  const route = () => location.pathname.split('/').pop() || 'index.html';
  const isHome = () => route() === 'index.html';
  function active(){
    const name=route();
    if(isHome())return location.hash==='#senior-projects'?'projects':'home';
    if(name==='education.html'||name==='insight-cards.html')return 'education';
    if(/^(lecture|media)\.html$/.test(name))return 'media';
    if(/^(consulting|services)\.html$/.test(name))return 'consulting';
    if(/^(daily(?:-\d+)?|thought-[\w-]+|blog(?:-[\w-]+)?|publication|magazine)\.html$/.test(name))return 'research';
    if(/^(agetech(?:-\d+)?|seniormice|nadaum|seniorcare(?:-\d+)?|seniorfinance(?:-\d+)?|welldying(?:-\d+)?|trustacademy)\.html$/.test(name))return 'projects';
    return '';
  }
  const menu=document.createElement('nav');
  menu.className='slb-app-nav';menu.setAttribute('aria-label','하단 바로가기');
  const inner=document.createElement('div');inner.className='slb-app-inner';
  inner.style.gridTemplateColumns='repeat('+mainItems.length+',minmax(0,1fr))';
  for(const [name,label,href,full] of mainItems){
    const a=document.createElement('a');a.href=href;a.dataset.tab=name;
    a.setAttribute('aria-label',full);
    a.innerHTML=icon(name)+'<span>'+label+'</span>';
    if(name==='media')a.querySelector('span').style.fontSize='clamp(11px,2.85vw,13px)';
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
  // Reuse the same artwork in old and new issues. Match stable destinations
  // instead of link text or order. The original inline SVG remains the fallback.
  const artwork = new Map(Object.entries({
    'education.html':'education','consulting.html':'consulting','lecture.html':'lecture',
    'daily.html':'daily','daily.html#project-research':'daily','blog.html':'books','#blog':'books','#project-research':'research','briefings/index.html':'report','daily.html#thoughts':'pen','#senior-projects':'projects',
    'publication.html':'books','magazine.html':'magazine','media.html':'media','contact.html':'mail',
    '#thoughts':'pen','#th-archive':'folder','#briefing':'question','#brief':'report',
    '#archive':'calendar','#shelf':'library',
    '#course-model-ai':'ai','#course-model-business':'venture','#course-model-lifecare':'care',
    '#course-model-marketing':'dialogue','#course-model-trust':'trust','#course-model-lifelog':'life',
    '#consulting-strategy':'strategy','#consulting-marketing':'marketing','#consulting-manual':'manual',
    '#consulting-demand':'forecast','#consulting-crm':'customers','#consulting-app':'app'
  }));
  function draw(svg,name) {
    if(!svg || !Object.prototype.hasOwnProperty.call(icons,name)) return;
    svg.setAttribute('viewBox','0 0 24 24');
    if(!svg.hasAttribute('stroke-width'))svg.setAttribute('stroke-width','1.7');
    svg.setAttribute('fill','none');
    svg.setAttribute('stroke','currentColor');
    svg.setAttribute('stroke-linecap','round');
    svg.setAttribute('stroke-linejoin','round');
    svg.setAttribute('focusable','false');
    svg.classList.add('slb-mark');
    // Only local SVG literals enter the document.
    svg.innerHTML=icons[name];
  }
  for(const svg of document.querySelectorAll('.slb-dashboard-symbol svg,.slb-type-icon svg,.course-overview-icon svg')){
    const link=svg.closest('a');
    if(link)draw(svg,artwork.get(link.getAttribute('href')));
  }
  for(const card of document.querySelectorAll('.course-model-card[id]')){
    draw(card.querySelector('.course-model-symbol svg'),artwork.get('#'+card.id));
  }
  draw(document.querySelector('#th-heading svg'),'pen');
  draw(document.querySelector('#home-service-education-title svg'),'education');
  draw(document.querySelector('#home-service-consulting-title svg'),'consulting');

  // Update only the artwork, leaving the focus, labels and events on their
  // original controls. Do not touch embedded charts, logos or article media.
  const tools = {
    menu:'.mobile-menu summary',
    lock:'.sp-admin, .sp-private',
    next:'.th-home-go, .daily-entry-link, .slb-project-entry, .th-next, .th-latest, .dt-books a, .dt-pick, .dt-return a',
    external:'.dt-original, .th-channel, .th-actions a[target="_blank"]',
    mail:'#slb-compose, .lifelog-inquiry',
    phone:'.slb-phone',
    download:'#download, main a[download]',
    share:'[data-share], [data-th-share], [data-native], #share',
    copy:'.dt [data-copy]',
    zoom:'.th-art, .dt .zoom',
    close:'[data-th-close], .dt dialog button[aria-label="이미지 닫기"]'
  };
  for (const [name,selector] of Object.entries(tools)) {
    for (const control of document.querySelectorAll(selector)) {
      draw(control.querySelector('svg'),name);
    }
  }

  // Compact, page-specific wayfinding on the content pages, not extra pages or fake tabs.
  const contextLinks={
    'education.html':[['교육 과정','#course-overview'],['워크숍 방식','#workshop-education'],['생활 리서치','#senior-lifestyle']],
    'consulting.html':[['현장 실증','#field-pilot'],['컨설팅 방식','#advisory'],['결과물 사례','#consulting-examples']],
    'lecture.html':[['강연 현장','#lecture-field-records'],['출연 동영상','#youtube'],['언론·기고','media.html']],
    'publication.html':[['시니어트렌드 2027','#research-trend-2027'],['한 장 리서치','#thought-research'],['생활리서치','#everyday-senior-life'],['리서치 매거진','magazine.html'],['교육·컨설팅 문의','contact.html']],
    'magazine.html':[['마케팅','#magazine-marketing'],['비즈니스','#magazine-business'],['시장의 빈틈','#magazine-gap-01'],['연구·저서','publication.html'],['교육·컨설팅 문의','contact.html']],
    'media.html':[['강연 현장','lecture.html#lecture-field-records'],['출연 동영상','lecture.html#youtube'],['연재 칼럼','#insnews-finance'],['2026년 기록','#year-2026'],['이전 기록','#year-2025']]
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
  // Research tab leads to the daily hub; keep research books and magazine one tap away.
  const dailyGrid=document.querySelector('.dt .slb-research-grid');
  if(dailyGrid&&/^daily(?:-\d+)?\.html$/.test(route())){
    const nav=document.createElement('nav');nav.className='slb-context-nav slb-research-shortcuts';nav.setAttribute('aria-label','연구·저서 및 매거진');
    nav.style.gridColumn='1/-1';nav.style.width='100%';nav.style.margin='0';
    for(const [label,href] of [['단상 모아보기','#th-archive'],['연구 서가','#shelf'],['연구·저서','publication.html'],['리서치 매거진','magazine.html']]){
      const a=document.createElement('a');a.href=href;a.textContent=label;nav.append(a);
    }
    dailyGrid.after(nav);
  }
  if(/^(agetech(?:-\d+)?|seniormice|nadaum|seniorcare(?:-\d+)?|seniorfinance(?:-\d+)?|welldying(?:-\d+)?)\.html$/.test(route())){
    document.body.classList.add('slb-project-page');
  }
  // A single quiet inquiry route on long editorial/project pages.
  const researchPage=/^(daily(?:-\d+)?|thought-[\w-]+|blog(?:-[\w-]+)?|publication|magazine|media|agetech(?:-\d+)?|seniormice|nadaum|seniorcare(?:-\d+)?|seniorfinance(?:-\d+)?|welldying(?:-\d+)?)\.html$/.test(route());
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
