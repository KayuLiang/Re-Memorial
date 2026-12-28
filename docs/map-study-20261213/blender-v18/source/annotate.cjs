const sharp=require('sharp'),fs=require('fs')
const base=process.argv[2]+'/',labels=JSON.parse(fs.readFileSync('labels.json','utf8'))
const paths={campus:'02_University',detail:'02_University_detail',art:'02_University_art',home:'03_Twelfth',shops:'04_Soho',city:'01_Berlin',mall:'04_Soho_detail',sports:'02_University_focus',court:'03_Twelfth_detail',park:'03_Twelfth_focus',street:'03_Twelfth_street'}
;(async()=>{for(const [k,group] of Object.entries(labels)){
const img=paths[k]||(k.startsWith('floor')?'04_Soho_':'01_Berlin_')+k
const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">'+Object.values(group).join('')+'</svg>'
const jpg=await sharp(base+img+'.png').resize(1920,1080).composite([{input:Buffer.from(svg)}]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toBuffer()
fs.writeFileSync(base+k+'-labels.jpg',jpg)
await sharp(jpg).resize(936).jpeg({quality:92}).toFile(k+'-qa.jpg')
}})()

