"""Compares every note and word of the modern-notation Compline book with the GABC files, read a second time in another way."""
import re,os,sys
import compline as K
T=open(K.NAME+'--scores.tex',encoding='utf-8').read(); DEG=[0,2,4,5,7,9,11]
calls=lambda s:re.findall(r'\\(N|H|B|A|R|V|T)\{([^{}]*)\}\{([^{}]*)\}(?:\{((?:[^{}]|\{[^{}]*\})*)\})?(?:\{([^{}]*)\})?',s)
def norm(x):
    x=re.sub(r'\\kern0\.12em|\\(textit|uline|uuline|Rbar|Vbar|GreStar|grecross)|<[^>]*>','',x); return re.sub(r'[^a-zæœáéíóúýǽëïœ́]','',x.lower())
def gabc(b):
    b=re.sub(r'(?m)(?<!\\)%.*$','',b); b=b.replace("<sp>'ae</sp>",'ǽ'); b=re.sub(r'<sp>[RV]/</sp>|<v>\\(grecross|relax\{\}|\$[^$]*\$)</v>|<alt>.*?</alt>|\[[^\]]*\]','',b); b=re.sub(r'<v>\\\w+\{(.)\}</v>',r'\1',b)
    do=None;N=[];X='';V=[]
    for x,n in re.findall(r'((?:<[^>]*>|[^()<])*)\(([^)]*)\)',b):
        X+=norm(x); m=re.fullmatch(r'\s*([cf])b?(\d)\s*',n)
        if m: do=2*int(m[2])+1+(4 if m[1]=='f' else 0); continue
        n=re.sub(r'r\d|[;,:]\d|[zZ]','',n); fl=set()
        for c,s in re.findall(r'([a-nA-N])([xXyY]?)',n):
            d='abcdefghijklmn'.index(c.lower())-do
            if s: (fl.add if s in 'xX' else fl.discard)(d); continue
            N.append(72+12*(d//7)+DEG[d%7]-(d in fl))
    return N,X
def engraved(t):
    N=[];X=''
    for sy in t.split('\\Y{')[1:]:
        g=calls(sy[sy.index('}{')+2:]); ns=sorted((float(a),float(b)) for k,a,b,_,_ in g if k in 'NHB'); st={}
        acc=[(float(a),float(b),c) for k,a,b,c,_ in g if k=='A']; sig={}; nk=0
        for a,b,c in acc:
            if abs(a-(3.6*4.7+nk*1.02*4.7))<.11: sig[round(b/2.35)%7]=1 if 'sharp' in c else -1; nk+=1
        ev=[(float(a),0,None) for k,a,b,c,d in g if k=='R' and d in('4.70','9.40','18.80')]+[(a,1,(b,c)) for a,b,c in acc[nk:]]+[(a,2,b) for a,b in ns]
        st=dict(sig)
        for x,k,v in sorted(ev,key=lambda e:(e[0],e[1])):
            if k==0: st=dict(sig)
            elif k==1: st[round(v[0]/2.35)%7]={'accidentals.flat':-1,'accidentals.natural':0,'accidentals.sharp':1}[v[1]]
            else: p=round(v/2.35); q=p-5; N.append(72+12*(q//7)+DEG[q%7]+st.get(p%7,0))
        ts=[(float(b),float(a),c) for k,a,b,c,_ in g if k=='T']
        if ts:
            y0=max(b for b,_,_ in ts); X+=''.join(norm(c) for b,a,c in sorted((x for x in ts if y0-9<x[0] or x[0]<y0-11.5),key=lambda x:(-round(x[0],1),x[1])))
    return N,X
def main():
    K.transform(); bad=0; n=0; notes=0
    for k in K.SRC:
        if K.HYM.match(k): continue
        t=re.search(r'\\score\{'+re.escape(k)+r'\}\{(.*)\}\n',T)[1]; a,x=gabc(K.SRC[k]); b,y=engraved(t); n+=1; notes+=len(a)
        d={q-p for p,q in zip(a,b)}
        if len(a)!=len(b) or len(d)!=1 or x!=y: bad+=1; print('DIFFERENT',k,len(a),len(b),d if len(d)<6 else '',''if x==y else next((x[max(0,i-9):i+12],y[max(0,i-9):i+12]) for i in range(max(len(x),len(y))) if x[i:i+1]!=y[i:i+1]))
        m=re.search(r'\\score\{'+re.escape(k)+r'@chart\}\{(.*)\}\n',T)
        if m:       # chart form: words of each verse
            hs=[]
            for sy in m[1].split('\\Y{')[1:]:
                g=calls(sy[sy.index('}{')+2:]); rows=[float(b) for q,a,b,c,_ in g if q=='V']; hs.append([''.join(norm(c) for yy,a,c in sorted(((float(b),float(a),c) for q,a,b,c,_ in g if q=='T' and lo<float(b)<=hi+.05),key=lambda z:(-z[0],z[1]))) for hi,lo in zip(rows,rows[1:]+[-999])])
            w=''.join(p+q for p,q in zip(*hs)); n+=1
            if w!=x: bad+=1; print('DIFFERENT chart',k,w[:80],x[:80])
    # hymns
    for k in [k for k in K.SRC if K.HYM.match(k) and not k.endswith('--doxologies')]:
        t=re.search(r'\\score\{'+re.escape(k)+r'\}\{(.*)\}\n',T)[1]; K.HT[k]=K.hymn_text(k); do,G,am,alts,last=K.groups(k); L={}
        for sy in t.split('\\Y{')[1:]:
            g=calls(sy[sy.index('}{')+2:]); nn=engraved('\\Y{'+sy)[0]
            for q,_,b,lb,_ in g:
                if q=='V': r=L.setdefault(lb,[[],'']); r[0]+=nn; r[1]+=''.join(norm(c) for a,c in sorted((float(a),c) for z,a,bb,c,_ in g if z=='T' and abs(float(bb)-float(b))<.06))
        src=[]; text=re.sub(r'<alt>.*?</alt>','',K.HT[k]); clefs=re.match(r'\s*\([cf]\d\)',text)[0]
        V=[gabc(clefs+v) for v in text[len(clefs):].split('(::)') if v.strip()]; V=[v for v in V if v[1] not in('amen','') ] ; A=gabc(clefs+[v for v in text[len(clefs):].split('(::)') if norm(re.sub(r'\([^)]*\)','',v))=='amen'][-1])
        labs=[l for g in G for l in g[0]]; lastl=max(L,key=lambda l:(labs.index(l) if l in labs else 99)); n+=1
        for l,v in zip(labs,V):
            a,x=L[l]; notes+=len(v[0]); d={q-p for p,q in zip(v[0],a)}
            if len(d)!=1 or x not in(v[1],v[1]+'amen') or len(a) not in(len(v[0]),len(v[0])+len(A[0])): bad+=1; print('DIFFERENT hymn',k,l,len(v[0]),len(a),x[:50],v[1][:50])
        if len(labs)!=len(V): bad+=1; print('DIFFERENT hymn verses',k,labs,len(V))
    print('scores compared',n,'notes',notes,'different',bad); return bad
if __name__=='__main__': sys.exit(1 if main() else 0)
