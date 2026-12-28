const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const {createCanvas,loadImage,Path2D} = require('@napi-rs/canvas');
const sharp = require('sharp');
const root = path.resolve(__dirname,'..');
const art = path.join(root,'game/gui/hud_sticker');
const ctx = vm.createContext({
 Path2D, URLSearchParams, location:{search:''},
 document:{createElement:()=>createCanvas(1,1)}
});
const run = source => vm.runInContext(source,ctx);
for (const file of ['docs/ui-refactor-web/destination/draw.js',
 'art_exports/hud_meters_20261111/meter-shapes.js',
 'docs/ui-refactor-web/destination/hud.js','art_exports/hud_mood_20261216/meters.js']) {
 run(fs.readFileSync(path.join(root,file),'utf8'));
}

// Only the static art is exported. Ren'Py lays out the type and live tracks.
async function main(){
 for(const [id,file,w] of [
  ['mood-pin','hud_meters_20261111/vectors/mood-locator.svg',208],
  ['neuron','hud_mood_20261216/neuron.svg',432],
  ['energy-lock','hud_locks_20261124/source/lock.svg',96]
 ]){
  const buffer=await sharp(path.join(root,'art_exports',file),{density:576}).resize(w).png().toBuffer();
  run('assets')[id]=await loadImage(buffer);
 }
 run('txt=()=>{}');
 function layer(name,w,h,draw){
  const canvas=createCanvas(w*3,h*3);
  ctx.context=canvas.getContext('2d');
  ctx.context.scale(3,3);
  run('g=context;'+draw);
  fs.writeFileSync(path.join(art,name+'.png'),canvas.toBuffer('image/png'));
 }
 const base='g.translate(36,1);';
 layer('dash-mood',456,96,base+'meterDrafts.housing(true,0,420,0);meterDrafts.moodTrim(173,214)');
 for (const off of [false,true]){
  layer(off?'dash-energy-empty':'dash-energy',456,96,base+
   'meterDrafts.housing(false,0,420,0);meterDrafts.badge(false,32,45,72,2,'+off+')');
 }
 layer('dash-pin',30,42,'meterDrafts.locator(true,15,39,36,true)');
 layer('dash-lock',18,18,"g.drawImage(meterDrafts.lightArt('energy-lock',96,96),0,0,18,18)");
 layer('side-left',282,132,'tape(-18,0,300,132,INK,18)');
 layer('side-right',282,132,'tape(0,0,300,132,INK,18)');
}
main().catch(err=>{console.error(err);process.exitCode=1});
