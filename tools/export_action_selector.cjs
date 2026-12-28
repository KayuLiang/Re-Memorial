// Offline export. Run from project root with @napi-rs/canvas installed.
// Ren'Py owns the controls and game state; reuse the approved map geometry and model renders.
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const { createCanvas, GlobalFonts, loadImage, Path2D } = require("@napi-rs/canvas");
const src = path.resolve("docs/ui-refactor-web/destination");
const out = path.resolve("game/gui/action_selector");
const fonts = "game/gui/hud_sticker/fonts/";
for (const [family, file] of Object.entries({
  BlockSC:"NotoSansSC-Black.ttf", TextSC:"NotoSansSC-Bold.otf", BarlowRM:"BarlowCondensed-BlackItalic.ttf"
})) GlobalFonts.registerFromPath(fonts + file, family);

async function exportSelector() {
  const files = {
    paper:"../assets/materials/ambientcg-paper002-light.jpg",top:"berlin-top.png",roofs:"berlin-roofs.png",
    island:"../../map-study-20261213/blender-v18/01_Berlin_island.png",
    hospital:"hospital.png",clinic:"clinic.png",castle:"castle.png",
    pin:"icons/location.svg",star:"icons/star.svg",closeIcon:"icons/x-circle-fill.svg",
    backIcon:"icons/arrow-fat-left-fill.svg",goIcon:"icons/arrow-fat-right-fill.svg",
    transfer:"icons/refresh-2.svg"
  };
  for (const [name,file] of Object.entries(FRONTS)) files["front:"+name]=file;
  for (const [page,spec] of Object.entries(ATLAS)) {
    if (page!=="city") files["model:"+page]=page+"-model.png";
    for (const [file] of Object.values(spec.cutaways||{})) files["cut:"+file]="cutaways/"+file;
  }
  for (const [key,file] of Object.entries(files)) assets[key]=await loadImage(path.resolve(src,file));

  const data={pages:{},directory,entries:{},districts,doors:cityDoors,trips:TRIPS};
  const save=(file,surface)=>fs.writeFileSync(path.join(out,file+".png"),surface.toBuffer("image/png"));
  function render(w,h,draw,scale=1,x=0,y=0) {
    const c=createCanvas(w,h);
    g=c.getContext("2d");g.lineJoin="round";g.scale(scale,scale);g.translate(-x,-y);
    maps.length=controls.length=0;inkDots.clear();
    draw();
    return c;
  }
  const unit=1760/2088, desk=1760/1920;
  // Transparent differences keep the roof, shadow and occlusion of each model in register.
  function patch(file,canvas,base) {
    const {width:w,height:h}=canvas, rgba=canvas.data(), before=base?.data();
    let left=w,top=h,right=0,bottom=0;
    for(let i=0;i<rgba.length;i+=4) {
      if(before && rgba[i]===before[i] && rgba[i+1]===before[i+1] && rgba[i+2]===before[i+2]) rgba[i+3]=0;
      if(!rgba[i+3])continue;
      const x=(i/4)%w,y=Math.floor(i/4/w);
      left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y);
    }
    if(right<left)return null;
    const piece=createCanvas(right-left+1,bottom-top+1), ctx=piece.getContext("2d");
    const im=ctx.createImageData(w,h);im.data.set(rgba);ctx.putImageData(im,-left,-top);
    save(file,piece);
    return [left,top,file];
  }

  // Suppress the demo's fixed home marker. The game supplies its actual location.
  let current="";
  currentSite=(k,n)=>current===canonical(n);
  nav.screen="map";
  for(const [k,keys] of Object.entries(mainKeys)) {
    const city=k==="city",x=city?18:308,y=100,w=city?1392:1101,h=901;
    const W=Math.round(w*unit),H=Math.round(h*unit);
    const page=data.pages[k]={title:caption(k),x:Math.round(x*unit),y:Math.round(y*unit),points:{},links:{}};
    const plate=()=>render(W,H,()=>city?cityMap():drawPlate(k),unit,x,y);
    nav.page=k;nav.selected=nav.hover=nav.armed=current="";
    const base=plate(), r=maps[0];
    const labels=controls.map(b=>({id:b.id,x:b.x*W/1920,y:b.y*W/1920,w:b.w*W/1920,h:b.h*W/1920}));
    save(k,base);
    for(const n of keys) {
      const file=k+"-"+keys.indexOf(n);
      const p=page.points[n]={};
      if (!data.entries[n]) {
        const loc=byName(k,n);
        const entry=data.entries[n]={name:siteName(n),page:k,photo:file+"-photo",info:info(n),
          note:footnote(k,n),effect:placeEffects[n],activity:loc?.action};
        entry.thumb = file+"-thumb";
        save(entry.thumb,render(179,130,()=>city?cityPhoto(n,0,0,179,130):cardPic({key:n,page:k,kind:"location"},0,0,179,130)));
        const height=placeEffects[n]?302:338;
        // The shared card draws its own field behind the taped print.
        save(entry.photo,render(510,Math.ceil((height+50)*unit),()=>locationPhoto(20,26,564,height,k,n,false),unit));
      }
      nav.selected=n;p.on=patch(file+"-on",plate(),base);nav.selected="";
      nav.hover="point:"+n;p.over=patch(file+"-over",plate(),base);nav.hover="";
      if(city||["家","铁熊健身房","十二号公园","市立图书馆","教学楼","日巴克咖啡","“猎人”麦芽酒馆"].includes(n)){
        current=n;p.here=patch(file+"-here",plate(),base);
        nav.selected=n;p.current=patch(file+"-current",plate(),base);nav.selected=current="";
      }
      const label=labels.find(l=>l.id==="point:"+n);
      p.label=[label.x,label.y,label.w,label.h].map(Math.round);
      const mask=render(W,H,()=>{
        g.fillStyle="#fff";
        if(city) {
          if(localAreas[n])shape(localAreas[n].map(a=>r.pos(...a)),"#fff");
          else {const [u,v]=r.pos(...cityAnchor(n));disk(u,v-4,31,"#fff")}
        } else {
          g.translate(r.ox,r.oy);g.scale(r.sx,r.sy);
          for(const [raw,hit] of Object.entries(ATLAS[k].hits)){
            if(canonical(raw)!==n)continue;
            for(const part of [2,5])if(hit[part])g.fill(new Path2D(hit[part]),"evenodd");
          }
        }
      },unit,x,y);
      p.mask=patch(file+"-mask",mask);
    }
    for(const link of labels.filter(l=>l.id==="metro"||l.id.startsWith("go:"))){
      nav.hover=link.id;
      const id=link.id==="metro"?"metro":link.id.slice(3);
      const hover=patch(k+"-link-"+Object.keys(page.links).length,plate(),base);
      const boxes=labels.filter(b=>b.id===link.id||link.id==="metro"&&b.id==="metroDoor")
        .map(b=>[b.x,b.y,b.w,b.h].map(Math.round));
      if(id!=="metro") {
        const img=await loadImage(path.join(out,hover[2]+".png"));
        boxes[0]=[hover[0],hover[1],img.width,img.height];
      }
      page.links[id]={hover,boxes,label:link.id==="metro"?ATLAS[k].station[0]:"前往"+siteName(id)};
      nav.hover="";
    }
    console.log(k,keys.length);
  }
  fs.writeFileSync(path.join(out,"map.json"),JSON.stringify(data,null,2)+"\n");

  // Reusable artwork only. Live values, labels, action availability and input stay native.
  nav.screen="desk";
  for(const k of Object.keys(mainKeys)){
    if(k==="city")continue;
    save("desk-"+k,render(1166,380,()=>drawDeskBackdrop(k),desk,16,91));
  }
  save("window",render(1776,923,()=>{
    roundedBox(0,0,1776,923,36,BLACK);
    roundedBox(4,4,1768,915,32,"#54575f");
    g.beginPath();g.roundRect(8,8,1760,907,28);g.clip();
    box(8,8,1760,907,PANEL);
    box(8,8,1760,72,"#202228");dots(8,8,1760,72,"#33363c",1.5,10);
    box(8,78,1760,2,"#51545a");
    box(8,859,1760,56,FOOTER);box(8,859,1760,3,"#484a53");
  }));
  save("title",render(452,72,()=>{
    g.beginPath();g.moveTo(0,30);g.quadraticCurveTo(0,0,29,0);g.lineTo(452,0);
    g.bezierCurveTo(404,0,443,72,388,72);g.lineTo(0,72);g.fillStyle=INK;g.fill()
  }));
  for(const [id,icon,w,h] of [["fold","closeIcon",76,48],["back","backIcon",50,48],["remove","closeIcon",56,56]]){
    for(const state of ["","-over"]){
      nav.hover=state?id:"";
      save(id+state,render(Math.round(w*4/3),Math.round(h*4/3),()=>iconKey(id,"",0,0,w,h,icon),4/3))
    }
  }
  nav.hover="";
  for(const state of ["","-over","-off"]){
    nav.hover=state==="-over"?"execute":"";
    save("confirm"+state,render(464,77,()=>cta(0,0,506,"execute","",state!=="-off"),desk));
  }
  save("transfer",render(108,108,()=>{disk(54,54,54,BLACK);disk(54,54,49,Y);img("transfer",15,15,78,78)}));
  save("star",render(30,30,()=>img("star",0,0,30,30)));
  for(const key of ["Q","E","M","R","ESC"]){
    const w=key.length>1?55:39;
    save("key-"+key,render(w+12,46,()=>shortcut(key,6,23,w)));
  }
  save("scroll",render(280,10,()=>box(0,0,280,10,sliderGlow(0,0,280,0))));
  save("rail",render(11,142,()=>box(0,0,11,142,sliderGlow(0,0,0,142))));
  save("paper",render(512,262,()=>dots(0,0,512,262,"#26292524",1.25,6)));
  save("slot",render(200,305,()=>dots(0,50,200,190,"#393b42",1.4,7)));
  for(const [name,c] of Object.entries({ink:INK,yellow:Y,cyan:CY,cream:PAPER})){
    save("change-"+name,render(42,42,()=>disk(21,21,21,c)));
    save("pill-"+name,render(96,96,()=>disk(48,48,48,c)));
    save("chip-"+name,render(40,40,()=>roundedBox(0,0,40,40,6,c)));
  }
}

const renderer = ["atlas.js","places.js","draw.js","city.js","ui.js"].map(f=>fs.readFileSync(path.join(src,f),"utf8"));
const hud = fs.readFileSync(path.join(src,"hud.js"),"utf8");
renderer.push(hud.slice(hud.indexOf("function strokeText"),hud.indexOf("function clockValue")));
const context = {fs,path,src,out,createCanvas,loadImage,Path2D,console,
  document:{createElement:()=>createCanvas(1,1)},outingPlaces:[],outingCardIds:[],
  outing:{currentPlace:"home-place",destination:"home-place"},cardIllustrations:{},demo:{}};
vm.runInNewContext(renderer.join("\n")+"\n("+exportSelector.toString()+")()", context).catch(e=>{
  console.error(e);process.exitCode=1;
});
