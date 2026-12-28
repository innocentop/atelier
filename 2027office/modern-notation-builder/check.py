import re,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; M=open(R+'Hymnal-Divine-Office-2027--Chant-Notation.tex',encoding='utf-8').read().split('\n'); T=open('mn.tex',encoding='utf-8').read()
F=[re.search(r'gregorioscore\{chants/([^}]*)\}',l)[1] for l in M if 'gregorioscore{' in l]; MEL=[re.search(r'\\textsc\{([^}]*)\}',l)[1] for l in M if 'gregorioscore{' in l]
B=[l for l in T.split('\n') if re.search(r'\\H[NU]\{\d',l) and 'newcommand' not in l]; assert len(B)==len(F)
DEG=[0,2,4,5,7,9,11]
def gab(f):
    b=open(R+'chants/'+f+'.gabc',encoding='utf-8').read().split('%%\n',1)[1]; do=None; V=[];c=[];t=''; W=[]
    for x,n in re.findall(r'((?:<[^>]*>|[^()])*)\(([^)]*)\)',b):
        n=n.strip(); m=re.match(r'([cf])b?(\d)$',n); t+=x
        if m: do={'1':3,'2':5,'3':7,'4':9}[m[2]]+(4 if m[1]=='f' else 0); continue      # a=0 ... line letters d f h j
        if n[:1] in ':;,' and n:
            c.append('|')
            if n.startswith('::'): V.append(c); W.append(t); c=[]; t=''
            continue
        fl=set()
        for q in re.finditer(r'([a-mA-M])([XYxy]?)',n.replace('v','')):
            d=ord(q[1].lower())-97-do
            if q[2]: (fl.add if q[2] in 'Xx' else fl.discard)(d); continue
            o,g=divmod(d,7); c.append(72+12*o+DEG[g]-(d in fl))
    return V,W
def groups_(s): # all macro calls in order
    return re.findall(r'\\(N|H|A|R|V|T|S|D)\{([^{}]*)\}\{([^{}]*)\}(?:\{((?:[^{}]|\{[^{}]*\})*)\})?(?:\{([^{}]*)\})?',s)
norm=lambda x:re.sub(r"[^a-zæœáéíóúýǽ’]",'',re.sub(r'\\kern0\.12em|\\textit','',x).lower())
bad=0;tot=0;shifts={};rng={}
for f,l,mel in zip(F,B,MEL):
    V,W=gab(f); am=V[-1]; vs=[(v,w) for v,w in zip(V[:-1],W[:-1]) if re.sub(r'[\W\d]','',re.sub(r'<[^>]*>','',w)).lower()!='amen']
    # engraved
    lines={}   # label -> notes, text
    order=[]
    for sy in l.split('\\Y{')[1:]:
        g=groups_(sy[sy.index('}{')+2:]); 
        acc=[(float(a),float(b),c) for k,a,b,c,_ in g if k=='A']; ns=sorted((float(a),float(b)) for k,a,b,_,_ in g if k in'NH')
        bars=sorted(float(a) for k,a,b,c,d in g if k=='R' and d in('4.70','9.40','18.80'))
        x0=ns[0][0]-7; sig={}; 
        for a,b,c in acc:
            if a<ns[0][0]-9.5 or (a<4*4.7+12 and (a-3.6*4.7)%(1.02*4.7)<.2 and a<ns[0][0]-6.0 and False): sig[round(b/2.35)%7]=1 if 'sharp' in c else -1
        st=dict(sig); seq=[]
        ev=sorted([(a,0,None) for a in bars]+[(a+ (0),1,(b,c)) for a,b,c in acc if a>=ns[0][0]-9.5]+[(a,2,b) for a,b in ns],key=lambda e:(e[0],e[1]))
        for x,k,v in ev:
            if k==0:
                st=dict(sig)
                if not seq or seq[-1]!='|': seq.append('|')
            elif k==1: st[round(v[0]/2.35)%7]={'accidentals.flat':-1,'accidentals.natural':0,'accidentals.sharp':1}[v[1]]
            else:
                p=round(v/2.35); s2=p-5; o,gg=divmod(s2,7); seq.append(72+12*o+DEG[gg]+st.get(p%7,0))
        rows=[(float(b),c) for k,a,b,c,_ in g if k=='V']
        for y,lb in rows:
            tx=''.join(c for a,c in sorted((float(a),c) for k,a,b,c,_ in g if k=='T' and abs(float(b)-y)<.06 and c!='-'))
            if lb not in lines: lines[lb]=[[],'']; order.append(lb)
            lines[lb][0]+=seq if True else []; lines[lb][1]+=tx
    if len(order)==len(vs)+1 and norm(lines[order[-1]][1])=='amen': x=order.pop(); lines[order[-1]][0]+=lines[x][0]; lines[order[-1]][1]+='amen'
    ok=len(order)==len(vs); why='count %d/%d'%(len(order),len(vs)) if not ok else ''
    for lb,(v,w) in zip(order,vs):
        e=lines[lb]; w=re.sub(r'<alt>.*?</alt>|<v>\\phantom.*?</v>','',w); w=re.sub(r'</?i>','',w); want=norm(re.sub(r'<v>.*?</v>','',w)); got=norm(e[1]); last=lb==order[-1]
        a=[x for x in v if x!='|']; b=[x for x in e[0] if x!='|']; amn=[x for x in am if x!='|']
        d=b[0]-a[0] if b else 99
        if len(b)==len(a)+len(amn): b2=b[len(a):]; b=b[:len(a)]; okam=[x-d for x in b2]==amn
        else: okam=not last
        if [x-d for x in b]!=a: ok=False; why+=' notes v%s %s'%(lb,[(i,x-d,y) for i,(x,y) in enumerate(zip(b,a)) if x-d!=y][:3] or (len(b),len(a)))
        if last and not okam: ok=False; why+=' amen'
        if got not in(want,want+'amen'): ok=False; why+=' text v%s %r %r'%(lb,got[:60],want[:60])
        shifts.setdefault(mel,set()).add(d); tot+=1; r=rng.setdefault(mel,[99,0]); r[0]=min([r[0]]+b);r[1]=max([r[1]]+b)
    if not ok: bad+=1; print(f,why[:300]) if bad<12 else None
print('hymns with differences',bad,'verses checked',tot); print('melodies with more than one key',{k:v for k,v in shifts.items() if len(v)>1}); print('lowest',min(r[0] for r in rng.values()),'highest',max(r[1] for r in rng.values()),[k for k,r in rng.items() if r[0]<59 or r[1]>74])
