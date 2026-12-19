// Exercise the public reading flow shared by AWS, JVM, and Redis lessons.
async function checkLessonAnswers(page, label, minimum) {
 const extension=page.locator('article > details.extension');
 if(await extension.count()!==1)throw Error(label+' extension count');
 if(await extension.getAttribute('open')!==null)throw Error(label+' extension should start closed');
 const choice=page.locator('article .try-it details.choice > summary').first();
 if(!await choice.isVisible())throw Error(label+' beginner exercise hidden');
 await choice.click();
 if(await choice.locator('..').getAttribute('open')===null)throw Error(label+' beginner exercise did not open');
 await choice.click();
 await extension.locator(':scope > summary').click();
 if(await extension.getAttribute('open')===null)throw Error(label+' extension did not open');
 const q=extension.locator(':scope > details.question');
 const opened=extension.locator(':scope > details.question[open]');
 const count=await q.count();
 if(count<minimum)throw Error(label+' Q&A count '+count);
 await extension.getByRole('button',{name:'본문 답변 펼치기',exact:true}).click();
 if(await opened.count()!==count)throw Error(label+' expand');
 await extension.getByRole('button',{name:'본문 답변 접기',exact:true}).click();
 if(await opened.count()!==0)throw Error(label+' collapse');
 await q.first().locator(':scope > summary').focus();
 await page.keyboard.press('Enter');
 if(await q.first().getAttribute('open')===null||await opened.count()!==1)throw Error(label+' keyboard');
 return count;
}
module.exports={checkLessonAnswers};
