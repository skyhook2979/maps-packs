import json,gzip,hashlib,os,shutil,subprocess,sys
R={'hatay':('هاتاي (أنطاكية، إسكندرون، ريحانلي)','Hatay',(35.80,35.75,37.10,36.85)),'adana':('أضنة (أضنة، سيحان، جيهان)','Adana',(36.35,34.95,38.10,36.30)),
'gaziantep_kilis':('غازي عنتاب وكلّس','Gaziantep and Kilis',(36.55,36.60,37.60,38.00)),'osmaniye_maras':('عثمانية وكهرمان مرعش','Osmaniye and Maras',(36.9,36.0,38.3,37.6)),
'mersin':('مرسين (مرسين، طرسوس، سيليفكه)','Mersin',(36.0,33.3,37.4,35.0)),'sanliurfa':('شانلي أورفا','Sanliurfa',(36.6,37.9,38.0,40.2))}
repo=os.environ.get('REPO','.');sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
P=json.load(open(repo+'/packs.json'));P['packs']=[p for p in P['packs'] if p['id'] not in R]
cov={}
for i,(ar,en,bb) in R.items():
    x={'cam':[],'rail':[],'ent':[]};seen=set()
    for l in open('x_%s.jsonl'%i,encoding='utf8'):
        r=json.loads(l);k=(r[0],round(r[1],5),round(r[2],5))
        if k in seen:continue
        seen.add(k)
        if r[0]=='cam':x['cam'].append([round(r[1],5),round(r[2],5),r[3]])
        elif r[0]=='rail':x['rail'].append([round(r[1],5),round(r[2],5)])
        else:x['ent'].append([round(r[1],5),round(r[2],5),r[3][:30]])
    xp='x_%s.json'%i;json.dump(x,open(xp,'w'),ensure_ascii=False,separators=(',',':'))
    subprocess.run('gzip -9 -f -k k2_%s.kg'%i,shell=True,check=True)
    shutil.copy('k2_%s.kg.gz'%i,repo+'/packs/k_%s.kg.gz'%i)
    for f in ('p_%s.gz'%i,xp):shutil.copy(f,repo+'/packs/'+f)
    st=json.load(open('st_%s.json'%i));nw=sum(1 for _ in open('w_%s.jsonl'%i))
    cov[i]=dict(roads=nw,**st,cam=len(x['cam']),rail=len(x['rail']),ent=len(x['ent']))
    P['packs'].append({'id':i,'name':ar,'en':en,'bb':list(bb),'kg':'packs/k_%s.kg.gz'%i,'kgsz':os.path.getsize('k2_%s.kg.gz'%i),'kgsha':sha('k2_%s.kg.gz'%i),
      'poi':'packs/p_%s.gz'%i,'poisz':os.path.getsize('p_%s.gz'%i),'poisha':sha('p_%s.gz'%i),'x':'packs/'+xp,'xsz':os.path.getsize(xp),'xsha':sha(xp)})
json.dump(P,open(repo+'/packs.json','w'),ensure_ascii=False,indent=1)
json.dump(cov,open('coverage.json','w'),ensure_ascii=False,indent=1);print(json.dumps(cov,indent=1))
