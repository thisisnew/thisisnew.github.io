const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=process.cwd();const server=http.createServer((req,res)=>{const rel=new URL(req.url,'http://localhost').pathname;const p=path.join(root,rel==='/'?'index.html':rel);try{res.setHeader('Content-Type',p.endsWith('.js')?'text/javascript':p.endsWith('.css')?'text/css':'text/html; charset=utf-8');res.end(fs.readFileSync(p))}catch{res.statusCode=404;res.end()}});
(async()=>{await new Promise(r=>server.listen(8123,r));const b=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined,args:process.env.CHROME_PATH?['--no-sandbox','--disable-dev-shm-usage']:[]});const p=await b.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
for(const width of [1440,390]){await p.setViewportSize({width,height:960});await p.goto('http://localhost:8123/');for(const [cat,count] of [['kafka',35],['mysql',12],['jvm',17],['aws',23],['redis',31],['system-design',26],['all',144]]){await p.click('[data-filter="'+cat+'"]');if(await p.locator('.post:visible').count()!==count)throw Error(cat+' count');const order=await p.locator('.post:visible').evaluateAll(xs=>xs.map(x=>[x.dataset.category,+x.dataset.order]));for(let i=1;i<order.length;i++)if(order[i][0]===order[i-1][0]&&order[i][1]<order[i-1][1])throw Error('order');}await p.fill('#search','zzzznonexistent');if(!await p.locator('#empty').isVisible())throw Error('empty');await p.fill('#search','');await p.click('[data-filter="mysql"]');await p.reload();if(await p.locator('.post:visible').count()!==12)throw Error('persist');if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('overflow '+width);await p.screenshot({path:'/tmp/categories-'+width+'.png',fullPage:false});}
for(const cat of ['kafka','mysql','jvm','aws','redis','system-design']){await p.goto('http://localhost:8123/posts/'+cat+'-study-01.html');if(await p.locator('body').getAttribute('data-series')!==cat)throw Error('series');await p.locator('.series-home').click();if(!p.url().includes('category='+cat))throw Error('return');}
for(const width of [390,1440]){
 await p.setViewportSize({width,height:960});
 await p.goto('http://localhost:8123/?category=system-design#archive');
 const cards=await p.locator('.post:visible').evaluateAll(xs=>xs.map(x=>x.getAttribute('href')));
 const expected=Array.from({length:26},(_,i)=>'posts/system-design-study-'+String(i).padStart(2,'0')+'.html');
 if(JSON.stringify(cards)!==JSON.stringify(expected))throw Error('system design archive order');
 await p.fill('#search','로드밸런서를 어디에');
 if(await p.locator('.post:visible').count()!==1)throw Error('system design search');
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
  if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('system design article overflow '+n+' '+width);
  await p.locator('main > a[href="/posts/system-design-study-00.html"]').click();
 }
}
console.log('PASS: system design archive, all map links, samples, keyboard and mobile width');
if(errors.length)throw Error(errors.join('\n'));console.log('PASS: desktop/mobile category counts, numeric order, search, URL restore, no overflow, article return links, no JS errors');await b.close();server.close()})().catch(e=>{console.error(e);process.exit(1)});
