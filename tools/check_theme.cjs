// 홈에서 고른 테마가 글까지 이어지는지 확인한다. 배포본(_site)에서 실행한다.
const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const root=process.cwd();const types={'.js':'text/javascript','.css':'text/css','.html':'text/html; charset=utf-8'};
const server=http.createServer((req,res)=>{const rel=new URL(req.url,'http://localhost').pathname;const p=path.join(root,rel==='/'?'index.html':rel);try{const body=fs.readFileSync(p);res.setHeader('Content-Type',types[path.extname(p)]||'application/octet-stream');res.end(body)}catch{res.statusCode=404;res.end()}});
const posts=['kafka-study-04','mysql-study-01','jvm-study-01','aws-study-01','redis-study-01','system-design-study-01','sre-study-01','dougle-dev-01'];
(async()=>{
  await new Promise(r=>server.listen(8124,r));
  const b=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined});
  const p=await b.newPage();
  const isDark=()=>p.evaluate(()=>getComputedStyle(document.body).colorScheme==='dark');
  const expect=async(want,where)=>{if(await isDark()!==want)throw Error(where+': 어두운 화면 '+want+' 이어야 함')};
  await p.goto('http://localhost:8124/');await expect(false,'홈 첫 화면');
  await p.click('#theme');await expect(true,'홈 전환');
  for(const name of posts){await p.goto('http://localhost:8124/posts/'+name+'.html');await expect(true,name)}
  await p.goto('http://localhost:8124/about.html');await expect(true,'소개 페이지');
  await p.click('.theme-toggle');await expect(false,'소개 페이지에서 전환');
  await p.goto('http://localhost:8124/');await expect(false,'홈으로 복귀');
  console.log('PASS: theme carries over between home and '+posts.length+' posts and the about page');
  await b.close();server.close();
})().catch(e=>{console.error(e);process.exit(1)});
