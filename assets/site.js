(()=>{let mode;try{mode=localStorage.getItem('sphilatz-theme')}catch(e){}if(!mode)mode=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';function theme(m){document.documentElement.dataset.theme=m;document.querySelectorAll('[data-theme-toggle]').forEach(b=>{b.textContent=m==='dark'?'☀ 라이트':'◐ 다크';b.setAttribute('aria-pressed',String(m==='dark'))});try{localStorage.setItem('sphilatz-theme',m)}catch(e){}}theme(mode);document.querySelectorAll('[data-theme-toggle]').forEach(b=>b.addEventListener('click',()=>theme(document.documentElement.dataset.theme==='dark'?'light':'dark')));const q=document.querySelector('#album-search'),sort=document.querySelector('#album-sort'),list=document.querySelector('#album-list');if(q&&sort&&list){const cards=[...list.children];function apply(){const term=q.value.trim().toLowerCase();cards.sort((a,b)=>sort.value==='old'?+a.dataset.n-+b.dataset.n:+b.dataset.n-+a.dataset.n);let count=0;cards.forEach(c=>{c.hidden=!c.dataset.search.toLowerCase().includes(term);if(!c.hidden)count++;list.append(c)});document.querySelector('#result-count').textContent=count+' / '+cards.length+' albums';}q.addEventListener('input',apply);sort.addEventListener('change',apply);apply()}})();

/* SPHILATZ navigation v4 — keep original page content unchanged. */
(()=>{
  const main=document.querySelector('main.wrap');
  const tabs=main?.querySelector('nav.tabs');
  const hero=main?.querySelector('.album-hero');
  if(!main||!tabs||!hero||document.querySelector('.album-toc'))return;
  const originalLinks=[...tabs.querySelectorAll('a[href^="#"]')];
  const labels=new Map(originalLinks.map(a=>[a.getAttribute('href').slice(1),a.textContent.trim()]));
  const sections=[...main.querySelectorAll(':scope > section.panel[id]')];
  if(!sections.length)return;
  const el=(tag,cls,txt)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(txt)n.textContent=txt;return n};
  const toc=el('nav','album-toc');toc.setAttribute('aria-label','앨범 목차');
  const toggle=el('button','album-toc-toggle','☰ 목차');toggle.type='button';toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls','album-toc-body');
  const body=el('div','album-toc-body');body.id='album-toc-body';body.append(el('div','album-toc-label','CONTENTS / 목차'));
  const links=sections.map(s=>{const a=el('a','',labels.get(s.id)||s.querySelector('h2')?.textContent.trim()||s.id);a.href='#'+s.id;body.append(a);return a});
  const top=el('a','toc-top','↑ 맨 위로');top.href='#';body.append(top);toc.append(toggle,body);document.body.append(toc);document.body.classList.add('album-toc-ready');
  const narrow=matchMedia('(max-width:1439px)');
  function setOpen(open){toc.classList.toggle('is-open',open);toggle.setAttribute('aria-expanded',String(open));toggle.textContent=open?'✕ 목차 닫기':'☰ 목차'}
  toggle.addEventListener('click',()=>setOpen(!toc.classList.contains('is-open')));
  const behavior=()=>matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth';
  links.forEach((a,i)=>a.addEventListener('click',e=>{e.preventDefault();if(narrow.matches)setOpen(false);history.replaceState(null,'','#'+sections[i].id);sections[i].scrollIntoView({behavior:behavior(),block:'start'});}));
  top.addEventListener('click',e=>{e.preventDefault();setOpen(false);history.replaceState(null,'',location.pathname+location.search);window.scrollTo({top:0,behavior:behavior()})});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&toc.classList.contains('is-open')){setOpen(false);toggle.focus()}});
  document.addEventListener('pointerdown',e=>{if(narrow.matches&&toc.classList.contains('is-open')&&!toc.contains(e.target))setOpen(false)});
  let queued=false;
  function mark(){queued=false;let active=-1;for(let i=0;i<sections.length;i++){if(sections[i].getBoundingClientRect().top<=Math.min(120,innerHeight*.25))active=i;else break}if(window.scrollY+innerHeight>=document.documentElement.scrollHeight-3)active=sections.length-1;links.forEach((a,i)=>{if(i===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}
  const schedule=()=>{if(!queued){queued=true;requestAnimationFrame(mark)}};
  addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);mark();
  const editions={
    '05':{year:'2024',name:'空の飛び方',image:'https://spitz-web.com/wp/wp-content/uploads/spz_soratobi_Hcase_cover.jpg',source:'https://spitz-web.com/news/7498/'},
    '06':{year:'2025',name:'ハチミツ',image:'https://spitz-web.com/wp/wp-content/uploads/spz_hachimitsu_CD_cover_A.jpg',source:'https://spitz-web.com/discography/album-19/'}
  };
  const n=hero.querySelector('.eyebrow')?.textContent.match(/(?:ORIGINAL|STUDIO) ALBUM\s+(\d+)/i)?.[1];
  const ed=editions[n?.padStart(2,'0')];const cover=hero.querySelector(':scope > .cover');
  if(!ed||!cover)return;
  const stack=el('div','album-cover-stack');cover.before(stack);stack.append(cover);
  const detail=el('details','anniversary-cover');detail.append(el('summary','','30주년 기념반 재킷 보기'));
  const fig=el('figure');const img=el('img');img.alt=ed.name+' 30th Anniversary Edition 공식 재킷';img.hidden=true;img.decoding='async';img.referrerPolicy='no-referrer';
  const status=el('p','muted','');status.hidden=true;
  const cap=el('figcaption','',ed.year+' · 30th Anniversary Edition');
  const imageLink=el('a','','공식 이미지 열기');imageLink.href=ed.image;imageLink.target='_blank';imageLink.rel='noopener noreferrer';
  const source=el('a','','공식 발매 자료');source.href=ed.source;source.target='_blank';source.rel='noopener noreferrer';
  cap.append(document.createElement('br'),imageLink,document.createTextNode(' · '),source);
  img.addEventListener('load',()=>{img.hidden=false;status.hidden=true});img.addEventListener('error',()=>{img.hidden=true;status.hidden=false;status.textContent='이미지를 불러오지 못했습니다. 아래 공식 링크에서 확인할 수 있습니다.'});
  fig.append(img,status,cap);detail.append(fig);stack.append(detail);
  detail.addEventListener('toggle',()=>{detail.querySelector('summary').textContent=detail.open?'30주년 기념반 재킷 닫기':'30주년 기념반 재킷 보기';if(detail.open&&!img.hasAttribute('src')){status.hidden=false;status.textContent='공식 이미지를 불러오는 중…';img.src=ed.image}});
})();

/* SPHILATZ v4.1 — shared album artwork + Studio Album labels. */
(()=>{
  const script=document.currentScript;
  if(!script||!script.src)return;
  const root=new URL('covers/',script.src);
  document.querySelectorAll('.cover .covertext small, .album-hero .eyebrow').forEach(el=>{
    el.textContent=el.textContent.replace(/\bORIGINAL ALBUM(S?)\b/gi,(_,s)=>'STUDIO ALBUM'+s.toUpperCase());
  });
  document.querySelectorAll('#album-list .card .cover, .album-hero .cover').forEach(cover=>{
    const label=cover.querySelector('.covertext small')?.textContent||'';
    const raw=cover.closest('[data-n]')?.dataset.n || label.match(/(?:ORIGINAL|STUDIO) ALBUM\s*\/\s*(\d+)/i)?.[1] || document.querySelector('.album-hero .eyebrow')?.textContent.match(/(?:ORIGINAL|STUDIO) ALBUM\s+(\d+)/i)?.[1];
    if(!raw||!/^\d{1,2}$/.test(raw)||+raw<1||+raw>18)return;
    const number=String(raw).padStart(2,'0');
    let img=cover.querySelector('img[data-cover]');
    if(!img){img=document.createElement('img');img.dataset.cover='';cover.append(img);}
    img.alt=(cover.querySelector('.covertext span')?.textContent.trim()||'SPITZ '+number)+' 앨범 재킷';
    img.hidden=true;img.loading='eager';img.decoding='async';
    const show=()=>{img.hidden=!(img.complete&&img.naturalWidth>0)};
    img.addEventListener('load',show);img.addEventListener('error',()=>{img.hidden=true});
    img.src=new URL(number+'.jpg',root).href;
    show();
  });
})();
