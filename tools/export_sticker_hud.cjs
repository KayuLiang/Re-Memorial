// Export the approved browser artwork at 2x; runtime uses native Ren'Py screens.
const fs=require('node:fs');
const path=require('node:path');
const modules='C:/Users/19512/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const root=path.resolve(__dirname,'..');
const source=path.join(root,'art_exports/hud_type_stickers_20261110');
const meters=path.join(root,'art_exports/hud_meters_20261111');
const out=path.join(root,'game/gui/hud_sticker');
fs.mkdirSync(out,{recursive:true});
async function exportClock(){
 const sharp=require(require.resolve('sharp',{paths:[__dirname,modules]}));
 await sharp(path.join(source,'vectors/time-shell.svg'),{density:288}).resize(970,676).png().toFile(path.join(out,'clock.png'));
 fs.copyFileSync(path.join(source,'SOURCES.md'),path.join(out,'SOURCES-preview.md'));
}
// The story and the web preview share the same 2x locked flags. Render these
// from the original fabric so the hidden feature never appears in the caption.
async function exportLockedFlags(){
 const {createCanvas,GlobalFonts}=require('@napi-rs/canvas');
 const sharp=require('sharp');
 GlobalFonts.registerFromPath(path.join(out,'fonts/NotoSansSC-Black.ttf'),'UIHeavy');
 const sizes={};
 for(let i=0;i<5;i++){
  const flag=sharp(path.join(meters,'flags',`slot-${i+1}.svg`),{density:144});
  const {width,height}=await flag.metadata();
  const label=createCanvas(width,height),ctx=label.getContext('2d');
  ctx.font='900 60px UIHeavy';
  ctx.textAlign='center';
  ctx.lineWidth=6;ctx.lineJoin='round';ctx.strokeStyle='#252b26';ctx.fillStyle='#c5c3b8';
  const caption=['未解锁',width/2,250];
  ctx.strokeText(...caption);
  ctx.fillText(...caption);
  const key='flag-'+i+'-locked';
  await flag.composite([{input:label.toBuffer('image/png')}]).png().toFile(path.join(out,key+'.png'));
  sizes[key]=[width/2,height/2];
 }
 return sizes;
}
async function main(){
 await exportClock();
 const {chromium}=require(require.resolve('playwright',{paths:[__dirname,modules]}));
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 try {
  const page=await browser.newPage({viewport:{width:2560,height:1600},deviceScaleFactor:2});
  await page.goto('file:///'+source.replaceAll('\\','/')+'/preview.html');
  await page.waitForFunction(()=>window.previewReady&&window.metersReady);
  await page.evaluate(()=>Promise.all([...document.images].map(img=>img.decode())));
  const names=await page.evaluate(()=>{
   const exports={};
   const svg=(markup,w,h)=>{const box=document.createElement('div');box.style.cssText=`width:${w}px;height:${h}px;position:relative`;box.innerHTML=markup;return box;};
   const mood=svg(moodMeter(0),774,190);
   mood.querySelector('.mood-locator').remove();mood.querySelector('.meter-lettering-layer').remove();exports.mood=mood;
   const moodCaption=svg(moodMeter(0),774,190);moodCaption.querySelectorAll('svg>g:not(.meter-lettering-layer),.meter-current').forEach(el=>el.remove());exports['mood-caption']=moodCaption;
   exports['mood-pin']=svg(meterSVG(moodLocator(26,78),'0 0 52 78',''),52,78);
   const energy=svg(energyMeter(0,6),591,149);
   energy.querySelector('[data-art="energy-pin"]').parentElement.remove();energy.querySelector('.meter-lettering-layer').remove();exports.energy=energy;
   const energyCaption=svg(energyMeter(0,6),591,149);energyCaption.querySelectorAll('svg>g:not(.meter-lettering-layer),.meter-current').forEach(el=>el.remove());exports['energy-caption']=energyCaption;
   const fill=svg(energyMeter(6,6),591,149);
   fill.querySelector('.meter-ribbon-layer').remove();fill.querySelector('.meter-lettering-layer').remove();fill.querySelector('[data-art="energy-pin"]').parentElement.remove();
   [...fill.querySelector('.meter-body-layer').children].slice(0,2).forEach(el=>el.remove());exports['energy-fill']=fill;
   exports['energy-pin']=svg(meterSVG(`<path d="${meterShapes.energyPin}" fill="#e5b74d"/><circle cx="20.5" cy="18.75" r="11.25" fill="${meterPaper}"/><circle cx="20.5" cy="18.75" r="3.75" fill="#8f753c"/>`,'0 0 41 52',''),41,52);
   for(const kind of ['balance','health','magic']){
    const empty=svg(resourceCircle(kind,0),104,138);empty.querySelector('[clip-path]').remove();exports[kind+'-empty']=empty;
    if(kind==='magic'){
     const locked=svg(resourceCircle(kind,0,'','none'),104,138);
     locked.querySelector('[clip-path]').remove();exports['magic-locked']=locked;
    }
   }
   const health=svg(resourceCircle('health',1),104,138);
   const healthGroup=health.querySelector('svg>g');
   healthGroup.querySelector('[data-art="circle"]').remove();
   const interior=healthGroup.querySelector('g');[...interior.children].slice(0,2).forEach(el=>el.remove());
   [...healthGroup.children].filter(el=>el.tagName.toLowerCase()==='svg').forEach(el=>el.remove());exports['health-fill']=health;
   exports['health-icon']=svg(meterSVG(meterIcon('heart',25,24,54,meterInk)+meterIcon('heart',30,29,44,meterPaper),'0 0 104 138',''),104,138);
   for(const n of [1,100]){
    const day=document.querySelector('#day').cloneNode(true);day.removeAttribute('id');paintDay(day,n);day.querySelector('.day-number').remove();day.style.cssText='display:block;position:relative;left:0;top:0;width:69px;height:69px;transform:none';exports['day-back-'+(n===1?'short':'long')]=day;
   }
   for(const kind of ['main','side','status']){
    const panel=document.querySelector('#'+kind).cloneNode(true);panel.querySelectorAll('*').forEach(el=>el.remove());panel.style.left='0';panel.style.top='0';panel.style.position='relative';exports[kind+'-panel']=panel;
    const tag=document.querySelector('.'+kind+'-tag').cloneNode(true);tag.querySelector('.badge')?.remove();tag.className='tag';tag.style.cssText='position:relative;left:0;top:0;transform:none';exports[kind+'-label']=tag;
   }
   document.querySelectorAll('.function-slot').forEach((button,i)=>{
    const copy=button.cloneNode(true);copy.style.left='0';copy.style.top='0';copy.style.position='relative';exports['flag-'+i]=copy;
    const hover=copy.cloneNode(true);hover.style.color='#ffe34d';exports['flag-'+i+'-hover']=hover;
   });
   const ribbon=svg('<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#e8df9f"/></svg>',24,24);exports['weather-badge']=ribbon;
   const badge=svg('<svg viewBox="0 0 46 46"><circle cx="23" cy="23" r="23" fill="#e95035"/></svg>',46,46);exports['unread-badge']=badge;
   document.body.replaceChildren();document.body.style.cssText='margin:0;background:transparent';
   const host=document.createElement('div');host.id='export-host';host.style.cssText='position:absolute;left:0;top:0';document.body.append(host);
   window.hudExports=exports;return Object.keys(exports);
  });
  const sizes={clock:[485,338],...await exportLockedFlags()};
  for(const name of names){
   await page.evaluate(name=>document.querySelector('#export-host').replaceChildren(window.hudExports[name]),name);
   const box=await page.locator('#export-host > *').boundingBox();sizes[name]=[box.width,box.height];
   await page.locator('#export-host > *').screenshot({path:path.join(out,name+'.png'),omitBackground:true});
  }
  fs.writeFileSync(path.join(out,'sizes.json'),JSON.stringify(sizes,null,2)+'\n');
  for(const name of ['top-band.png','dialogue.png','icon-diary.png','icon-eye-close.png','icon-refresh-2.png','icon-fast-forward.png','icon-settings-horizontal.png','LICENSE-MingCute.txt'])fs.copyFileSync(path.join(source,'assets',name),path.join(out,name));
  for(const file of fs.readdirSync(path.join(source,'vectors')).filter(x=>x.startsWith('weather-')||['more-paper.svg','direction.svg','branch.svg','warning.svg'].includes(x))){
   let data=fs.readFileSync(path.join(source,'vectors',file),'utf8');
   if(file.startsWith('weather-'))data=data.replace('<svg ','<svg width="96" height="96" ').replaceAll('currentColor','#202424');
   fs.writeFileSync(path.join(out,file),data);
  }
  fs.cpSync(path.join(source,'assets/p5-day-study'),path.join(out,'day-digits'),{recursive:true});
  fs.mkdirSync(path.join(out,'fonts'),{recursive:true});
  for(const file of fs.readdirSync(path.join(source,'fonts')).filter(x=>/\.(ttf|otf|txt)$/.test(x)&&!x.startsWith('Smiley')))fs.copyFileSync(path.join(source,'fonts',file),path.join(out,'fonts',file));
  fs.copyFileSync(path.join(meters,'SOURCES.md'),path.join(out,'SOURCES-meters.md'));
  fs.copyFileSync(path.join(meters,'icons/LICENSE-Material.txt'),path.join(out,'LICENSE-Material.txt'));
  console.log(JSON.stringify(sizes));
 } finally {await browser.close();}
}
const exportTask=process.argv.includes('--clock-only') ? exportClock :
 process.argv.includes('--locked-flags-only') ? exportLockedFlags : main;
exportTask().catch(error=>{console.error(error);process.exitCode=1});
