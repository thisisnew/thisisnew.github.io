'use strict';
// Check study visuals on every built article at desktop and phone widths.
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path'),http=require('http');
const root=path.resolve(__dirname,'../_site');
const pages=fs.readdirSync(path.join(root,'posts')).filter(x=>x.endsWith('.html')).sort();
const mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.svg':'image/svg+xml','.png':'image/png'};
const server=http.createServer((req,res)=>{
 try{
  const rel=decodeURIComponent(new URL(req.url,'http://localhost').pathname).replace(/^\/+/, '');
  const file=path.resolve(root,rel||'index.html');
  if(file!==root&&!file.startsWith(root+path.sep))throw Error('bad path');
  res.setHeader('Content-Type',mime[path.extname(file)]||'application/octet-stream');
  res.end(fs.readFileSync(file));
 }catch(e){res.statusCode=404;res.end('Missing')}
});
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const failures=[];const rows=[];let cursor=0;
 const sample=new Set(['redis-study-05.html','kafka-study-01.html','mysql-study-01.html','jvm-study-01.html','aws-study-01.html','sre-study-01.html','system-design-study-01.html','inbound-domain-01.html','inventory-domain-01.html','purchase-domain-01.html','dougle-dev-01.html','douglas-dev-01.html','suite-dev-01.html']);
 const screenshots=path.resolve(__dirname,'../study-visual-screenshots');fs.mkdirSync(screenshots,{recursive:true});
 async function worker(){
  const page=await browser.newPage({viewport:{width:1440,height:960}});
  await page.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():r.abort());
  let jsErrors=[];page.on('pageerror',e=>jsErrors.push(e.message));
  while(cursor<pages.length){
   const file=pages[cursor++];let issues=[];jsErrors=[];
   try{
    await page.goto(origin+'/posts/'+file,{waitUntil:'domcontentloaded',timeout:30000});
    const figures=page.locator('figure.study-visual,figure.ib-fig');
    const count=await figures.count();
    const summary=page.locator('.study-summary li');
    if(count<1||await summary.count()<2)throw Error('missing article diagram or bullet summary');
    if(/^(jvm-study-|system-design-study-|sre-|aws-study-|mysql-study-|dougle-dev-|douglas-dev-|suite-dev-)/.test(file)&&await page.locator('figure.study-visual:visible').count()<1)
      throw Error('no diagram in the initial reading');
    if(/^(inbound|inventory|purchase)-domain-/.test(file)){
      if(await page.locator('figure.ib-fig:visible,figure.study-visual:visible').count()<1)
        throw Error('no core business-flow diagram in the initial reading');
      const optional=page.locator('details.domain-optional');
      if(await page.locator('details.domain-optional[open]').count())throw Error('domain reference must start folded');
      if(/^(inbound|inventory|purchase)-domain-01\.html$/.test(file)&&await optional.count()){
        const branch=optional.first();
        await branch.locator(':scope > summary').click();
        if(!await branch.evaluate(d=>d.open))throw Error('domain details cannot open');
        await branch.locator(':scope > summary').click();
        if(await branch.evaluate(d=>d.open))throw Error('domain details cannot close');
      }
    }
    if(file.startsWith('sre-')){
      const outputState=await page.evaluate(()=>[...document.querySelectorAll('main article output')].map(e=>e.textContent.trim()));
      if(outputState.some(t=>!t))throw Error('SRE calculator failed to initialize');
      // A real input event must recalculate the canary's failure rate, even inside a disclosure.
      if(file==='sre-study-17.html'){
        const actual=await page.evaluate(()=>{
          const inputs=[...document.querySelectorAll('main article input')],out=document.querySelector('main article output');
          if(inputs.length!==2||!out)return '';
          const prev=inputs.map(i=>i.value);
          inputs[0].value='1000';inputs[1].value='30';inputs[1].dispatchEvent(new Event('input',{bubbles:true}));
          const answer=out.textContent;inputs.forEach((i,n)=>i.value=prev[n]);inputs[1].dispatchEvent(new Event('input',{bubbles:true}));
          return answer;
        });
        if(!actual.includes('3.00%')||!actual.includes('0.030%'))throw Error('SRE canary calculator result '+actual);
      }
      if(jsErrors.length)throw Error('SRE calculator/page JS errors '+jsErrors.join('; '));
    }
    // Expanded details can contain supplementary figures. Test their real layout too.
    await page.evaluate(()=>document.querySelectorAll('main details').forEach(d=>d.open=true));
    for(const width of [1440,390]){
     await page.setViewportSize({width,height:960});
     const result=await page.evaluate(()=>{
      const targets=[...document.querySelectorAll('.study-visual,.ib-fig,.study-visual .sv-node,.study-visual .sv-edge,.study-summary,.study-points')];
      const issues=targets.filter(x=>x.getBoundingClientRect().width===0||x.scrollWidth>x.clientWidth+2).map(x=>({class:x.className,width:x.clientWidth,actual:x.scrollWidth,text:(x.textContent||'').trim().slice(0,80)}));
      const visuallyStyled=[...document.querySelectorAll('figure.study-visual')].every(x=>getComputedStyle(x).borderTopWidth!=='0px'&&getComputedStyle(x).paddingTop!=='0px');
      return {issues,visuallyStyled,overflow:document.documentElement.scrollWidth>innerWidth+2};
     });
     if(result.issues.length||!result.visuallyStyled||result.overflow)issues.push({width,...result});
     if(sample.has(file)){await figures.first().screenshot({path:path.join(screenshots,file.replace('.html','')+'-'+width+'.png')});}
    }
    rows.push({file,figures:count,bullets:await summary.count(),checks:issues.length===0});
   }catch(e){issues.push({error:e.message})}
   if(issues.length)failures.push({file,issues});
  }
  await page.close();
 }
 await Promise.all(Array.from({length:4},()=>worker()));
 await browser.close();server.close();
 const report={articles:pages.length,tested:rows.length,figures:rows.reduce((a,x)=>a+x.figures,0),rows,failures};
 fs.writeFileSync(path.resolve(__dirname,'../study-visual-checks.json'),JSON.stringify(report,null,2));
 console.log(JSON.stringify({articles:report.articles,tested:report.tested,figures:report.figures,failures}));
 if(failures.length||rows.length!==pages.length)process.exitCode=1;
})().catch(e=>{console.error(e);server.close();process.exit(1)});
