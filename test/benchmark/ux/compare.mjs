import {createRequire} from 'node:module'
import {resolve,join} from 'node:path'
import {writeFileSync, mkdirSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const repo=resolve(process.argv[2]), out=resolve(process.argv[3])
mkdirSync(out,{recursive:true})
const {chromium}=createRequire(join(repo,'package.json'))('playwright')
const {extractKeywords,scoreElement}=await import(pathToFileURL(join(repo,'scripts/lib/scent.mjs')))
const tasks=[
 ['월요일 요약 메일을 더 이상 받고 싶지 않아요',['주간 이메일 끄기','보안'],'주간 이메일 끄기'],
 ['계속 받아볼래요',['수신 중단','수신 유지'],'수신 유지'],
 ['구독을 그만할래요',['수신 유지','수신 중단'],'수신 중단'],
 ['방금 끈 걸 취소하고 싶어요',['되돌리기','보안'],'되돌리기'],
 ['알림을 거부하지 않을래요',['수신 중단','수신 유지'],'수신 유지'],
 ['보안 알림만 끄고 싶어요',['주간 이메일 끄기','프로필'],'해당 없음']]
const probes=tasks.map(([description,labels,expected])=>{
 const keywords=extractKeywords({description})
 const rank=a=>a.map((text,index)=>({text,score:scoreElement({text,index,tag:'button'},keywords)})).sort((a,b)=>b.score-a.score)[0].text
 return {description,labels,expected,keywords,first:rank(labels),reversed:rank([...labels].reverse())}
})
const browser=await chromium.launch()
const rows=[]
try{
for(const width of [320,390,1280])for(const variant of ['A','B','C']){
 const page=await browser.newPage({viewport:{width,height:800}})
 const url=new URL('./demo.html',import.meta.url);url.searchParams.set('v',variant)
 await page.goto(url.href)
 async function snap(stage){
 const metrics=await page.evaluate(()=>{
 const title=document.querySelector('h1'), box=document.querySelector('section')
 const lines=el=>Math.round(el.offsetHeight/parseFloat(getComputedStyle(el).lineHeight))
 return {heading:title.innerText,headingLines:lines(title),message:box.querySelector('p').innerText,controls:[...box.querySelectorAll('button')].map(b=>b.innerText),overflow:document.documentElement.scrollWidth>innerWidth,focus:document.activeElement.tagName,bottom:box.getBoundingClientRect().bottom}
 })
 rows.push({variant,width,stage,...metrics})
 await page.locator('main').screenshot({path:join(out,variant+'-'+stage+'-'+width+'.png')})
 if(variant==='C'){
  const proof=await page.addStyleTag({content:'p{word-break:keep-all;text-wrap:balance}#note:empty{display:none}'})
  await page.locator('main').screenshot({path:join(out,variant+'-'+stage+'-'+width+'-proof.png')})
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  await proof.evaluate(node=>node.remove())
 }
 }
 await snap('start')
 if(variant==='A'){
 await page.getByText('환경 설정').click();await snap('middle')
 await page.getByText('소식 수신').click();await snap('choose')
 await page.getByText('수신 유지').click();assert.equal(await page.evaluate(()=>localStorage.length),0)
 await page.getByText('환경 설정').click();await page.getByText('소식 수신').click()
 }
 const action=page.getByText(variant==='A'?'수신 중단':'주간 이메일 끄기')
 await action.focus();await page.keyboard.press('Enter');await snap('saved')
 await page.reload();assert.ok(await page.locator('[data-saved=yes]').isVisible())
 if(variant==='C'){
 await page.getByText('되돌리기').click();await page.reload();assert.equal(await page.evaluate(()=>localStorage.length),0)
 }
 await page.close()
}
}finally{await browser.close()}
writeFileSync(join(out,'observations.json'),JSON.stringify({rows,probes},null,2))
console.table(rows.filter(r=>r.width===320).map(({variant,stage,headingLines,focus,bottom})=>({variant,stage,headingLines,focus,bottom})))
console.log('screens',rows.length,'overflow',rows.filter(r=>r.overflow).length,'tokens',probes.flatMap(r=>r.keywords))
