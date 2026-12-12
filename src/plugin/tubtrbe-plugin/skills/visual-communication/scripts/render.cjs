const fs = require('node:fs')
const path = require('node:path')
const modules = path.join(require('node:os').homedir(), '.local/share/tubtrbe/render/1/node_modules')
const {chromium} = require(path.join(modules, 'playwright-core'))

async function render(input, rules) {
  if (!input?.endsWith('.drawio') || !rules) throw Error('입력 .drawio와 연결 목록 JSON 필요')
  const xml = fs.readFileSync(input, 'utf8')
  const expected = JSON.parse(fs.readFileSync(rules, 'utf8'))
  if (!Array.isArray(expected) || !expected.length || /<!DOCTYPE|<!ENTITY|html=1|image=|javascript:/i.test(xml)) {
    throw Error('로컬 단순 흐름도만 지원합니다')
  }
  const browser = await chromium.launch({channel:'chrome', headless:true})
  try {
    const page = await browser.newPage({deviceScaleFactor:1.5})
    await page.route('**/*', route => route.abort())
    await page.setContent('<style>body{margin:0}</style><div id="canvas" style="position:relative"></div>')
    await page.evaluate(() => { window.mxLoadResources=false; window.mxLoadStylesheets=false })
    await page.addScriptTag({path:path.join(modules,'mxgraph/javascript/mxClient.min.js')})
    const size = await page.evaluate(({xml,expected}) => {
      const doc = mxUtils.parseXml(xml)
      if (doc.documentElement.nodeName !== 'mxGraphModel' ||
          [...doc.querySelectorAll('*')].some(e=>!['mxGraphModel','root','mxCell','mxGeometry','mxPoint','Array'].includes(e.nodeName))) {
        throw Error('지원하지 않는 XML')
      }
      const graph = new mxGraph(document.querySelector('#canvas'))
      graph.setEnabled(false)
      new mxCodec(doc).decode(doc.documentElement,graph.getModel())
      graph.refresh()
      const root = graph.getDefaultParent()
      const nodes = graph.getChildVertices(root)
      const edges = graph.getChildEdges(root)
      const pairs = edges.map(e=>{
        const state = graph.view.getState(e)
        if (!e.source || !e.target || !state?.shape?.node?.querySelector('path[d]') ||
            state.absolutePoints.length < 2 || state.style.endArrow === 'none') throw Error('연결선 누락')
        return [e.source.id,e.target.id]
      })
      const key = list => JSON.stringify(list.map(pair=>JSON.stringify(pair)).sort())
      if (key(pairs)!==key(expected)) throw Error('원자료의 연결 방향 또는 개수와 불일치')
      const boxes = nodes.map(n=>{
        const state=graph.view.getState(n)
        const t=state?.text?.boundingBox
        if (!t || t.x<state.x-1 || t.y<state.y-1 || t.x+t.width>state.x+state.width+1 ||
            t.y+t.height>state.y+state.height+1) throw Error('글자 영역 확인 필요 '+n.id)
        return t
      })
      if (boxes.some((a,i)=>boxes.slice(i+1).some(b=>mxUtils.intersects(a,b)))) throw Error('글자 겹침')
      const bounds=graph.getGraphBounds()
      if (bounds.x< -1 || bounds.y< -1) throw Error('화면 이탈')
      return {width:Math.ceil(bounds.x+bounds.width+16),height:Math.ceil(bounds.y+bounds.height+16)}
    },{xml,expected})
    await page.setViewportSize(size)
    await page.evaluate(()=>document.fonts.ready)
    const file=input.slice(0,-7)+'.png'
    fs.writeFileSync(file,await page.screenshot(),{flag:'wx'})
    console.log(file, size, expected.length)
  } finally { await browser.close() }
}
render(...process.argv.slice(2)).catch(error=>{console.error(error.message);process.exitCode=1})
