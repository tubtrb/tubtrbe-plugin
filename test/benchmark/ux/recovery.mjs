import {createRequire} from 'node:module'
import {resolve,join} from 'node:path'
import {writeFileSync} from 'node:fs'
const [repo,out]=process.argv.slice(2).map(x=>resolve(x))
const {chromium}=createRequire(join(repo,'package.json'))('playwright')
const browser=await chromium.launch()
const rows=[]
try{
 for(const width of [390,1280])for(const variant of ['A','B','C']){
  const page=await browser.newPage({viewport:{width,height:800}})
  const url=new URL('./demo.html',import.meta.url);url.searchParams.set('v',variant)
  await page.goto(url.href)
  await page.evaluate(()=>localStorage.clear());await page.reload()
  const controls=variant==='A'?['환경 설정','소식 수신','수신 중단']:['주간 이메일 끄기']
  for(const name of controls)await page.getByRole('button',{name}).click()
  await page.reload()
  const saved=await page.locator('[data-saved=yes]').isVisible()
  const confirmation=await page.getByRole('heading',{name:'주간 이메일을 껐습니다'}).isVisible()
  const undo=page.getByRole('button',{name:'되돌리기'})
  let restored=false
  if(await undo.isVisible()){
   await undo.click();await page.reload()
   restored=await page.getByRole('button',{name:'주간 이메일 끄기'}).isVisible() && await page.evaluate(()=>localStorage.length===0)
  }
  rows.push({variant,width,clicks:controls.length,saved,confirmation,restored})
  await page.close()
 }
}finally{await browser.close()}
console.table(rows)
writeFileSync(join(out,'recovery.json'),JSON.stringify(rows,null,2))
if(rows.some(r=>!r.saved||r.restored!==(r.variant==='C')||r.confirmation!==(r.variant==='C')))throw Error('Unexpected state')
