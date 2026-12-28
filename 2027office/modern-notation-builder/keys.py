"""Choose one written key per melody. Notes are read as sounding an octave lower (men)."""
import re,os,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; SRC=R+'Hymnal-Divine-Office-2027--Chant-Notation.tex'
DEG=[0,2,4,5,7,9,11]
TK=re.compile(r'((?:<[^>]*>|[^()])*)\(([^)]*)\)')
def clef(b):
    m=re.match(r'\s*\((c|f)(b?)(\d)\)',b); r=ord('bdfhj'[int(m[3])])-97 if int(m[3])<4 or True else 0
    return b[m.end():],(r if m[1]=='c' else r+4)
def notes(n,do):
    """[(steps from C5-as-do, flat?)] ; a flat lasts to the end of the syllable group"""
    out=[];flat=set();n=re.sub(r'[^a-nA-NxXyY_]','',n.replace('v',''))
    for q in re.finditer(r'([a-nA-N])([xXyY]?)(_*)',n):
        d=ord(q[1].lower())-97-do
        if q[2] in('x','X') and q[2]: flat.add(d); continue
        if q[2]: flat.discard(d); continue
        out.append([d,d in flat,False])
        for k in range(1,len(q[3])+1): out[-k][2]=True
    return out
def tokens(b,do0):
    """(text, notes) pairs; after a change of clef the letters are rewritten for the first clef"""
    sh=0;pre=''
    for x,n in TK.findall(b):
        m=re.match(r'\s*([cf])b?(\d)\s*$',n)
        if m:
            _,d=clef('(%s)'%n.strip()); sh=do0-d; pre+=x; continue
        if sh and n[:1] not in ':;,':
            up=lambda c:chr(ord(c)+sh)
            n=re.sub(r'[a-mA-M]',lambda q:up(q[0]),n); assert not re.search(r'[o-uO-U]',n.replace('v','')),n
        yield pre+x,n; pre=''
SH={0:0,2:1,5:3,-5:-3,-2:-1,-3:-2,3:2}
ACC={0:0,2:2,5:-1,-5:1,-2:-2,-3:3,3:-3}
def table():
    s=open(SRC,encoding='utf-8').read(); M={}
    for l in s.split('\n'):
        if 'gregorioscore{' not in l: continue
        f=re.search(r'chants/([^}]*)\}',l)[1]; k=re.search(r'\\textsc\{([^}]*)\}',l)[1]; b,do=clef(open(R+'chants/'+f+'.gabc',encoding='utf-8').read().split('%%\n',1)[1])
        d=M.setdefault(k,dict(p=[],b=[0,0],n=0)); d['n']+=1
        for x,n in tokens(b,do):
            if n[:1] in ':;,': continue
            for st,fl,_ in notes(n,do):
                o,g=divmod(st,7); d['p'].append(72+12*o+DEG[g]-fl)
                if g==6: d['b'][fl]+=1
    K={}
    for k,d in M.items():
        nf,fl=d['b']; sig=fl>0 and fl>=.6*(nf+fl); P=d['p']; lo,hi,mean=min(P),max(P),sum(P)/len(P); best=[]
        for sh in SH:
            a=ACC[sh]-(1 if sig else 0)
            if abs(a)>2: continue
            c=3*max(0,hi+sh-74)+2.2*max(0,59-lo-sh)+.8*max(0,60-lo-sh>0)+.8*abs(mean+sh-67.3)+.85*abs(a)
            best.append((c,sh,a))
        best.sort(); K[k]=(best[0][1],sig,best[0][2]); d.update(lo=lo,hi=hi,mean=mean,best=best[:3])
    return K,M
if __name__=='__main__':
    NM='C C# D Eb E F F# G Ab A Bb B'.split(); nm=lambda p:NM[p%12]+str(p//12-1)
    K,M=table()
    for k,(sh,sig,a) in sorted(K.items(),key=lambda x:(len(x[0]),x[0])):
        d=M[k]; print('%-15s n=%2d  as is %s–%s mean %.1f | shift %+d, %s → %s–%s mean %.1f | next %s'%(k,d['n'],nm(d['lo']),nm(d['hi']),d['mean'],sh,('%d%s'%(abs(a),'#' if a>0 else 'b' if a else '')),nm(d['lo']+sh),nm(d['hi']+sh),d['mean']+sh,[(q[1],q[2],round(q[0]-d['best'][0][0],1)) for q in d['best'][1:]]))
    print(collections.Counter(v[2] for k,v in K.items() for _ in range(M[k]['n'])))
