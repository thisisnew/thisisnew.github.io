const {chromium}=require('playwright');
const {checkKafkaCourse}=require('./check_kafka_course.cjs');
const fs=require('fs'),http=require('http'),path=require('path');
const root=path.resolve(__dirname,'..');
const server=http.createServer((req,res)=>{
  let rel=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
  if(rel.endsWith('/'))rel+='index.html';
  const file=path.resolve(root,'.'+rel);
  if(!file.startsWith(root+path.sep)){res.statusCode=403;return res.end();}
  try{res.setHeader('Content-Type',file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.css')?'text/css':file.endsWith('.js')?'text/javascript':'application/octet-stream');res.end(fs.readFileSync(file));}
  catch{res.statusCode=404;res.end('Missing');}
});
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||process.env.CHROME_EXECUTABLE||undefined,args:['--no-sandbox']});
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 const checks=await checkKafkaCourse(page,'http://127.0.0.1:'+server.address().port,true);
 if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync(path.join(root,'learning/kafka/course-browser-checks.json'),JSON.stringify({checks,errors},null,2));
 await browser.close();server.close();
})().catch(e=>{console.error(e);process.exit(1)});
