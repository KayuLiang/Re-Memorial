const fs=require('fs')
const specs=JSON.parse(fs.readFileSync('specs.json','utf8'))
let last,mesh
for(const [view,[key,turn,width,cx,cy,cz,level,elev=35.26438968]] of Object.entries(specs)){
 const sn=Math.sin(elev*Math.PI/180),co=Math.cos(elev*Math.PI/180),cities=JSON.parse(fs.readFileSync('cityids.json'))
 if(key!==last){mesh=JSON.parse(fs.readFileSync(key+'.json','utf8'))[1];last=key}
 const w=1920,h=1080,zoom=w/width,ids=new Uint8Array(w*h),zbuf=new Float32Array(w*h).fill(-1e5),rad=Math.PI/180*turn,C=Math.cos(rad),S=Math.sin(rad)
 function tri(a,b,c,id) {
 const [x,y,z]=a,dx=b[0]-x,dy=b[1]-y,dz=b[2]-z,ex=c[0]-x,ey=c[1]-y,ez=c[2]-z,det=dx*ey-dy*ex
 if(Math.abs(det)<.0001)return
 const l=Math.max(0,Math.ceil(Math.min(x,b[0],c[0]))),r=Math.min(w-1,Math.floor(Math.max(x,b[0],c[0]))),u=Math.max(0,Math.ceil(Math.min(y,b[1],c[1]))),v=Math.min(h-1,Math.floor(Math.max(y,b[1],c[1])))
 for(let j=u;j<=v;j++)for(let i=l;i<=r;i++){
 let f=((i-x)*ey-(j-y)*ex)/det,g=((j-y)*dx-(i-x)*dy)/det
 if(f<0||g<0||f+g>1)continue
 const t=z+f*dz+g*ez,k=j*w+i
 if(t>zbuf[k]){ids[k]=id;zbuf[k]=t}
 }}
 const lookup=JSON.parse(fs.readFileSync(key+'-names.json','utf8'))
 for(const [[n,m],vs,faces] of mesh){
 let [id,i]=lookup[n]
 if(view==='city'||view==='bay'){
 if(n.startsWith('04 地标/白鸥湾游乐园/'))id=cities['白鸥湾游乐园']
 if(n.startsWith('04 地标/博物馆岛')||n==='04 地标/市美术馆')id=cities['博物馆岛']
 }
 if(level&&(n.includes('屋盖')||i>level))continue
 if(level&&i&&i!==level)id=0
 if(!level&&key=='shops'&&n.startsWith('02 苏活市场/')) id=n.includes('超市')?2:1
 const vertices=vs.map(([x,y,z])=>{x-=cx;y-=cy;z-=cz;const d=x*S+y*C;return [960+(x*C-y*S)*zoom,540+(d*sn-z*co)*zoom,d*co+z*sn]})
 for(const face of faces)for(let j=2;j<face.length;j++)tri(vertices[face[0]],vertices[face[j-1]],vertices[face[j]],id)
 }
 fs.writeFileSync(view+'.bin',ids)
}
