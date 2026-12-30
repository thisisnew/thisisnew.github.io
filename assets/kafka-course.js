'use strict';
(() => {
  const main=document.querySelector('main');
  if (document.body.dataset.series!=='kafka'||!main)return;
  // Local fragment links must still work after moving the old material into folds.
  const revealHash=()=>{
    if (!location.hash) return;
    let id;
    try { id=decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target=document.getElementById(id);
    if(!target||!main.contains(target))return; // archive and global navigation are handled elsewhere
    let ancestor=target;
    let opened=false;
    while(ancestor && ancestor!==main){
      if(ancestor.tagName==='DETAILS'&&!ancestor.open){ancestor.open=true;opened=true;}
      ancestor=ancestor.parentElement;
    }
    // Shared reference IDs sit on a section containing its own expandable content.
    if (target.tagName==='SECTION' && !target.classList.contains('kafka-course-lesson')){
      const first=target.querySelector(':scope > details');
      if(first&&!first.open){first.open=true;opened=true;}
    }
    if(opened)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
  };
  main.querySelectorAll('[data-kafka-answers]').forEach(button=>{
    button.addEventListener('click',()=>{
      const outer=button.closest('.kafka-legacy');
      if(!outer)return;
      outer.querySelectorAll('details').forEach(d=>{d.open=button.dataset.kafkaAnswers==='open';});
    });
  });
  window.addEventListener('hashchange',revealHash);
  revealHash();
})();
