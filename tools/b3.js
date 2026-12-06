const KGSPD={motorway:90,motorway_link:50,trunk:80,trunk_link:50,primary:65,primary_link:45,secondary:55,secondary_link:40,tertiary:45,tertiary_link:35,unclassified:40,residential:30,living_street:12,service:18,track:22,road:30};
const kgDist=(a,b,c,d)=>{const dy=(c-a)*111320,dx=(d-b)*111320*Math.cos((a+c)*Math.PI/360);return Math.sqrt(dx*dx+dy*dy)};
function kgBuild(ways){
 const cnt=new Map();const W=[];
 for(const w of ways){if(!w.geometry||w.geometry.length<2)continue;const t=w.tags||{},hw=t.highway;const FOOT=(hw==='footway'||hw==='path'||hw==='pedestrian'||hw==='steps'||hw==='cycleway'||hw==='bridleway');if(!KGSPD[hw]&&!FOOT)continue;
  if(t.access==='no'||t.access==='private'||t.motor_vehicle==='no'||t.motor_vehicle==='private'||t.service==='parking_aisle'||t.service==='driveway'||t.service==='drive-through')continue;
  const pts=w.geometry.map(g=>[Math.round(g.lat*1e6),Math.round(g.lon*1e6)]);const ks=pts.map(p=>p[0]*4194304+p[1]);
  let sp=FOOT?0:KGSPD[hw];const ms=parseInt(t.maxspeed);if(!FOOT&&ms>0&&ms<=140)sp=ms;
  let ow=0;if(t.oneway==='yes'||t.oneway==='1'||t.oneway==='true'||hw==='motorway'||t.junction==='roundabout')ow=1;if(t.oneway==='-1')ow=-1;
  if(FOOT)ow=0;W.push({pts,ks,sp,ow,name:t.name||t['name:ar']||t.ref||''});ks.forEach(k=>cnt.set(k,(cnt.get(k)||0)+1))}
 const jid=new Map(),jl=[],jo=[];const Jn=(k,p)=>{let i=jid.get(k);if(i===undefined){i=jl.length;jid.set(k,i);jl.push(p[0]);jo.push(p[1])}return i};
 const nameIdx=new Map([['',0]]),names=[''];const nm=s=>{let i=nameIdx.get(s);if(i===undefined){i=names.length;nameIdx.set(s,i);names.push(s.replace(/\n/g,' '))}return i};
 const E=[],G=[];
 const add=(a,b,len,na,go,gc,rv,sp)=>E.push({a,b,len,na,go,gc,rv,sp});
 for(const w of W){const n=w.pts.length;let s=0;const ni=nm(w.name);
  for(let i=1;i<n;i++){if(i===n-1||cnt.get(w.ks[i])>1){
    const a=Jn(w.ks[s],w.pts[s]),b=Jn(w.ks[i],w.pts[i]);let len=0;for(let k=s+1;k<=i;k++)len+=kgDist(w.pts[k-1][0]/1e6,w.pts[k-1][1]/1e6,w.pts[k][0]/1e6,w.pts[k][1]/1e6);
    const go=G.length/2;for(let k=s+1;k<i;k++)G.push(w.pts[k][0],w.pts[k][1]);const gc=i-s-1,L=Math.max(1,Math.round(len*10));
    if(w.ow>=0)add(a,b,L,ni,go,gc,0,w.sp);if(w.ow<=0)add(b,a,L,ni,go,gc,1,w.sp);
    s=i}}}
 const N=jl.length;E.sort((x,y)=>x.a-y.a);const first=new Int32Array(N+1);for(const e of E)first[e.a+1]++;for(let i=0;i<N;i++)first[i+1]+=first[i];
 const Ec=E.length,GN=G.length/2,nb=new TextEncoder().encode(names.join('\n'));
 const pad=n=>Math.ceil(n/4)*4;const sz=32+pad(N*4)*2+pad((N+1)*4)+pad(Ec*4)*4+pad(Ec*2)+pad(Ec)*2+GN*8+nb.length;
 const buf=new ArrayBuffer(sz);new Int32Array(buf,0,8).set([0x4B473031,N,Ec,GN,nb.length,0,0,0]);let o=32;
 const tk=(T,n,f)=>{const a=new T(buf,o,n);f(a);o+=pad(a.byteLength)};
 tk(Int32Array,N,a=>a.set(jl));tk(Int32Array,N,a=>a.set(jo));tk(Int32Array,N+1,a=>a.set(first));
 tk(Int32Array,Ec,a=>E.forEach((e,i)=>a[i]=e.b));tk(Uint32Array,Ec,a=>E.forEach((e,i)=>a[i]=e.len));tk(Int32Array,Ec,a=>E.forEach((e,i)=>a[i]=e.na));tk(Int32Array,Ec,a=>E.forEach((e,i)=>a[i]=e.go));
 tk(Uint16Array,Ec,a=>E.forEach((e,i)=>a[i]=e.gc));tk(Int8Array,Ec,a=>E.forEach((e,i)=>a[i]=e.rv));tk(Uint8Array,Ec,a=>E.forEach((e,i)=>a[i]=e.sp));
 tk(Int32Array,GN*2,a=>a.set(G));new Uint8Array(buf,o,nb.length).set(nb);return buf}

const fs=require('fs');const id=process.argv[2];
const rd=f=>fs.existsSync(f)?fs.readFileSync(f,'utf8').split('\n').filter(Boolean).map(l=>{const w=JSON.parse(l);return {tags:w.tags,geometry:w.g.map(p=>({lat:p[0],lon:p[1]}))}}):[];
const ways=rd('w_'+id+'.jsonl').concat(rd('f_'+id+'.jsonl'));
const buf=kgBuild(ways);fs.writeFileSync('k2_'+id+'.kg',Buffer.from(buf));console.log(id,ways.length,buf.byteLength);
