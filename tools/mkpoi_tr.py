import json,re,gzip,sys,os
FM=str.maketrans({'ı':'i','İ':'i','I':'i','ğ':'g','Ğ':'g','ş':'s','Ş':'s','ç':'c','Ç':'c','ö':'o','Ö':'o','ü':'u','Ü':'u','â':'a','î':'i','û':'u'})
def tl(s):return s.translate(FM).lower()
L2={'ş':'ش','ç':'تش','ğ':'غ','ö':'و','ü':'و','ı':'ي'}
L1={'a':'ا','b':'ب','c':'ج','d':'د','e':'ي','f':'ف','g':'ك','h':'ه','i':'ي','j':'ج','k':'ك','l':'ل','m':'م','n':'ن','o':'و','p':'ب','r':'ر','s':'س','t':'ت','u':'و','v':'ف','y':'ي','z':'ز'}
def toar(s):
    s=s.lower();o=''
    for ch in s:
        if ch in L2:o+=L2[ch]
        elif ch in L1:o+=L1[ch]
        elif ch.isspace() or ch.isdigit():o+=ch
    return re.sub(r'\s+',' ',o).strip()
def nr(s):return re.sub(r'[\u064B-\u0652\u0640]','',s).replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه').lower()
for rid in sys.argv[1:]:
    seen=set();out=[];st={'poi':0,'addr':0,'road':0}
    for l in open('p_%s.jsonl'%rid,encoding='utf8'):
        c,ar,n,en,la,lo=json.loads(l)
        disp=n or ar or en
        if not disp:continue
        if ar and n and ar!=n:disp=n+' ('+ar+')'
        elif en and en!=disp and re.search('[\u0600-\u06ff]',disp):disp=disp+' ('+en+')'
        toks=[]
        for x in (ar,n,en):
            if x:toks.append(nr(x))
        if n:
            toks.append(tl(n));toks.append(toar(n))
        tok=' '.join(dict.fromkeys(t for t in toks if t))
        key=(c,disp,round(la,3),round(lo,3))
        if key in seen:continue
        seen.add(key);out.append('%s\t%s\t%.5f\t%.5f\t%s'%(tok,disp.replace('\t',' ').replace('\n',' '),la,lo,c))
        st['addr' if c=='a' else 'road' if c=='r' else 'poi']+=1
    gzip.open('p_%s.gz'%rid,'wt',compresslevel=9,encoding='utf8').write('\n'.join(out)+'\n')
    print(rid,json.dumps(st),os.path.getsize('p_%s.gz'%rid))
    json.dump(st,open('st_%s.json'%rid,'w'))
