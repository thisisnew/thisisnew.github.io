/** Verify new Kafka lessons through the entry point the reader uses. */
async function checkKafkaCourse(page, origin, full=true) {
  const assert=(ok,label)=>{if(!ok)throw new Error('Kafka course: '+label);};
  const checks=[];
  for(const width of [1440,390]){
    await page.setViewportSize({width,height:960});
    const chapters=full?Array.from({length:35},(_,i)=>i+1):[1,4,5,8,13,19,24,29,30,35];
    for(const n of chapters){
      const slug=String(n).padStart(2,'0');
      await page.goto(origin+'/posts/kafka-study-'+slug+'.html',{waitUntil:'domcontentloaded'});
      const main=page.locator('section[data-reading-version="course-v1"]');
      const legacy=page.locator('details#lesson-reference');
      assert(await main.count()===1&&await main.isVisible(),slug+' main '+width);
      assert(await legacy.count()===1&&await legacy.getAttribute('open')===null,slug+' initially folded');
      // Check the new reading path: essential diagrams remain visible; optional ones can be opened.
      const figure=main.locator('.kafka-course-diagram');
      assert(await figure.count()===1&&await figure.locator('li').count()>=2,slug+' diagram structure');
      let opened=0;
      while(!await figure.isVisible()){
        const ancestors=figure.locator('xpath=ancestor::details[not(@open)]');
        let revealed=false;
        for(let a=0;a<await ancestors.count();a++){
          const candidate=ancestors.nth(a), summary=candidate.locator(':scope > summary');
          if(await summary.isVisible()){await summary.click();opened++;revealed=true;break;}
        }
        assert(revealed,slug+' optional diagram reveal');
      }
      assert(!(await figure.evaluate(e=>e.scrollWidth>e.clientWidth+1)),slug+' figure overflow');
      for(let a=0;a<opened;a++){
        await figure.locator('xpath=ancestor::details[@open][1]').locator(':scope > summary').click();
      }
      assert(await main.locator('figure:visible').count()>=1,slug+' primary diagram visible');
      const lab=main.locator('.kafka-course-lab');
      assert(await lab.count()===1&&!await lab.isVisible(),slug+' exercise initially collapsed');
      const practice=main.locator('.kafka-course-links a[href="#revision-lab"]');
      await practice.click();
      assert(new URL(page.url()).hash==='#revision-lab',slug+' practice anchor');
      await lab.waitFor({state:'visible'});
      assert(await lab.locator('pre,table,a').count()>=1,slug+' practice content');
      await lab.locator('xpath=ancestor::details[1]').locator(':scope > summary').click();
      assert(!await lab.isVisible(),slug+' practice folds again');
      const check=main.locator('.kafka-course-check details').first();
      assert(await check.count()===1&&await check.getAttribute('open')===null,slug+' quiz initially closed');
      await check.locator('summary').focus();
      await page.keyboard.press('Enter');
      assert(await check.getAttribute('open')!==null,slug+' keyboard answer');
      await check.locator('summary').click();
      assert(await check.getAttribute('open')===null,slug+' click collapse');
      assert(!(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)),slug+' page overflow');
      // Opening a link to the old deep-dive anchor must reveal its ancestor disclosure.
      await page.evaluate(()=>{location.hash='revision-code';});
      await page.waitForFunction(()=>document.getElementById('lesson-reference').open);
      const old=page.locator('#revision-code a');
      assert(await old.isVisible(),slug+' common-code old anchor');
      assert((await old.getAttribute('href')).startsWith('/learning/kafka/course-reference.html#revision-code-'),slug+' shared target');
      if(n===1||n===35){
        await old.click();
        await page.waitForURL(u=>u.pathname==='/learning/kafka/course-reference.html');
        assert(await page.locator('#lab-start').count()===1,slug+' reference page');
        assert(await page.locator('[id^="revision-code-"]').count()===6,slug+' six variants');
        assert(!(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1)),slug+' shared reference overflow');
      }
      checks.push({chapter:n,width,primaryVisible:true,legacyCollapse:true,diagramVisible:true,lessonExercise:true,keyboardQuiz:true,sharedReference:true});
    }
  }
  console.log('PASS: '+checks.length+' Kafka course lessons at desktop/mobile, primary read, diagram, quiz keyboard, references and overflow');
  return checks;
}
module.exports={checkKafkaCourse};
