document.querySelectorAll('article table').forEach(table=>{const wrap=document.createElement('div');wrap.className='table-scroll';table.before(wrap);wrap.append(table)});
const questions=[...document.querySelectorAll('article > details.extension > details.question')];
if(questions.length){const bar=document.createElement('div');bar.className='qa-tools';for(const [text,open]of [['본문 답변 펼치기',true],['본문 답변 접기',false]]){const b=document.createElement('button');b.type='button';b.textContent=text;b.onclick=()=>questions.forEach(q=>q.open=open);bar.append(b)}questions[0].before(bar)}

function revealJvmSection(){
  const target=document.getElementById(location.hash.slice(1));
  if(!target)return;
  for(let el=target;el;el=el.parentElement){
    if(el.tagName==='DETAILS')el.open=true;
  }
  target.scrollIntoView();
}
window.addEventListener('hashchange',revealJvmSection);
document.querySelectorAll('.shortcuts a, .companion a').forEach(a=>a.addEventListener('click',()=>{
  if(a.hash===location.hash)revealJvmSection();
}));
revealJvmSection();
