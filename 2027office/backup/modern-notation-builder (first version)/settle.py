"""Fill every blank page: open a crowded hymn over the two facing pages instead."""
import json,re,subprocess,os
if os.path.exists('spread.json'): os.remove('spread.json')
S=set()
if os.path.exists('tuck.json'): os.remove('tuck.json')
TK={}
def state():
    subprocess.run('bash mk.sh 1 >mk.out 2>&1',shell=True); l=open('mnt_.log',errors='replace').read()
    return l,{int(a):int(b) for a,b in re.findall(r'HYMN (\d+) (\d+)',l)},{int(k):v for k,v in json.load(open('crowd.json')).items()}
def lone(H):   # pages holding only a few references
    subprocess.run('pdftotext -layout mnt_.pdf mn.t 2>/dev/null',shell=True); t=open('mn.t').read().split('\f'); P=set(H.values()); out=[]
    for i,p in enumerate(t[:-1]):
        n=i+1; ln=[x for x in p.split('\n') if x.strip()][1:]
        if n>6 and n<max(P) and n not in P and '(continued)' not in p and len(ln)<=9: out.append((n,len(ln)))
    return out
l,H,C=state(); lo=lone(H); print('lone references',lo)
for p,nl in lo:
    m=max(k for k in H if H[k]<p)
    if H[m]==p-1 and C[m][0]==1: TK[m]=nl*15+14
json.dump(TK,open('tuck.json','w')); l,H,C=state(); print('after tucking',lone(H))
for it in range(12):
    subprocess.run('bash mk.sh 1 >mk.out 2>&1',shell=True); l=open('mnt_.log',errors='replace').read()
    B=[(int(a),int(b)) for a,b in re.findall(r'BLANK (\d+) (\d+)',l)]; H={int(a):int(b) for a,b in re.findall(r'HYMN (\d+) (\d+)',l)}; C={int(k):v for k,v in json.load(open('crowd.json')).items()}
    print('round',it,'hymns placed',len(H),'blank pages',B)
    if not B: break
    n0=len(S)
    for p,n in B[:1] if it>8 else B:
        m=n-1; cand=[]
        while m>0 and C[m][0]==1:
            if H[m]%2==0 and C[m][3]>=5 and H.get(m-1)!=H[m]: cand.append(((C[m][1]>=3,C[m][3],C[m][1],-(n-m)),m))
            m-=1
        if cand: S.add(max(cand)[1])
        else: print('  no candidate before',n,'from',m,[(q,H[q],C[q]) for q in range(m+1,n)])
    json.dump(sorted(S),open('spread.json','w'))
    if len(S)==n0: break
print('lone at the end',lone(H))
print('opened over two pages:',sorted(S),[C[k] for k in sorted(S)])
