const fs=require("fs"),assert=require('node:assert/strict'),vm=require('node:vm'),path=require('path')
const base=process.argv[2],script=fs.readFileSync(base+'/index.html','utf8').split('<script>')[1].split('</script>')[0]
const ids={}
function obj(){return {style:{},dataset:{},children:[],append(x){this.children.push(x)},replaceChildren(){this.children=[]},classList:{add(){},remove(){},toggle(){}},setAttribute(k,v){this[k]=v}}}
const document={getElementById:id=>ids[id]??=obj(),createElement:obj,createElementNS:obj,querySelectorAll:()=>[]}
vm.runInNewContext(script,{document})
function click(k,n){const elem=ids[k].children.find(b=>b.dataset.key===n||b.textContent===n);assert(elem,n);elem.onclick();assert(fs.existsSync(path.resolve(base,ids.map.href)))}
click('hit','冰淇淋车');click('hit','冰淇淋车');assert.equal(ids.title.textContent,'冰淇淋车')
ids.toggle.onclick();assert.equal(ids.captions.style.display,'none');ids.toggle.onclick()
click('primary','全城');click('hit','博物馆岛');assert.equal(ids.hit.children.length,24)
click('hit','市美术馆');click('hit','市美术馆');assert.equal(ids.title.textContent,'市美术馆')
click('primary','大学城');click('sub','柏林大学')
for(const n of ['排练厅','教学楼','行政楼','日巴克咖啡','食堂','礼堂','CAC 办公楼','琴房','活动中心','市立图书馆']){click('hit',n);assert.equal(ids.title.textContent,n)}
click('primary','第十二街');click('hit','家');click('primary','苏活商店街');click('hit','苏活室内集市')
for(const [i,keys] of [['1',['花店','水果店','蔬菜店','肉店']],['2',['渔具店','千禧年唱片店']],['3',['松树洞','星月夜']]]){
 click('sub','集市 '+i+'F')
 assert.deepEqual(ids.hit.children.map(i=>i.dataset.key),['超市',...keys])
 for(const k of keys){click('hit',k);assert.equal(ids.title.textContent,k)}
 click('sub','本层平面');assert(ids.map.href.endsWith('market-'+i+'f.svg'));click('sub','返回白模')
}
for(let n of ['全城','大学城','第十二街','苏活商店街']){click('primary',n);for(let b of ids.sub.children)click('sub',b.textContent)}
console.log('Selection logic and asset references OK')
