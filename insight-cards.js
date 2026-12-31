(() => {
  'use strict';
  const cards = [...document.querySelectorAll('.ic-card')];
  const search = document.getElementById('ic-search');
  const filters = [...document.querySelectorAll('.ic-filter')];
  const status = document.getElementById('ic-count');
  const empty = document.getElementById('ic-empty');
  let theme = '';
  const normalized = s => String(s).normalize('NFKC').toLowerCase().replace(/\s+/g,'');
  function apply(){
    const q=normalized(search.value.trim());
    let hits=0;
    cards.forEach(c=>{const show=(!theme||c.dataset.theme===theme)&&normalized(c.textContent).includes(q);c.hidden=!show;if(show)hits++});
    status.textContent=hits+'개 카드 · 최신 단상 순';empty.hidden=hits>0;
  }
  search.addEventListener('input',apply);
  filters.forEach(b=>b.addEventListener('click',()=>{theme=b.dataset.filter;filters.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));apply()}));
  const palettes={'AI·일':['#386385','#eaf1f7'],'지역·신사업':['#267d73','#e4f2ec'],'생활·소비':['#9a632b','#f8efe0'],'돌봄·관계':['#855b73','#f3eaf0']};
  const ink='#123c3c',soft='#fdfbf5',brand='#246e64',muted='#506d65';
  const fontFamily='"Noto Sans KR",Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif';
  function round(ctx,x,y,w,h,r,color){ctx.fillStyle=color;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill()}
  function text(ctx,x,y,txt,size=28,bold=false,color=ink){ctx.fillStyle=color;ctx.font=(bold?'700 ':'400 ')+size+'px '+fontFamily;ctx.textAlign='left';ctx.textBaseline='top';ctx.fillText(txt,x,y)}
  function lines(ctx,x,y,value,maxWidth,size=28,bold=false,color=ink,leading=1.4,maxLines=8){
    ctx.font=(bold?'700 ':'400 ')+size+'px '+fontFamily;
    const chars=[...String(value)], out=[];let line='';
    for (const ch of chars) {
      if(ch==='\n'||(line&&ctx.measureText(line+ch).width>maxWidth)){out.push(line.trimEnd());line=ch==='\n'?'':ch.trimStart();}
      else line+=ch;
    }
    if(line)out.push(line.trimEnd());
    if(out.length>maxLines){let last=out[maxLines-1];while(last&&ctx.measureText(last+'…').width>maxWidth)last=last.slice(0,-1);out.length=maxLines;out[maxLines-1]=last+'…'}
    out.forEach((t,i)=>text(ctx,x,y+i*size*leading,t,size,bold,color));return y+out.length*size*leading;
  }
  function qr(ctx,m,x,y,size){
    if(!Array.isArray(m)||!m.length||!m.every(r=>typeof r==='string'&&r.length===m.length&&/^[01]+$/.test(r)))return false;
    const step=Math.floor(size/(m.length+8)),n=step*(m.length+8);
    ctx.fillStyle='#fff';ctx.fillRect(x,y,n,n);ctx.fillStyle='#142e2f';
    m.forEach((r,j)=>{[...r].forEach((v,i)=>{if(v==='1')ctx.fillRect(x+(i+4)*step,y+(j+4)*step,step,step)})});
    return true;
  }
  function pic(image){return new Promise(resolve=>{if(!image)return resolve(null);const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>resolve(null);im.src=image})}
  function contained(ctx,im,x,y,w,h,bg){
    ctx.fillStyle=bg;ctx.fillRect(x,y,w,h);
    const s=Math.min(w/im.naturalWidth,h/im.naturalHeight),iw=im.naturalWidth*s,ih=im.naturalHeight*s;ctx.drawImage(im,x+(w-iw)/2,y+(h-ih)/2,iw,ih)
  }
  function abstract(ctx,x,y,w,h,col,tint){
    ctx.fillStyle=tint;ctx.fillRect(x,y,w,h);
    const labels=['관찰','구상','검증','연결'];const bw=(w-84)/2,bh=(h-78)/2;
    labels.forEach((t,i)=>{const bx=x+30+(i%2)*(bw+24),by=y+28+Math.floor(i/2)*(bh+22);round(ctx,bx,by,bw,bh,18,i===3?col:'#FFFFFF');text(ctx,bx+28,by+bh/2-19,t,34,true,i===3?'#FFFFFF':col)});
  }
  async function generate(c){
    await document.fonts?.ready;
    const im=await pic(c.image),[accent,tint]=palettes[c.theme]||palettes['지역·신사업'];
    const cvs=document.createElement('canvas');cvs.width=cvs.height=1800;const ctx=cvs.getContext('2d');
    ctx.fillStyle='#e6eeeb';ctx.fillRect(0,0,1800,1800);
    text(ctx,100,64,'SLB / SENIOR INSIGHT CARDS',29,true,brand);text(ctx,98,111,'시니어 인사이트 카드',55,true,ink);
    text(ctx,1500,111,'NO. '+String(c.number).padStart(2,'0'),27,true,muted);
    // Front
    const x=110,y=220,w=1580,h=645;round(ctx,x+9,y+10,w,h,28,'#c8d8d3');round(ctx,x,y,w,h,28,soft);
    ctx.save();ctx.beginPath();ctx.roundRect(x,y,w,h,28);ctx.clip();
    if(im)contained(ctx,im,x,y,715,h,tint);else abstract(ctx,x,y,715,h,accent,tint);
    ctx.fillStyle=accent;ctx.fillRect(x+715,y,13,h);ctx.restore();
    const tx=x+780, max=w-845;
    text(ctx,tx,y+55,c.theme+' · '+c.date.replaceAll('-','.'),28,true,accent);
    let qY=lines(ctx,tx,y+118,c.question,max,50,true,ink,1.3,5);
    ctx.fillStyle=accent;ctx.fillRect(tx,Math.max(y+340,qY+14),90,5);
    lines(ctx,tx,Math.max(y+373,qY+45),'단상: '+c.title,max,29,false,muted,1.35,3);
    text(ctx,tx,y+h-95,'최학희 · 초고령사회 전환 전략',29,true,accent);
    text(ctx,x,y+h+18,'앞면 / 질문',24,true,brand);
    // Back
    const by=940,bh=675;round(ctx,x+9,by+10,w,bh,28,'#c8d8d3');round(ctx,x,by,w,bh,28,soft);
    text(ctx,x+53,by+42,c.theme+' · '+String(c.number).padStart(2,'0'),26,true,accent);
    const tY=lines(ctx,x+53,by+95,c.title,1474,45,true,ink,1.24,2);
    const rule=Math.max(by+163,tY+14);
    ctx.fillStyle='#cfded7';ctx.fillRect(x+53,rule,1474,3);
    let oy=rule+30;
    text(ctx,x+53,oy,'단상의 핵심',27,true,accent);oy=lines(ctx,x+53,oy+43,c.observation,1030,30,false,ink,1.42,5);
    oy+=20;text(ctx,x+53,oy,'관점',27,true,accent);
    lines(ctx,x+53,oy+43,c.insight,1030,30,false,ink,1.42,4);
    ctx.fillStyle='#cfded7';ctx.fillRect(x+1120,rule+30,3,bh-(rule-by)-100);
    let ry=rule+30;
    text(ctx,x+1160,ry,'함께 생각할 질문',26,true,accent);ry=lines(ctx,x+1160,ry+45,c.discussion,350,29,true,ink,1.35,5);
    qr(ctx,c.qr,x+1160,Math.min(by+420,ry+20),175);
    text(ctx,x+1350,Math.min(by+420,ry+20)+45,'원문 QR',24,true,accent);
    text(ctx,x+53,by+bh-56,'출처  최학희의 단상 · '+c.source+' · '+c.date,24,false,muted);
    text(ctx,x,by+bh+18,'뒷면 / 근거 · 관점 · 토론 질문',24,true,brand);
    text(ctx,100,1710,'© 2027 최학희 | 시니어라이프비즈니스',26,true,muted);
    text(ctx,1090,1710,'seniorlifebusiness.vercel.app',25,false,muted);
    return new Promise((resolve,reject)=>cvs.toBlob(b=>b?resolve(b):reject(Error('PNG')), 'image/png'));
  }
  const store=new Map();
  const data=fetch('insight-cards.json?v=1',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('data');return r.json()}).then(rows=>{
    if(!Array.isArray(rows))throw Error('data');for(const c of rows){if(!c||!String(c.id).match(/^(?:\d+|[a-z][a-z0-9-]*-\d{8})$/)||!cards.some(x=>x.dataset.id===String(c.id)))continue;store.set(String(c.id),c)}
    cards.forEach(el=>{const c=store.get(el.dataset.id);const cv=el.querySelector('.ic-qr');if(c&&cv)qr(cv.getContext('2d'),c.qr,0,0,123)});return store;
  }).catch(()=>null);
  cards.forEach(el=>{
    const details=el.querySelector('details');
    details.addEventListener('toggle',()=>{details.querySelector('summary').textContent=details.open?'뒷면 접기':'뒷면 보기 · 근거와 토론 질문'});
    const msg=el.querySelector('.ic-copy-state'), button=el.querySelector('[data-png]');
    button.addEventListener('click',async()=>{button.disabled=true;button.textContent='만드는 중…';msg.textContent='';
      try{await data;const c=store.get(el.dataset.id);if(!c)throw Error('data');const blob=await generate(c),url=URL.createObjectURL(blob);
        const prev=msg.querySelector('a');if(prev&&prev.dataset.blob)URL.revokeObjectURL(prev.dataset.blob);msg.replaceChildren();
        const a=document.createElement('a');a.href=url;a.dataset.blob=url;a.download='SLB_인사이트카드_'+c.date.replaceAll('-','')+'_'+c.id+'.png';a.textContent='PNG 다시 저장';msg.append(a);
        a.click();setTimeout(()=>{if(a.isConnected){a.removeAttribute('data-blob');a.remove();msg.textContent='PNG 저장 버튼을 누르면 다시 받을 수 있습니다.'}URL.revokeObjectURL(url)},300000);
      }catch{msg.textContent='카드를 만들지 못했습니다. 잠시 뒤 다시 시도해 주세요.'}finally{button.disabled=false;button.textContent='PNG 저장'}
    });
    el.querySelector('[data-share]').addEventListener('click',async()=>{const url='https://seniorlifebusiness.vercel.app/insight-cards.html#'+el.id, title=el.querySelector('h2').textContent;
      if(navigator.share){try{await navigator.share({title,url});return}catch(e){if(e.name==='AbortError')return}}
      try{await navigator.clipboard.writeText(url);msg.textContent='카드 링크를 복사했습니다.'}catch{const input=document.createElement('input');input.value=url;input.readOnly=true;input.setAttribute('aria-label','공유 주소');msg.replaceChildren(input);input.focus();input.select()}
    });
  });
  if(location.hash&&/^#card-[a-z0-9-]+$/.test(location.hash)){const el=document.getElementById(location.hash.slice(1));if(el){el.querySelector('details').open=true;el.scrollIntoView({block:'start'})}}
  apply();
})();
