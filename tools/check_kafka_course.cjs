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
      const figure=main.locator('.kafka-course-diagram');
      assert(await figure.count()===1&&await figure.isVisible(),slug+' diagram');
      assert(await figure.locator('li').count()>=2,slug+' diagram steps');
      assert(!(await figure.evaluate(e=>e.scrollWidth>e.clientWidth+1)),slug+' figure overflow');
      const lab=main.locator('.kafka-course-lab');
      assert(await lab.count()===1&&await lab.isVisible(),slug+' exercise');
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
