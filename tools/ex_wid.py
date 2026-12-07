import osmium,json
# turn restrictions: single from-way, single to-way, via node (relations only)
nr=0
with open('r_all.jsonl','w') as fr:
    for o in osmium.FileProcessor(__import__('sys').argv[1],osmium.osm.RELATION):
        t={x.k:x.v for x in o.tags}
        if t.get('type')!='restriction' or not t.get('restriction'):continue
        f=[m.ref for m in o.members if m.role=='from' and m.type=='w'];to=[m.ref for m in o.members if m.role=='to' and m.type=='w']
        via=[m for m in o.members if m.role=='via']
        if len(f)!=1 or len(to)!=1 or any(m.type=='w' for m in via):continue
        fr.write(json.dumps([t['restriction'],f[0],to[0],t.get('except','')],separators=(',',':'))+'\n');nr+=1
print('restrictions',nr,flush=True)
import osmium,json,sys,time
R={'hatay':(35.80,35.75,37.10,36.85),'adana':(36.35,34.95,38.10,36.30),'gaziantep_kilis':(36.55,36.60,37.60,38.00),
'osmaniye_maras':(36.9,36.0,38.3,37.6),'mersin':(36.0,33.3,37.4,35.0),'sanliurfa':(36.6,37.9,38.0,40.2)}
HW=set('motorway trunk primary secondary tertiary unclassified residential living_street service track road motorway_link trunk_link primary_link secondary_link tertiary_link'.split())
KEEP=('highway','name','name:ar','ref','oneway','junction','maxspeed','access','motor_vehicle','service')
fw={k:open('ww_%s.jsonl'%k,'w') for k in R};t0=time.time()
for o in osmium.FileProcessor(sys.argv[1]).with_locations('sparse_file_array,nodes.idx').with_filter(osmium.filter.EmptyTagFilter()):
    if not o.is_way():continue
    t={x.k:x.v for x in o.tags}
    if t.get('highway') not in HW:continue
    try:pts=[(p.location.lat,p.location.lon) for p in o.nodes if p.location.valid()]
    except Exception:continue
    if len(pts)<2:continue
    a=min(p[0] for p in pts);b=max(p[0] for p in pts);c=min(p[1] for p in pts);d=max(p[1] for p in pts)
    line=json.dumps({'id':o.id,'tags':{k:t[k] for k in KEEP if k in t},'g':[[round(x,6),round(y,6)] for x,y in pts]},ensure_ascii=False,separators=(',',':'))+'\n'
    for k,(S,W,N,E) in R.items():
        if a<=N and b>=S and c<=E and d>=W:fw[k].write(line)
for f in fw.values():f.close()
print('DONE',int(time.time()-t0),flush=True)
