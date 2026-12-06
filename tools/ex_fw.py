import osmium,json,sys,time
R={'hatay':(35.80,35.75,37.10,36.85),'adana':(36.35,34.95,38.10,36.30),'gaziantep_kilis':(36.55,36.60,37.60,38.00),
'osmaniye_maras':(36.9,36.0,38.3,37.6),'mersin':(36.0,33.3,37.4,35.0),'sanliurfa':(36.6,37.9,38.0,40.2)}
FW=set('footway path pedestrian steps cycleway bridleway'.split())
KEEP=('highway','name','footway','access','foot','indoor','surface','incline')
f={k:open('f_%s.jsonl'%k,'w') for k in R};cnt={k:0 for k in R};sw={k:0 for k in R}
n=0;t0=time.time()
for o in osmium.FileProcessor(sys.argv[1]).with_locations('sparse_file_array,nodes.idx').with_filter(osmium.filter.KeyFilter('highway')):
    if not o.is_way():continue
    t={x.k:x.v for x in o.tags}
    if t.get('highway') not in FW:continue
    if t.get('access') in('no','private') or t.get('foot') in('no','private') or t.get('indoor')=='yes':continue
    try:pts=[(p.location.lat,p.location.lon) for p in o.nodes if p.location.valid()]
    except Exception:continue
    if len(pts)<2:continue
    mnla=min(p[0] for p in pts);mxla=max(p[0] for p in pts);mnlo=min(p[1] for p in pts);mxlo=max(p[1] for p in pts)
    line=json.dumps({'tags':{k:t[k] for k in KEEP if k in t},'g':[[round(x,6),round(y,6)] for x,y in pts]},ensure_ascii=False,separators=(',',':'))+'\n'
    for k,(S,W,N,E) in R.items():
        if mnla<=N and mxla>=S and mnlo<=E and mxlo>=W:
            f[k].write(line);cnt[k]+=1
            if t.get('footway')=='sidewalk' or t.get('footway')=='crossing':sw[k]+=1
print(cnt,sw,int(time.time()-t0))
