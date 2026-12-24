import re,glob,sys,unicodedata,collections,os
S=sys.argv[1] if len(sys.argv)>1 else '/home/claude/rev/src'
APPLY='--apply' in sys.argv
def lat(f):
    b=os.path.basename(f)
    if 'english' in b: return False
    if f.endswith('.gabc'): return True
    return bool(re.search(r'latin|marian|dominic--|litaniae|o_sacrum--latin|appendix',b))
files=[f for f in glob.glob(S+'/chants/*.gabc')+glob.glob(S+'/psalms/*.gabc')+glob.glob(S+'/varia/*.tex')+glob.glob(S+'/chants/*.tex') if lat(f)]
V='aeiouyæœë'
def base(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
ON={'st','sc','sp','str','spl','spr','scr','stl','gn','chr','ch','ph','th','sch','bl','br','cl','cr','dr','fl','fr','gl','gr','pl','pr','tr','qu','squ','phr','thr','sph','sm','sth','rh'}
PRE=['ad','ab','abs','ob','sub','in','red','per','trans','ex','dis','super','inter','circum','con','prod','post','præter','et','nec','ne']
def clean(t):
    t=re.sub(r'<v>\\uuline\{(.*?)\}</v>',r'\1',t);t=re.sub(r"<sp>'?ae</sp>",'æ',t);t=re.sub(r"<sp>'?oe</sp>",'œ',t);t=re.sub(r'<sp>.*?</sp>|<v>.*?</v>|<alt>.*?</alt>','',t);t=re.sub(r'</?[a-z]+>','',t)
    return re.sub(r'[{}]','',t)
res=collections.defaultdict(list)
def bodies(t,f):
    if f.endswith('.gabc'):
        i=t.index('%%')+2; return [(i,len(t))]
    o=[]
    for m in re.finditer(r'\\gabcsnippet\{',t):
        k=m.end();d=1
        while d: d+={'{':1,'}':-1}.get(t[k],0);k+=1
        o.append((m.end(),k-1))
    return o
for f in sorted(files):
    t=open(f,encoding='utf-8-sig').read();ed=[]
    for a,b in bodies(t,f):
        seg=t[a:b]
        toks=[(m.group(1),a+m.start(1),a+m.end(1)) for m in re.finditer(r'((?:[^()])*?)\(([^)]*)\)',seg,re.S)]
        for i in range(len(toks)-1):
            A,B=toks[i],toks[i+1]
            if re.search(r'^\s',B[0]) or not clean(B[0]) or not clean(A[0]).strip(): continue
            ca=clean(A[0]);cb=clean(B[0])
            la=base(re.split(r'\s',ca.strip())[-1]);lb=base(cb.strip())
            m1=re.search(r'([^%s]*)$'%V,la);m2=re.match(r'([^%s]*)'%V,lb)
            if not la or not lb or not re.search('[%s]'%V,la): continue
            c1=re.sub('[^a-z]','',m1[1]);c2=re.sub('[^a-z]','',m2[1])
            if lb[:2]=='qu' : c2='qu'
            cl=c1+c2
            if not cl: continue
            # u after q consonantal
            exp=None
            for n in range(1,len(cl)+1):
                o=cl[-n:]
                if len(o)==1 or o in ON: exp=n
            if len(c2)!=exp:
                w=ca.strip().split()[-1]+'-'+cb
                SK=re.search(r'^(sub|id|in|ex)$',la) and not la.startswith('sup') or (la=='ad' and lb.startswith('iu')) or la.endswith('red') or c1+c2 in('squ','sm','rh') or (la,lb[:2]) in (('sub','le'),)
                if APPLY and not SK: ed.append((A,B,exp-len(c2)))
                if APPLY and SK: continue
                res[(w,cl[:len(cl)-exp]+'|'+cl[-exp:])].append((os.path.basename(f),A,B,len(c2),exp,f))
    if APPLY and ed:
        t2=t
        for A,B,k in sorted(ed,key=lambda e:-e[0][1]):
            a0,a1,b0,b1=A[1],A[2],B[1],B[2];ra=t2[a0:a1];rb=t2[b0:b1]
            if k>0:
                assert re.fullmatch(r'[a-z]{%d}'%k,ra[-k:]),(ra,rb)
                mv=ra[-k:];ra=ra[:-k];rb=mv+rb
            else:
                assert re.match(r'[a-z]{%d}'%-k,rb),(ra,rb)
                mv=rb[:-k];rb=rb[-k:];ra=ra+mv
            t2=t2[:a0]+ra+t2[a1:b0]+rb+t2[b1:]
        raw=open(f,'rb').read();bom=raw[:3]==b'\xef\xbb\xbf'
        assert re.sub(r'\([^)]*\)','',t2)==re.sub(r'\([^)]*\)','',t)
        d=os.path.dirname(f)+'/backup';os.makedirs(d,exist_ok=True);bk=d+'/'+re.sub(r'(\.\w+)$',r'-before-hyphenation\1',os.path.basename(f))
        if not os.path.exists(bk): open(bk,'wb').write(raw)
        open(f,'wb').write((b'\xef\xbb\xbf' if bom else b'')+t2.encode())
for k,v in sorted(res.items(),key=lambda x:x[0][1]): print(k[1],k[0],len(v),sorted({x[0] for x in v})[:4])
