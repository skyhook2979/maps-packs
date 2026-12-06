import osmium,json,sys,time
exec(open('cat.py').read())
R={'hatay':(35.80,35.75,37.10,36.85),'adana':(36.35,34.95,38.10,36.30),'gaziantep_kilis':(36.55,36.60,37.60,38.00),
'osmaniye_maras':(36.9,36.0,38.3,37.6),'mersin':(36.0,33.3,37.4,35.0),'sanliurfa':(36.6,37.9,38.0,40.2)}
HW=set('motorway trunk primary secondary tertiary unclassified residential living_street service track road motorway_link trunk_link primary_link secondary_link tertiary_link'.split())
KEEP=('highway','name','name:ar','ref','oneway','junction','maxspeed','access','motor_vehicle','service')
fw={k:open('w_%s.jsonl'%k,'w') for k in R};fp={k:open('p_%s.jsonl'%k,'w') for k in R};fx={k:open('x_%s.jsonl'%k,'w') for k in R}
def nm(t):return (t.get('name:ar') or '',t.get('name') or '',t.get('name:en') or t.get('int_name') or '')
def addr(t):
    h=t.get('addr:housenumber')
    if not h:return None
    s=t.get('addr:street') or t.get('addr:place') or ''
    return (s+' '+h).strip()
def put(f,rec,la,lo):
    line=json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n'
    for k,(S,W,N,E) in R.items():
        if S<=la<=N and W<=lo<=E:f[k].write(line)
def hazard(t,la,lo):
    if t.get('highway')=='speed_camera' or t.get('enforcement')=='maxspeed':put(fx,['cam',la,lo,t.get('maxspeed','')],la,lo);return True
    if t.get('railway')=='level_crossing':put(fx,['rail',la,lo],la,lo);return True
    if t.get('entrance'):put(fx,['ent',la,lo,t.get('name') or t.get('addr:housenumber') or ''],la,lo);return True
    return False
cnt=[0,0,0];t0=time.time();n=0
fpc=osmium.FileProcessor(sys.argv[1]).with_locations('sparse_file_array,nodes.idx').with_filter(osmium.filter.EmptyTagFilter())
for o in fpc:
    n+=1
    if n%500000==0:print(n,cnt,int(time.time()-t0),flush=True)
    if o.is_node():
        t={x.k:x.v for x in o.tags}
        la,lo=o.location.lat,o.location.lon
        hazard(t,la,lo)
        if 'name' in t or 'name:ar' in t:
            put(fp,[cat(t)]+list(nm(t))+[la,lo],la,lo);cnt[0]+=1
        else:
            a=addr(t)
            if a:put(fp,['a','',a,'',la,lo],la,lo);cnt[0]+=1
    elif o.is_way():
        t={x.k:x.v for x in o.tags};hw=t.get('highway')
        isr=hw in HW;named=('name' in t or 'name:ar' in t);a=addr(t)
        if not isr and not named and not a:continue
        try:pts=[(p.location.lat,p.location.lon) for p in o.nodes if p.location.valid()]
        except Exception:continue
        if len(pts)<2:continue
        mnla=min(p[0] for p in pts);mxla=max(p[0] for p in pts);mnlo=min(p[1] for p in pts);mxlo=max(p[1] for p in pts)
        regs=[k for k,(S,W,N,E) in R.items() if mnla<=N and mxla>=S and mnlo<=E and mxlo>=W]
        if not regs:continue
        if isr:
            line=json.dumps({'tags':{k:t[k] for k in KEEP if k in t},'g':[[round(x,6),round(y,6)] for x,y in pts]},ensure_ascii=False,separators=(',',':'))+'\n'
            for k in regs:fw[k].write(line)
            cnt[1]+=1
            if named:
                ar,nn,en=nm(t);la,lo=pts[len(pts)//2]
                put(fp,['r',ar,nn,en,la,lo],la,lo)
        else:
            la=sum(p[0] for p in pts)/len(pts);lo=sum(p[1] for p in pts)/len(pts)
            if named and (hw is None or hw=='pedestrian'):
                c=cat(t)
                if not(c=='x' and not any(k in t for k in('amenity','shop','tourism','historic','leisure','building','natural','place','landuse'))):
                    put(fp,[c]+list(nm(t))+[la,lo],la,lo);cnt[2]+=1
            elif a and not named:
                put(fp,['a','',a,'',la,lo],la,lo);cnt[2]+=1
for d in (fw,fp,fx):
    for f in d.values():f.close()
print('DONE',cnt,int(time.time()-t0),flush=True)
