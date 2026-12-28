const sharp=require('sharp')
const path=require('node:path'),base=process.argv[2],tmp=process.argv[3]
const stems=['01_Berlin','02_University','03_Twelfth','04_Soho']
async function sheet(tag,out){
 const tiles=await Promise.all(stems.map(async(n,i)=>({input:await sharp(path.join(base,n+tag+'.png')).resize(1280,720).png().toBuffer(),left:8+(i%2)*1288,top:8+Math.floor(i/2)*728})))
 await sharp({create:{width:2584,height:1464,channels:3,background:'#10161d'}}).composite(tiles).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(base,out+'.jpg'))
 await sharp(path.join(base,out+'.jpg')).resize(1260).jpeg({quality:91}).toFile(path.join(tmp,out+'.jpg'))
}
(async()=>{await sheet('','overview');await sheet('_detail','details');await sheet('_focus','focus')})()

