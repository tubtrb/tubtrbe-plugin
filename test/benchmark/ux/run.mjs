import {createServer} from 'node:http'
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {spawn} from 'node:child_process'
import {createRequire} from 'node:module'
const [repo,output]=process.argv.slice(2).map(x=>resolve(x))
if(existsSync(output))throw Error('Use a new output directory')
mkdirSync(output,{recursive:true})
const {chromium}=createRequire(join(repo,'package.json'))('playwright')
const html=readFileSync(new URL('./demo.html',import.meta.url))
const server=createServer((req,res)=>{res.setHeader('Content-Type','text/html; charset=utf-8');res.end(html)})
await new Promise(ok=>server.listen(0,'127.0.0.1',ok))
const url='http://127.0.0.1:'+server.address().port+'/'
const variants=['A','B','C'].map(name=>({name,url:url+'?v='+name}))
async function run(file,args){
 const env=Object.fromEntries(Object.entries(process.env).filter(([k])=>/^(path|systemroot|temp|tmp|localappdata|userprofile|home|windir|comspec|appdata|programfiles|playwright_browsers_path)$/i.test(k)))
 const child=spawn(process.execPath,[join(repo,'scripts',file+'.mjs'),...args],{cwd:repo,env,stdio:'inherit'})
 await new Promise((ok,fail)=>{child.on('error',fail);child.on('exit',code=>code===0?ok():fail(Error('exit '+code)))})
}
try{
 const browser=await chromium.launch()
 try{
 for(const {name,url} of variants){
  const page=await browser.newPage({viewport:{width:390,height:760}})
  await page.goto(url)
  if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('overflow')
  await page.screenshot({path:join(output,name+'.png')})
  for(const label of name==='A'?['환경 설정','소식 수신','수신 중단']:['주간 이메일 끄기'])await page.getByRole('button',{name:label}).click()
  await page.reload()
  if(!await page.locator('[data-saved=yes]').isVisible())throw Error('save')
  await page.screenshot({path:join(output,name+'-after.png')})
  if(name==='C'){
    await page.getByText('되돌리기').click();await page.reload()
    if(!await page.getByText('주간 이메일 끄기').isVisible())throw Error('undo')
  }
  await page.close()
  console.log(name,'preflight ok')
 }
 }finally{await browser.close()}
 for(const [mode,keywords] of [['plain',[]],['hint',['주간 이메일','이메일 끄기']]]){
  const outDir=join(output,mode), file=join(output,mode+'.json')
  const config={variants:mode==='plain'?variants:[...variants].reverse(),task:{description:'주간 이메일 끄기',keywords,successCriteria:[{type:'selectorVisible',value:'[data-saved=yes]'}]},personas:{count:20},concurrency:5,maxDurationMs:12000,engine:'heuristic',connectAnalytics:false,outDir}
  writeFileSync(file,JSON.stringify(config,null,2))
  await run('run-synthetic-test',[file])
  await run('generate-report',[outDir,'--title','모아 · '+mode])
 }
}finally{server.close()}
