const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=process.cwd();const server=http.createServer((req,res)=>{const rel=new URL(req.url,'http://localhost').pathname;const p=path.join(root,rel==='/'?'index.html':rel);try{res.setHeader('Content-Type',p.endsWith('.js')?'text/javascript':p.endsWith('.css')?'text/css':'text/html; charset=utf-8');res.end(fs.readFileSync(p))}catch{res.statusCode=404;res.end()}});
(async()=>{await new Promise(r=>server.listen(8123,r));const b=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined,args:process.env.CHROME_PATH?['--no-sandbox','--disable-dev-shm-usage']:[]});const p=await b.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));const list=cat=>p.goto('http://localhost:8123/?category='+cat+'#archive');
for(const width of [1440,390]){await p.setViewportSize({width,height:960});await p.goto('http://localhost:8123/?category=all');for(const [cat,count] of [['kafka',35],['mysql',12],['jvm',17],['aws',23],['redis',31],['system-design',26],['douglas',6],['project',6],['suite',3],['inbound',23],['inventory',29],['purchase',30],['sre',44],['all',285]]){await list(cat);if(await p.locator('.post:visible').count()!==count)throw Error(cat+' count');const order=await p.locator('.post:visible').evaluateAll(xs=>xs.map(x=>[x.dataset.category,+x.dataset.order]));for(let i=1;i<order.length;i++)if(order[i][0]===order[i-1][0]&&order[i][1]<order[i-1][1])throw Error('order');}await p.fill('#search','zzzznonexistent');if(!await p.locator('#empty').isVisible())throw Error('empty');await p.fill('#search','');await list('mysql');await p.reload();if(await p.locator('.post:visible').count()!==12)throw Error('persist');if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('overflow '+width);await p.screenshot({path:'/tmp/categories-'+width+'.png',fullPage:false});}
for(const cat of ['kafka','mysql','jvm','aws','redis','system-design']){await p.goto('http://localhost:8123/posts/'+cat+'-study-01.html');if(await p.locator('body').getAttribute('data-series')!==cat)throw Error('series');await p.locator('.series-home').click();if(!p.url().includes('category='+cat))throw Error('return');}
for(const width of [390,1440]){
 await p.setViewportSize({width,height:960});
 await p.goto('http://localhost:8123/?category=system-design#archive');
 const cards=await p.locator('.post:visible').evaluateAll(xs=>xs.map(x=>x.getAttribute('href')));
 const expected=Array.from({length:26},(_,i)=>'posts/system-design-study-'+String(i).padStart(2,'0')+'.html');
 if(JSON.stringify(cards)!==JSON.stringify(expected))throw Error('system design archive order');
 await p.fill('#search',(await p.locator('.post[href="posts/system-design-study-01.html"] h3').textContent()).trim());
 if(await p.locator('.post:visible').count()!==1||await p.locator('.post:visible').first().getAttribute('href')!=='posts/system-design-study-01.html')throw Error('system design search');
 await p.goto('http://localhost:8123/posts/system-design-study-00.html');
 if(await p.locator('article ol li a').count()!==25)throw Error('system design map links');
 if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('system design map overflow '+width);
 for(const i of [1,5,11,18,25]){
  const n=String(i).padStart(2,'0');
  await p.locator('article ol li a[href="/posts/system-design-study-'+n+'.html"]').click();
  if(await p.locator('body').getAttribute('data-series')!=='system-design')throw Error('system design article identity '+n);
  if(!await p.locator('article pre').first().isVisible())throw Error('system design diagram '+n);
  if(await p.locator('article details').count()){
   const details=p.locator('article details').first();
   if(await details.getAttribute('open')===null){
    await details.locator('summary').first().focus();await p.keyboard.press('Enter');
    if(await details.getAttribute('open')===null)throw Error('system design keyboard '+n);
   }
  }
  await p.evaluate(()=>document.fonts.ready);
  const overflow=await p.evaluate(()=>({width:document.documentElement.scrollWidth,viewport:innerWidth,offenders:[...document.querySelectorAll('main *')].filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+0.5&&r.width>0}).slice(0,5).map(e=>({tag:e.tagName,className:String(e.className),right:e.getBoundingClientRect().right,text:e.textContent.trim().slice(0,100)}))}));
  if(overflow.width>overflow.viewport)throw Error('system design article overflow '+n+' '+width+' '+JSON.stringify(overflow));
  await p.locator('main a[href="/posts/system-design-study-00.html"]').first().click();
 }
}
for(const width of [390,1440]){
 await p.setViewportSize({width,height:960});
 await p.goto('http://localhost:8123/');
 const visible=()=>p.locator('.post:visible').count();
 const home=async why=>{if(await visible()!==12||await p.locator('.topic:visible').count()!==7||!await p.locator('#show-all').isVisible()||await p.locator('#category-description').isVisible())throw Error('home '+why+' '+width)};
 await home('first view');
 if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('home overflow '+width);
 for(const [cat,count] of [['douglas',6],['project',6],['suite',3],['inbound',23],['inventory',29],['purchase',30]]){if(width<821){if(await p.locator('#site-nav').isVisible())throw Error('mobile menu starts open');await p.click('#menu')}await p.click('.sidebar a[data-category-link="'+cat+'"]');if(width<821&&await p.locator('#site-nav').isVisible())throw Error('mobile menu stays open');if(await visible()!==count||!await p.locator('#category-description').isVisible())throw Error('sidebar series '+cat);await p.goBack();await home('back from '+cat)}
 const topics=await p.locator('.topic').evaluateAll(xs=>xs.map(x=>[x.dataset.categoryLink,parseInt(x.querySelector('.topic-count').textContent)]));
 for(const [cat,count] of topics){
  await p.click('.topic[data-category-link="'+cat+'"]');
  if(await visible()!==count||!p.url().endsWith('?category='+cat+'#archive')||await p.locator('.topic:visible').count())throw Error('topic '+cat);
  if(await p.evaluate(()=>document.activeElement.id)!=='list-title')throw Error('topic focus '+cat);
  await p.goBack();await home('back from '+cat);
 }
 await p.goForward();if(await visible()!==topics.at(-1)[1])throw Error('forward');
 await p.click('#topics-back');await home('topic list button');
 await p.click('#show-all a');if(await visible()!==285)throw Error('show all');
 await p.goto('http://localhost:8123/?category=unknown');await home('unknown category');
 await p.fill('#search',(await p.locator('.post[href="posts/system-design-study-01.html"] h3').textContent()).trim());if(await visible()!==1||await p.locator('.post:visible').first().getAttribute('href')!=='posts/system-design-study-01.html')throw Error('home search');
 await p.fill('#search','');await home('search cleared');
 // 검색은 고른 주제와 상관없이 전체 글에서 찾고, 주소로도 열리며, 지우면 보던 주제로 돌아간다
 await list('aws');await p.fill('#search','Kafka');
 const found=await visible();if(await p.locator('.post[data-category="kafka"]:visible').count()!==35||await p.locator('#list-title span').first().textContent()!=='검색 결과')throw Error('search across categories '+width);
 if(!await p.evaluate(()=>{const r=document.getElementById('search').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&r.width>120}))throw Error('search box out of sight '+width);
 await p.reload();if(await visible()!==found||await p.locator('#search').inputValue()!=='Kafka')throw Error('search URL '+width);
 await p.fill('#search','');if(await visible()!==23||p.url().includes('q='))throw Error('search cleared in category '+width);
 await p.fill('#search','Kafka');await p.click('#topics-back');await home('topic list from search');
 if(root.endsWith('/_site'))for(const page of ['posts/aws-study-01.html','about.html']){ // 이동 막대는 배포본에만 있다
  await p.goto('http://localhost:8123/'+page);await p.click('.site-bar-search input');
  const box=await p.locator('.site-bar-search').boundingBox();if(box.width<200||box.x<0||box.x+box.width>width)throw Error('site bar search box '+width);
  await p.keyboard.type('Kafka');await p.keyboard.press('Enter');await p.waitForURL('**/?q=Kafka#archive');
  if(await visible()!==found)throw Error('site bar search '+page+' '+width);
 }
}
console.log('PASS: home shows topic cards, and topics, show-all, search and back/forward open and close the list');
await p.goto('http://localhost:8123/?category=all');
const groups=()=>p.locator('.post-group:visible').evaluateAll(gs=>gs.map(g=>g.id+':'+[...g.querySelectorAll('.post:not([hidden])')].length));
for(const [cat,want] of [['all','experience:15,domain:82,notes:188'],['douglas','experience:6'],['project','experience:6'],['suite','experience:3'],['inbound','domain:23'],['inventory','domain:29'],['purchase','domain:30'],['sre','notes:44']]){await list(cat);const got=(await groups()).join();if(got!==want)throw Error('group '+cat+' '+got)}
console.log('PASS: experience posts come before study notes and empty groups are hidden');
console.log('PASS: system design archive, all map links, samples, keyboard and mobile width');
for(const [series,slug,size,repo,word,hit,linked=size,first=1] of [['project','dougle-dev',6,'dougle','Haiku',2],['douglas','douglas-dev',6,'douglas-ai','토론하면 답이',2],['suite','suite-dev',3,'ai-suite','심볼릭',0,1],['inbound','inbound-domain',23,'','발주번호',0,0,0],['inventory','inventory-domain',29,'','가용수량',1,0],['purchase','purchase-domain',30,'','판매예상일수',1,0]]) // linked: 저장소 링크가 있어야 하는 앞쪽 글 수, first: 첫 글 번호
for(const width of [390,1440]){
 await p.setViewportSize({width,height:960});
 await p.goto('http://localhost:8123/?category='+series+'#archive');
 const expected=Array.from({length:size},(_,i)=>'posts/'+slug+'-'+String(i+first).padStart(2,'0')+'.html');
 const found=await p.locator('.post:visible').evaluateAll(xs=>xs.map(x=>x.getAttribute('href')));
 if(JSON.stringify(found)!==JSON.stringify(expected))throw Error(slug+' archive order');
 await p.fill('#search',(await p.locator('.post[href="'+expected[hit]+'"] h3').textContent()).trim());
 if(await p.locator('.post:visible').count()!==1||await p.locator('.post:visible').getAttribute('href')!==expected[hit])throw Error(slug+' search');
 await p.fill('#search','');
 await p.locator('.post:visible').first().click();
 for(let i=0;i<expected.length;i++){
  await p.waitForURL('**/'+expected[i],{waitUntil:'domcontentloaded'});
  if(!p.url().endsWith('/'+expected[i])||await p.locator('body').getAttribute('data-series')!==series)throw Error(slug+' page '+i);
  if(await p.locator('article p').count()<3||(i<linked&&await p.locator('article a[href*="github.com/thisisnew/'+repo+'"]').count()<1))throw Error(slug+' article '+i);
  if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error(slug+' overflow '+width+'/'+i);
  if(i>0&&await p.locator('.dougle-nav a[rel="prev"]').getAttribute('href')!=='/'+expected[i-1])throw Error(slug+' prev '+i);
  if(i<expected.length-1)await p.locator('.dougle-nav a[rel="next"]').click();
  else if(await p.locator('.dougle-nav a[rel="next"]').count()!==0)throw Error(slug+' last');
 }
 await p.locator('.dougle-nav a', {hasText:'연재 목록'}).click();
 await p.waitForURL(u=>u.searchParams.get('category')===series,{waitUntil:'load'}); // 목록을 거르는 스크립트가 돈 뒤에 센다
 if(!p.url().includes('category='+series)||await p.locator('.post:visible').count()!==size)throw Error(slug+' return');
}
console.log('PASS: all dev-log archives, search, every lesson, previous/next and return at two widths');
// Reproduce the reader's actual archive-card click, not only direct article URLs.
for(const width of [1440,390]){
 await p.setViewportSize({width,height:960});
 for(const [category,slug] of [['kafka','kafka-study-05'],['redis','redis-study-22'],['mysql','mysql-study-06'],['jvm','jvm-study-01'],['aws','aws-study-18'],['system-design','system-design-study-01'],['sre','sre-study-01'],['project','dougle-dev-01'],['douglas','douglas-dev-01'],['suite','suite-dev-01'],['inbound','inbound-domain-01'],['inventory','inventory-domain-01'],['purchase','purchase-domain-01']]){
  await p.goto('http://localhost:8123/?category='+category+'#archive');
  const card=p.locator('.post:visible[href="posts/'+slug+'.html"]');
  const title=(await card.locator('h3').textContent()).trim();
  const summary=(await card.locator('p').textContent()).trim();
  await card.click();
  await p.waitForURL('**/posts/'+slug+'.html');
  if((await p.locator('h1').textContent()).trim()!==title)throw Error('archive clicked title mismatch: '+category+' '+slug);
  if(await p.locator('meta[name="description"]').getAttribute('content')!==summary)throw Error('archive clicked summary mismatch: '+category+' '+slug);
  if(!(await p.title()).includes(title))throw Error('archive clicked browser title mismatch: '+category+' '+slug);
 }
}
console.log('PASS: all thirteen categories archive card clicks agree with article title, browser title and summary on desktop and mobile');
await require('./check_kafka_course.cjs').checkKafkaCourse(p,'http://localhost:8123',!root.endsWith('/_site'));
if(errors.length)throw Error(errors.join('\n'));console.log('PASS: desktop/mobile category counts, numeric order, search, URL restore, no overflow, article return links, no JS errors');await b.close();server.close()})().catch(e=>{console.error(e);process.exit(1)});
