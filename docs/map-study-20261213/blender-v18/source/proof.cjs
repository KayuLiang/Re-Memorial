const sharp=require('sharp'),fs=require('fs')
const d='E:/RenpyProject/ReMemorial/docs/map-study-20261213/',base=d+'blender-v18/'
;(async()=>{for(const [k,v] of Object.entries({campus:'02_University',shops:'04_Soho',home:'03_Twelfth',city:'01_Berlin','market-1f':null,'market-2f':null,'market-3f':null})){
 const p=d+(k==='city'?'spreli-v18/':'neighborhoods-v18/')+k
 await sharp(p+'.svg').png().toFile(p+'.png')
 await sharp(p+'.png').resize(1080).jpeg({quality:92}).toFile(k+'-plan.jpg')
 const top=base+v+'_top.png'
 if(v&&fs.existsSync(top)){
 const buf=await sharp(p+'.png').ensureAlpha().linear([1,1,1,.4],[0,0,0,0]).png().toBuffer()
 await sharp(top).composite([{input:buf}]).jpeg({quality:94}).toFile(k+'-overlay-large.jpg')
 await sharp(k+'-overlay-large.jpg').resize(840).jpeg({quality:90}).toFile(k+'-overlay.jpg')
 }
}})()
