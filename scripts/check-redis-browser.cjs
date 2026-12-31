const {checkLessonAnswers}=require('./check-lesson-answers.cjs');
const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'..');
const server=http.createServer((req,res)=>{const rel=new URL(req.url,'http://localhost').pathname;const p=path.resolve(root,'.'+(rel==='/'?'/index.html':rel));if(!p.startsWith(root+path.sep)){res.statusCode=403;return res.end()}try{res.setHeader('Content-Type',p.endsWith('.js')?'text/javascript':p.endsWith('.css')?'text/css':p.endsWith('.json')?'application/json':'text/html; charset=utf-8');res.end(fs.readFileSync(p))}catch{res.statusCode=404;res.end()}});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;const b=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined,args:process.env.CHROME_PATH?['--no-sandbox','--disable-dev-shm-usage']:[]});const p=await b.newPage();const errors=[],rows=[];p.on('pageerror',e=>errors.push(e.message));
for(const width of [1440,390]){await p.setViewportSize({width,height:960});for(let n=0;n<=30;n++){await p.goto(origin+'/posts/redis-study-'+String(n).padStart(2,'0')+'.html');if(await p.locator('body').getAttribute('data-series')!=='redis')throw Error('series '+n);const lesson=p.locator('article > section[data-reading-version="course-v3"]');if(await lesson.count()!==1||await lesson.locator(':scope > h2[id^="lesson-"]').count()<4)throw Error('lesson hierarchy '+n);const jumps=lesson.locator('.redis-lesson-links a');if(await jumps.count()!==3||!await jumps.first().isVisible())throw Error('lesson navigation '+n);// Practice is intentionally collapsed by default. Exercise the actual navigation and close it again.
const lab=p.locator('article .redis-lab');
if(await lab.count()!==1||await lab.isVisible()||await lab.locator('.redis-lab-steps > li').count()<3)throw Error('optional worked example missing or initially open '+n);
await jumps.first().click();
if(new URL(p.url()).hash!=='#lesson-practice')throw Error('practice link '+n);
await lab.waitFor({state:'visible'});
const labDisclosure=lab.locator('xpath=ancestor::details[1]');
await labDisclosure.locator(':scope > summary').click();
if(await lab.isVisible())throw Error('practice did not close '+n);
await jumps.nth(1).click();
if(new URL(p.url()).hash!=='#lesson-check')throw Error('quiz link '+n);
// Some legacy diagrams duplicate the new visual and are deliberately in closed reference sections.
// Open them using the same controls as the reader, check their actual layout, then restore the initial state.
const diagram=p.locator('article .redis-diagram');
if(await diagram.count()!==1||await diagram.locator('li').count()<3)throw Error('diagram incomplete '+n);
let openedForDiagram=0;
while(!await diagram.isVisible()){
 const ancestors=diagram.locator('xpath=ancestor::details[not(@open)]');
 const num=await ancestors.count();let opened=false;
 for(let i=0;i<num;i++){
  const candidate=ancestors.nth(i);const summary=candidate.locator(':scope > summary');
  if(await summary.isVisible()){await summary.click();openedForDiagram++;opened=true;break;}
 }
 if(!opened)throw Error('diagram could not be disclosed '+n);
}
if(await diagram.evaluate(e=>e.scrollWidth>e.clientWidth+1))throw Error('diagram overflow '+n);
if(n===17||n===29)await diagram.screenshot({path:'/tmp/redis-diagram-'+n+'-'+width+'.png'});
// Locators with [not(@open)] reevaluate after clicking; close by the currently open ancestor's depth instead.
for(let i=openedForDiagram-1;i>=0;i--){
 const candidates=diagram.locator('xpath=ancestor::details[@open][1]');
 const count=await candidates.count();
 if(!count)throw Error('diagram disclosure unexpectedly closed '+n);
 await candidates.locator(':scope > summary').click();
}
const count=await checkLessonAnswers(p,'Redis '+width+'/'+n,1);const topic=p.locator('article > details.extension > details.redis-topic').first();if(await topic.count()!==1)throw Error('missing topic '+n);if(await topic.getAttribute('open')!==null)throw Error('topic initially open '+n);await topic.locator(':scope > summary').click();if(!await topic.locator(':scope > .redis-topic-body').isVisible())throw Error('topic body hidden '+n);await topic.locator(':scope > summary').click();if(await topic.locator(':scope > .redis-topic-body').isVisible())throw Error('topic did not close '+n);const anchor=await topic.locator('h2[id]').getAttribute('id');await p.evaluate(id=>location.hash=id,anchor);await p.waitForFunction(id=>document.getElementById(id).closest('details').open,anchor);if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error('overflow '+width+' '+n);rows.push({width,n,questions:count,expandCollapse:true,keyboard:true,topicExpandCollapse:true,topicAnchor:true,diagramVisible:true,workedExampleVisible:true,primaryLessonHierarchy:true,lessonNavigation:true,noHorizontalPageOverflow:true});if(n===1){await p.evaluate(()=>window.scrollTo(0,0));await p.screenshot({path:'/tmp/redis-'+width+'.png',fullPage:false});}}
await p.locator('.series-home').click();if(!p.url().includes('category=redis'))throw Error('return category');if(await p.locator('.post:visible').count()!==31)throw Error('Redis count');await p.fill('#search','zzzz-no-result-redis');if(!await p.locator('#empty').isVisible())throw Error('empty search');await p.fill('#search','');await p.reload();if(await p.locator('.post:visible').count()!==31)throw Error('reload');if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error('homepage overflow');}
if(errors.length)throw Error(errors.join('\n'));const result={checkedAt:new Date().toISOString(),scope:'31 Redis pages at desktop 1440 and mobile 390 CSS pixels: primary lesson hierarchy and navigation, diagram and optional worked example disclosure, Q&A and topic expand/collapse, Enter key, direct topic anchor, overflow; archive return/search/URL restore',errors,checks:rows};fs.writeFileSync(path.join(root,'learning/redis/browser-checks.json'),JSON.stringify(result,null,2)+'\n');console.log('PASS: 62 Redis desktop/mobile page checks plus category/search/navigation');await b.close();server.close();})().catch(e=>{console.error(e);process.exit(1)});
