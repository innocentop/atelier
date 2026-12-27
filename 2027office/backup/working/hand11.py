"""Melody 11: accompaniments written by hand after the plan of the Divine Office Hymnal's melody 123."""
import json
S='C D Eb F G A Bb'.split()
def st(n):
    fl=n.startswith('Ab'); n='A'+n[2:] if fl else n; return S.index(n[:-1])+7*(int(n[-1])-4)-6,int(fl)
SE=[0,2,4,5,7,9,11]; semi=lambda s,f:12*(s//7)+SE[s%7]-f
A1=[(0,'D4 Bb3 Bb2'),(4,'C4 G3 Bb2'),(7,'D4 F3 Bb2'),(10,'Eb4 Bb3 Eb3'),(13,'C4 A3 F3'),(16,'G4 C4 Eb3'),(20,'D4 Bb3 G3'),(23,'F4 Bb3 D3'),(27,'C4 Bb3 F3'),(29,'C4 A3 F3'),(31,'C4 G3 Eb3'),(36,'Bb3 F3 D3'),(40,'C4 F3 D3'),(43,'Eb4 Bb3 G3'),(47,'Eb4 G3 Eb3'),(51,'Eb4 C4 Ab2'),(54,'Eb4 Bb3 C3'),(57,'C4 A3 F3')]
A2=[(0,'D4 Bb3 Bb2'),(4,'C4 G3 C3'),(5,'Bb3 G3 Eb3'),(7,'Bb3 F3 D3'),(10,'Eb4 Bb3 C3'),(13,'C4 ~A3 F3'),(16,'G4 C4 Eb3'),(20,'D4 Bb3 G3'),(22,'Eb4 Bb3 Eb3'),(23,'F4 Bb3 D3'),(25,'Eb4 Bb3 Eb3'),(27,'C4 Bb3 F3'),(29,'C4 A3 F3'),(31,'C4 G3 Eb3'),(34,'C4 G3 C3'),(36,'Bb3 F3 D3'),(40,'C4 F3 D3'),(43,'Eb4 Bb3 G3'),(46,'D4 Bb3 G3'),(47,'Eb4 G3 Eb3'),(51,'Eb4 C4 Ab2'),(54,'Eb4 Bb3 C3'),(57,'C4 ~A3 F3')]
M1=[(0,'Bb3 F3 D3'),(3,'Bb3 G3 C3'),(4,'C4 A3 F3')]; M2=[(0,'D4 Bb3 Bb2'),(3,'C4 G3 C3'),(4,'C4 A3 F3')]
def tr(T):
    o=[[],[],[]]
    for i,c in T:
        for q,n in zip(o,c.split()):
            d=.5 if n[0]=='~' else 0; s,f=st(n.lstrip('~'))
            if not q or q[-1][2:4]!=[s,f]: q.append([i,d,s,f,0])
    return o
def test(T,mel,first=None):
    pr=first
    for i,c in T:
        v=[semi(mel[i][0],mel[i][1])]+[semi(*st(n.lstrip('~'))) for n in c.split()]; assert v[0]>=v[1]>=v[2]>v[3],(i,c,v)
        if pr:
            p=[semi(mel[i-1][0],mel[i-1][1]) if i else pr[0]]+pr[1:]
            for a in range(4):
                for b in range(a+1,4):
                    if p[a]!=v[a] and p[b]!=v[b] and (p[a]-p[b])%12==(v[a]-v[b])%12 and (v[a]-v[b])%12 in(0,7): print('parallel',i,c,a,b)
        pr=v
        ds=[mel[k][0:2] for k in range(i,min([x for x,_ in T if x>i]+[len(mel)]))]; pc={x%12 for x in v[1:]}
        print(i,c,'melody',[('' if semi(*z)%12 in pc else '*')+S[(z[0]+6)%7]+('b' if z[1] else '') for z in ds])
    return pr
def put(x):
    e=test(A1,x['mel']); test(M1,x['am'],e); e=test(A2,x['mel']); test(M2,x['am'],e); x['org']=[tr(A1),tr(A2)]; x['oam']=[tr(M1),tr(M2)]
for f,k in(('melodies.json','n'),('/mnt/user-data/outputs/acc.json','name')):
    L=json.load(open(f)); x=[z for z in L if z[k] in('11','Melody 11')][0]; put(x) if k=='n' else x.update(org=[tr(A1),tr(A2)],oam=[tr(M1),tr(M2)]); json.dump(L,open(f,'w'),ensure_ascii=False,separators=(',',':'))
