/* 홈에서 고른 테마를 글에도 적용한다. 홈과 같은 저장값을 쓰며, body.light 가 어두운 화면이다. */
try{if(localStorage.getItem('theme')==='light')document.body.classList.add('light')}catch(e){}
document.addEventListener('DOMContentLoaded',()=>{
  const main=document.querySelector('main');
  if(!main)return;
  const button=document.createElement('button');
  button.type='button';button.className='theme-toggle';button.textContent='◐ Theme';
  button.setAttribute('aria-label','밝은 화면과 어두운 화면 바꾸기');
  button.addEventListener('click',()=>{
    const dark=document.body.classList.toggle('light');
    try{localStorage.setItem('theme',dark?'light':'dark')}catch(e){}
  });
  main.prepend(button);
});
