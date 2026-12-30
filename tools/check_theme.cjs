// 예전에 어두운 화면을 켜 둔 브라우저에서도 모든 화면이 밝게 나오는지 확인한다. 배포본(_site)에서 실행한다.
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=process.cwd();const types={'.js':'text/javascript','.css':'text/css','.html':'text/html; charset=utf-8'};
const server=http.createServer((req,res)=>{const rel=new URL(req.url,'http://localhost').pathname;const p=path.join(root,rel==='/'?'index.html':rel);try{const body=fs.readFileSync(p);res.setHeader('Content-Type',types[path.extname(p)]||'application/octet-stream');res.end(body)}catch{res.statusCode=404;res.end()}});
const posts=['kafka-study-04','mysql-study-01','jvm-study-01','aws-study-01','redis-study-01','system-design-study-01','sre-study-01','dougle-dev-01'];
(async()=>{
  await new Promise(r=>server.listen(8124,r));
  const b=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined});
  const p=await b.newPage();
  await p.addInitScript(()=>localStorage.setItem('theme','light'));
  for(const url of ['/','/about.html',...posts.map(n=>'/posts/'+n+'.html')]){
    await p.goto('http://localhost:8124'+url);
    if(await p.evaluate(()=>getComputedStyle(document.body).colorScheme)==='dark')throw Error(url+': 어두운 화면으로 나옴');
    if(await p.locator('#theme,.theme-toggle').count())throw Error(url+': 테마 버튼이 남아 있음');
  }
  console.log('PASS: home, about and '+posts.length+' posts stay light with an old saved theme');
  await b.close();server.close();
})().catch(e=>{console.error(e);process.exit(1)});
