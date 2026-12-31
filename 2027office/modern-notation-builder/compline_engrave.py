"""Engraving for the modern-notation Compline book: continuous chants, psalm tones and canticles in chart form.
Uses the drawing commands and measurements of the Hymnal (modern.py)."""
import re,os,json,math
import modern as M
from keys import DEG
SP,NH,W=M.SP,M.NH,M.W; r1=M.r1; rule=M.rule
FD=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'compline-widths.json'),encoding='utf-8'))
FS=10.5
SPECIAL={'\\Rbar{}':6.52,'\\Vbar{}':7.38,'\\grecross{}':7.69,'\\GreStar{}':5.08}
def wid(s,st='r'): return sum(FD[st].get(c,500) for c in s)*FS/1000
BR=2.18*SP            # width of the reciting note
# ---------------------------------------------------------------- reading
class Txt:
    """tex and width of a piece of text"""
    def __init__(s,runs):
        s.runs=[(a,b) for a,b in runs if b]; s.tex='';s.w=0
        for st,t in s.runs:
            if st=='x': s.tex+=t; s.w+=SPECIAL[t]; continue
            tt=t.replace("'",'’'); s.w+=wid(tt,'i' if st=='i' else 'r')
            s.tex+={'r':'%s','i':'\\textit{%s}','u':'\\uline{%s}','d':'\\uuline{%s}'}[st]%tt
    def __bool__(s): return bool(s.runs)
    def __add__(s,o): return Txt(s.runs+o.runs)
    def plain(s): return ''.join(t for a,t in s.runs if a!='x')
def runs(t):
    """markup -> runs"""
    t=re.sub(r'<v>\\relax\{\}</v>|<nlba>|</nlba>|<eu>|</eu>','',t)
    t=t.replace("<sp>'ae</sp>",'ǽ').replace("<sp>'æ</sp>",'ǽ').replace('<sp>-</sp>','-')
    out=[];i=0;st='r';b=''
    def push():
        nonlocal b
        if b: out.append((st,b)); b=''
    while i<len(t):
        for pat,sty in ((r'<sp>R/</sp>\.?','\\Rbar{}'),(r'<sp>V/</sp>\.?','\\Vbar{}'),(r'<v>\\grecross</v>','\\grecross{}'),(r'<v>\\Rbar</v>\.?','\\Rbar{}'),(r'<v>\\Vbar</v>\.?','\\Vbar{}')):
            m=re.match(pat,t[i:])
            if m: push(); out.append(('x',sty)); i+=m.end(); b='.' if m[0].endswith('.') else ''; break
        else:
            m=re.match(r'<v>\\(uuline|uline|textit)\{([^}]*)\}</v>',t[i:])
            if m: push(); out.append(({'uuline':'d','uline':'u','textit':'i'}[m[1]],m[2])); i+=m.end(); continue
            m=re.match(r'<(/?)(i|ul|b|sc|c)>',t[i:])
            if m: push(); st='r' if m[1] else {'i':'i','ul':'u'}.get(m[2],'r'); i+=m.end(); continue
            assert t[i]!='<',t
            if t[i]=='*': push(); out.append(('x','\\GreStar{}'))
            elif t[i]=='+': b+='†'
            elif t[i] in '{}': pass
            else: b+=t[i]
            i+=1
    push(); return out
def strip(rs):
    rs=[(a,re.sub(r'\s+',' ',b) if a!='x' else b) for a,b in rs]
    while rs and rs[0][0]!='x' and not rs[0][1].strip(): rs=rs[1:]
    while rs and rs[-1][0]!='x' and not rs[-1][1].strip(): rs=rs[:-1]
    if rs and rs[0][0]!='x': rs[0]=(rs[0][0],rs[0][1].lstrip())
    if rs and rs[-1][0]!='x': rs[-1]=(rs[-1][0],rs[-1][1].rstrip())
    return [x for x in rs if x[1]]
class El: pass
def prefix(rs):
    """a verse number, versicle sign or rubric before the syllable: hung to the left of the note"""
    p=[];s=list(rs)
    while s:
        a,b=s[0]
        if a=='x' and len(s)>1 and b!='\\GreStar{}':
            p.append(s.pop(0))
            m=re.match(r'\.\s*',s[0][1]) if s[0][0]=='r' else None
            if m: p.append(('r','. ')); s[0]=(s[0][0],s[0][1][m.end():])
            if s and not s[0][1]: s.pop(0)
            continue
        m=re.match(r'\d+[ab]?\.\s*',b) if a=='r' else None
        if m: p.append(('r',m[0].strip()+' ')); s[0]=(a,b[m.end():]); 
        elif a=='i' and len(s)>1 and re.search(r'[.:]\s*$',b): p.append((a,b.strip())); p.append(('r',' ')); s.pop(0)
        else: break
        if s and not s[0][1].strip(): s.pop(0)
    return p,strip(s)
def syl_notes(n,do):
    """[segments]; segment = list of dict(st,fl,ep,rec,acc)"""
    n=re.sub(r'\[[^\]]*\]','',n)
    out=[]; flat=set(); segs=re.split(r'/+(?!$)|\s+',n.strip())
    for sg in segs:
        S=[]
        sg=sg.replace('v','')
        for q in re.finditer(r'([a-nA-N])([xXyY]?)((?:r\d|r|_|~|<|>|[qwsoVz0-9.\'])*)',sg):
            d=ord(q[1].lower())-97-do
            if q[2]: (flat.add if q[2] in 'xX' else flat.discard)(d); continue
            m=q[3]; S.append(dict(st=d,fl=d in flat,ep='_' in m,rec=bool(re.search(r'r(?!\d)',m)),acc=bool(re.search(r'r1',m))))
            for k in range(2,m.count('_')+1):
                if k<=len(S): S[-k]['ep']=True
        if S: out.append(S)
    return out
def merge(segs):
    """neumes of one syllable: few notes under one slur; single notes join the neume beside them"""
    if sum(map(len,segs))<=5: return [sum(segs,[])]
    o=[]
    for s in segs:
        if o and (len(s)==1 or len(o[-1])==1) and len(o[-1])+len(s)<=6: o[-1]=o[-1]+s
        else: o.append(list(s))
    return o
def read(body):
    """gabc body -> list of elements: k = n (notes), b (bar), t (words without notes), z (line end)"""
    body=re.sub(r'(?m)(?<!\\)%.*$','',body); b,do=M.clef(body.lstrip('\ufeff \n')); do0=do; E=[]; pend='';hang=[];joined=False
    for m in re.finditer(r'((?:<v>.*?</v>|<[^>]*>|[^()<])*)\(([^)]*)\)',b):
        raw,n=m[1],m[2].strip(); raw=re.sub(r'<alt>.*?</alt>','',raw)
        c=re.fullmatch(r'([cf])b?(\d)',n)
        if c: _,do=M.clef('(%s)'%n); pend+=raw; continue
        if re.fullmatch(r'[zZ][-+0]*',n): E.append(dict(k='z')); pend+=raw; continue
        new=raw[:1].isspace() or not E or (E[-1]['k']=='b' and not E[-1].get('inner')) or bool(pend[:1].isspace() if pend else False); raw=pend+raw; pend=''
        tr=re.search(r'\[([^\]]*)\]',raw); trx=None
        if tr: trx=strip(runs(tr[1])); raw=raw.replace(tr[0],'')
        rs=strip(runs(raw))
        if joined and rs: new=False
        if n[:1] in ':;,' and n[:1]:
            e=dict(k='b',bar=n,tx=Txt([]))
            if rs and rs[0][0]=='i': hang=rs+[('r',' ')]          # a rubric after the bar
            else: e['tx']=Txt(rs)
            E.append(e); continue
        if not re.sub(r'[/\s!]','',n):
            if rs: E.append(dict(k='t',tx=Txt(rs)))
            continue
        p,rs=prefix(rs); p=hang+p; hang=[]
        joined=False
        if rs and rs[-1][0]!='x' and rs[-1][1].endswith('-'): joined=True; rs[-1]=(rs[-1][0],rs[-1][1][:-1]); rs=[x for x in rs if x[1]]
        # bars inside a melisma or a psalm tone
        parts=re.split(r'(::|[:;,]\d*)',n); first=True
        for q in parts:
            q=q.strip()
            if not q.strip('/ !'): continue
            if q[0] in ':;,': E.append(dict(k='b',bar=q,tx=Txt([]),inner=True)); continue
            sg=syl_notes(q,do)
            if not sg: continue
            if any(x['rec'] for s in sg for x in s) or (not rs and not p and ' ' in q): sg=[[x] for s in sg for x in s]; tone=True
            else: sg=merge(sg); tone=False
            for s in sg:
                E.append(dict(k='n',ns=s,new=new if first else tone,cont=not first and not tone,pre=Txt(p) if first else Txt([]),tx=Txt(rs) if first else Txt([]),tr=Txt(trx) if first and trx else Txt([]),tone=tone)); first=False
    return E
def flats(E):
    b=[0,0]
    for e in E:
        if e['k']=='n':
            for x in e['ns']:
                if x['st']%7==6: b[x['fl']]+=1
    return b
def pitches(E): return [72+12*(x['st']//7)+DEG[x['st']%7]-x['fl'] for e in E if e['k']=='n' for x in e['ns']]
class Key(M.Key):
    def __init__(k,sh,fl):
        k.sh,k.fl=sh,fl; a=M.ACC[sh]; k.n=a-(1 if fl else 0)
        k.maj={x:1 for x in M.SHARPS[:a]} if a>0 else {x:-1 for x in M.FLATS[:-a]} if a<0 else {}
        k.sig={x:1 for x in M.SHARPS[:k.n]} if k.n>0 else {x:-1 for x in M.FLATS[:-k.n]} if k.n<0 else {}
        k.d=M.SH[sh]
def choose(Es):
    """key for scores sung together (the rule of the Hymnal: C where possible, few sharps or flats, range of average men’s voices)"""
    f=[sum(x) for x in zip(*(flats(E) for E in Es))]; sig=f[1]>0 and f[1]>=.6*sum(f); P=sum((pitches(E) for E in Es),[]); lo,hi,mean=min(P),max(P),sum(P)/len(P); best=[]
    for sh in M.SH:
        a=M.ACC[sh]-(1 if sig else 0)
        if abs(a)>2: continue
        c=3*max(0,hi+sh-74)+2.2*max(0,59-lo-sh)+.8*(60-lo-sh>0)+.8*abs(mean+sh-67.3)+.85*abs(a); best.append((c,sh))
    return min(best)[1],sig,(lo,hi,mean)
# ---------------------------------------------------------------- one line of music
def x0(key): return 4*SP+(1+1.02*SP*abs(key.n) if key.n else 0)
def keysig(key):
    return ''.join('\\A{%s}{%s}{%s}'%(r1(3.6*SP+z*1.02*SP),r1((M.SPOS if key.n>0 else M.FPOS)[z]*SP/2),'accidentals.sharp' if key.n>0 else 'accidentals.flat') for z in range(abs(key.n)))
def prepare(L,key):
    """written notes, accidentals and measurements of a line"""
    state=dict(key.sig); was=set(); I=[]
    for e in L:
        if e['k']=='z': continue
        e=dict(e); I.append(e)
        if e['k']=='b': state=dict(key.sig); continue
        if e['k']!='n': continue
        pp=[]
        for x in e['ns']:
            p,let,al=key.note(x['st'],x['fl']); ac=None
            if state.get(let,0)!=al: ac=al; state[let]=al
            elif p in was: ac=al
            if al!=key.sig.get(let,0): was.add(p)
            else: was.discard(p)
            pp.append(dict(p=p,ac=ac,ep=x['ep'],rec=x['rec'],acc=x['acc']))
        e['pp']=pp; e['o']=M.offs(pp); h=BR/2 if pp[0]['rec'] else NH/2
        e['l']=h+(6 if pp[0]['ac'] is not None else 0); e['r']=h+e['o'][-1]
        w=e['tx'].w; e['tl'],e['tr_']=(-NH/2,w-NH/2) if len(pp)>1 else (-w/2,w/2)
        if len(pp)>1 and w and w<e['r']+NH/2 and not e.get('cont') and False: pass
        if e['tr']:
            e['tr_']=max(e['tr_'],e['tl']+e['tr'].w)
        e['tl']-=e['pre'].w
    return I
def lastnote(I,i): 
    return i+1<len(I) and I[i+1]['k']=='b'
def measure(I,key,start=None):
    """smallest positions: [x of each item], width, weights of the gaps"""
    X=[];G=[]; tr=None; hang=None; px=None; prevw=False     # tr: right end of the words so far
    for i,e in enumerate(I):
        k=e['k']
        if k=='n':
            if px is None: x=max(x0(key)+e['l']+3,(3 if e['tx'] or e['pre'] else 0)-e['tl'])
            else:
                x=px+pr+e['l']+(1.6 if e.get('cont') and I[i-1]['k']=='n' else 3)
                if e.get('tone') and I[i-1]['k']=='n': x=px+pr+e['l']+5
            if tr is not None and (e['tx'] or e['pre']): x=max(x,tr+(3.0 if e['new'] else 4.6)-e['tl']+(1.5 if e['pre'] else 0))
            if e['tx'] or e['pre']: tr=x+e['tr_']
            px,pr=x,e['r']
        elif k=='b':
            dbl=e['bar'].startswith('::'); x=(px+pr if px is not None else x0(key))+(6.5 if dbl else 4.5)
            if e['tx']:
                w=e['tx'].w; 
                if tr is not None: x=max(x,tr+2.4+w/2)
                tr=x+w/2
            px,pr=x,(3.5 if dbl else 1.5)
        else:       # words without notes
            w=e['tx'].w; x=(tr if tr is not None else x0(key))+2.4+w/2; tr=x+w/2
            X.append(x); G.append(0); continue
        X.append(x); G.append(1)
    end=max(px+(pr+7 if I[-1]['k']!='b' else 0),(tr or 0)+(5 if I[-1]['k']=='n' and I[-1].get('hy') else 0))
    return X,G,end
def justify(I,X,G,end,width):
    n=0;w=[]
    for i,e in enumerate(I):
        g=0
        if i and G[i]:
            a,b=I[i-1],e
            g=.5 if 'b' in (a['k'],b['k']) else .12 if b.get('cont') else 1
        w.append(g); n+=g
    if I[-1]['k']=='b': pass
    ex=(width-end)/n if n else 0; s=0; Y=[]
    for x,g in zip(X,w): s+=g*ex; Y.append(x+s)
    return Y,ex
def draw(I,X,key,width,low_words=True):
    """-> tex, height, depth"""
    q='\\K{%s}'%r1(width)+keysig(key); low=0;hi=8;slo=99;shi=-99; T=[]
    for i,e in enumerate(I):
        x=X[i]
        if e['k']=='b':
            last=i==len(I)-1; bx=width-.5 if last else x
            q+=M.bar(e['bar'],bx)
            if e['tx']: T.append((min(x,width-e['tx'].w/2) if last else x,'c',e['tx'],None))
            continue
        if e['k']=='t': T.append((x,'c',e['tx'],None)); continue
        pp=e['pp']; xs=[x+t for t in e['o']]; held=set()
        if len(pp)==2 and lastnote(I,i) and not e.get('tone') and not I[i+1].get('inner'): held={0,1}
        if len(pp)>1:
            sq,lo,up=M.slur(xs,[n['p'] for n in pp],[(xs[z]-NH/2-.75*SP,n['p']*SP/2+1.75*SP,n['p']*SP/2-(.6 if n['ac']<0 else 1.45)*SP) for z,n in enumerate(pp) if z and n['ac'] is not None],any(n['ac'] is not None for n in pp)); q+=sq; slo=min(slo,lo); shi=max(shi,up)
        for z,n in enumerate(pp):
            d=n['p']; y=d*SP/2; low=min(low,d); hi=max(hi,d); nx=xs[z]-NH/2
            if n['rec']:
                q+='\\B{%s}{%s}'%(r1(xs[z]-BR/2),r1(y)); a,b=xs[z]-BR/2-1,BR+2
            else:
                q+=('\\H{%s}{%s}' if z in held else '\\N{%s}{%s}')%(r1(nx-(.03*SP if z in held else 0)),r1(y)); a,b=nx-.3*SP,NH+.6*SP
            if n['ac'] is not None: q+='\\A{%s}{%s}{%s}'%(r1(nx-(BR-NH)/2*n['rec']-(1.05 if n['ac']<0 else 1.0 if n['ac']==0 else 1.2)*SP),r1(y),M.AN[n['ac']])
            if n['ep'] and z not in held: q+=rule(nx+.2,y+.98*SP-.3,NH-.4,.6); shi=max(shi,y+SP+1)
            if n['acc']: ya=max(y+.95*SP,4*SP+2.2); q+='\\PA{%s}{%s}'%(r1(xs[z]),r1(ya)); shi=max(shi,ya+5)
            for ll in range(-2,d-1,-2): q+=rule(a,ll*SP/2-.3,b,.6)
            for ll in range(10,d+1,2): q+=rule(a,ll*SP/2-.3,b,.6)
        if e['tx'] or e['pre']: T.append((x,'n',e,i))
    base=min(low*SP/2-2,slo+1.0,0)-M.TOP; tr2=False
    if not T: return '\\Y{%s}{%s}{12}{%s}'%(r1(max(27.4,hi*SP/2+3,shi+1)),r1(-min(low*SP/2-3,slo-1,-3)),q),max(27.4,hi*SP/2+3,shi+1),-min(low*SP/2-3,slo-1,-3)
    prev=None
    for a in T:
        x,k,e,i=a
        if k=='c': q+=M.P(x-e.w/2,base,e.tex); prev=None; continue
        l=x+e['tl']
        if e['pre']: q+=M.P(l,base,e['pre'].tex)
        l+=e['pre'].w; q+=M.P(l,base,e['tx'].tex)
        if e['tr']: q+=M.P(l,base-10.5,e['tr'].tex); tr2=True
        if prev is not None and not e['new'] and e['tx']: q+=hyphens(prev,l,base)
        prev=l+e['tx'].w
    # a word that goes on in the next line
    j=[z for z,e in enumerate(I) if e['k']=='n']
    if prev is not None and I[-1].get('hy') and j:
        en=max(prev+1.5,X[j[-1]]+I[j[-1]]['r']-wid('-')) if I[j[-1]].get('cont') else prev+1.5
        q+=M.P(min(en,width-wid('-')),base,'-')
    # the word of the line before goes on
    ht=max(27.4,hi*SP/2+3,shi+1); dp=-base+M.BOT+(10.5 if tr2 else 0)
    return '\\Y{%s}{%s}{12}{%s}'%(r1(ht),r1(dp),q),ht,dp
def hyphens(a,b,y):
    n=max(1,int((b-a)/75)); h=wid('-')
    return ''.join(M.P(a+(b-a)*(z+1)/(n+1)-h/2,y,'-') for z in range(n))
# ---------------------------------------------------------------- a whole chant
def lines(E,key,width=W,tone=None):
    """divide a chant into lines; a psalm tone joins the last line if there is room, or stands on a line of its own"""
    # atoms: a neume with the bars and unsung words after it
    A=[];hard=set()
    for e in E:
        if e['k']=='z': hard.add(len(A)); continue
        if e['k']=='n' or not A: A.append([e])
        else: A[-1].append(e)
    n=len(A); best=[(0,None)]+[None]*n
    def brk(j):
        if j==n: return 0
        nxt=A[j][0]; last=A[j-1][-1]
        if j in hard: return -.4
        if last['k']=='b':
            b=last['bar']; c=0 if b[0]==':' else .03 if b==';' else .06
            return c+(.12 if nxt.get('cont') else 0)
        if last['k']=='t': return .05
        if nxt.get('cont'): return .75
        return .16 if nxt['new'] else .42
    for j in range(1,n+1):
        for i in range(j-1,-1,-1):
            if any(i<h<j for h in hard): break
            if best[i] is None: continue
            L=sum(A[i:j],[]); L=[dict(x) for x in L]
            if j<n and L[-1]['k']=='n' and not A[j][0]['new']: L[-1]['hy']=True
            X,G,end=measure(prepare(L,key),key)
            if end>width+.01: break
            c=best[i][0]+1+(0 if j==n else (max(0,width-end-12)/width)**2*2.6+brk(j))
            if j==n and len(A[i:j])<4 and i: c+=.35
            if best[j] is None or c<best[j][0]: best[j]=(c,i)
    if best[n] is None: raise SystemExit('a neume is too long for the line')
    cut=[];j=n
    while j: cut.append((best[j][1],j)); j=best[j][1]
    out=[];exs=[]
    for i,j in reversed(cut):
        L=[dict(x) for x in sum(A[i:j],[])]
        if j<n and L[-1]['k']=='n' and not A[j][0]['new']: L[-1]['hy']=True
        if j==n and tone:
            I=prepare(L+tone,key)
            if measure(I,key)[2]<=width: L=L+tone; tone=None
        I=prepare(L,key); X,G,end=measure(I,key); w=width
        if j==n:
            ex=min(5.0,max(1.2,sum(exs)/len(exs)) if exs else 5.0); k=sum(1 for e in I if e['k']!='t'); 
            w=min(width,end+ex*k*.9)
            if w>width*.94: w=width
        Y,ex=justify(I,X,G,end,w)
        if j<n: exs.append(ex)
        out.append(draw(I,Y,key,w))
    if tone: out.append(tone_line(tone,key))
    return out
def split_tone(E):
    """a psalm tone after the antiphon stands on a line of its own"""
    i=len(E)
    while i and (E[i-1]['k'] in 'bz' or (E[i-1]['k']=='n' and E[i-1].get('tone'))): i-=1
    if not any(e['k']=='n' for e in E[i:]): return E,None
    k=next(z for z in range(i,len(E)) if E[z]['k']=='b' and E[z]['bar'].startswith('::')) if E[i:] else i
    return E[:k+1],[e for e in E[k+1:] if e['k']!='z']
def tone_line(E,key):
    I=prepare(E,key); X,G,end=measure(I,key); Y,_=justify(I,X,G,end,min(W,end+9*len(I))); return draw(I,Y,key,min(W,end+9*len(I)))
# ---------------------------------------------------------------- canticles in chart form
def verses(E):
    V=[[[],[]]]
    for e in E:
        if e['k']=='z' : continue
        if e['k']=='b':
            if e['bar'].startswith('::'): V.append([[],[]]); continue
            if e['bar'][0]==':': half=1; V[-1][1].append(None); continue
            continue
        if e['k']=='t': continue
        h=V[-1][1]
        (h if h and h[0] is None else V[-1][0]).append(e)
    return [(a,b[1:]) for a,b in V if a]
def align(tpl,syl,first):
    """tpl: [(letter step, kind)] kind: R recitation, 1 one note, o optional, i intonation (first verse only).
       -> for each note of the verse the column it belongs to"""
    N=[(s,z,x['st']) for s,e in enumerate(syl) for z,x in enumerate(e['ns'])]; n=len(N); m=len(tpl); INF=1e9
    from functools import lru_cache
    @lru_cache(None)
    def f(i,j):      # notes from i on, columns from j on
        if i==n: return (sum({'o':1,'i':9 if first else 0,'R':.5,'1':9}[t[1]] for t in tpl[j:]),())
        if j==m: return (INF,())
        st,k=tpl[j]; best=(INF,())
        c,p=f(i,j+1); c+={'o':1,'i':9 if first else 0,'R':.5,'1':9}[k]; best=(c,p)
        if N[i][2]==st and (first or k!='i'):
            c,p=f(i+1,j+1)
            if c+(.3 if k=='R' else 0)<best[0]: best=(c+(.3 if k=='R' else 0),(j,)+p)
            if k=='R' and len(syl[N[i][0]]['ns'])==1:
                c,p=f(i+1,j)
                if c<best[0]: best=(c,(j,)+p)
        return best
    c,p=f(0,0)
    return c,list(zip(N,p))
def chart(E,tpl,key,labels=None,fs=None):
    """the verses stacked under one melody -> two systems"""
    global FS
    V=verses(E); out=[]; lab=17.8
    for h in (0,1):
        t=tpl[h]; m=len(t); R=[]                 # R[verse][column] = [(text, joins the next cell?)]
        for v in V:
            c,al=align(t,v[h],v is V[0]); assert c<9,('canticle does not fit its tone',[e['tx'].plain() for e in v[h]],t)
            cells=[[] for _ in t]; neume=[]
            for s,e in enumerate(v[h]):
                cs=[j for (a,z,_),j in al if a==s]; cells[cs[0]].append((s,e))
                if len(cs)>1: neume.append((cs[0],cs[-1]))
            R.append((cells,neume,v[h]))
        # words of each cell
        def word(ss,syl):
            o='';w=0;x=Txt([])
            for s,e in ss:
                if s!=ss[0][0] and e['new']: x=x+Txt([('r',' ')])
                x=x+e['tx']
            last=ss[-1][0]; hy=last+1<len(syl) and not syl[last+1]['new']
            return x,hy
        C=[[word(c,r[2]) if c else None for c in r[0]] for r in R]
        extra={}      # verse -> words set on a line above
        def widths():
            ws=[]
            for j in range(m): ws.append(max([c[j][0].w for c in C if c[j]] or [0]))
            return ws
        def place():
            """x of each column from the constraints of all verses"""
            X=[None]*m; hw=[BR/2 if k=='R' else NH/2 for _,k in t]; base=max(lab+4,x0(key)+3)
            starts={}
            for j in range(m):
                k=t[j][1]; x=base+hw[j]+(3 if k=='o' else 0) if j==0 else X[j-1]+hw[j-1]+hw[j]+(4.5 if 'o' in (k,t[j-1][1]) else 2.2)
                for v,c in enumerate(C):
                    if not c[j]: continue
                    tl=left(j,c[j][0],v)
                    pr=[i for i in range(j) if c[i]]
                    if pr: i=pr[-1]; x=max(x,X[i]+left(i,c[i][0],v)+c[i][0].w+(4.8 if c[i][1] else 3.0)-tl)
                    else: x=max(x,lab+4-tl)
                X[j]=x
            end=max([X[-1]+hw[-1]+8]+[X[j]+left(j,c[j][0],v)+c[j][0].w for v,c in enumerate(C) for j in range(m) if c[j]])
            return X,end
        def left(j,x,v):
            if t[j][1]=='R': return -BR/2 if x.w>BR else -x.w/2
            if any(a==j for a,b in R[v][1]): return -NH/2
            return -x.w/2
        X,end=place()
        while end>W:             # the longest recitation is divided over two lines
            j=max((j for j in range(m) if t[j][1]=='R'),key=lambda j:max(c[j][0].w for c in C if c[j])); v=max((v for v in range(len(C)) if C[v][j]),key=lambda v:C[v][j][0].w)
            ss=R[v][0][j]; best=None
            for z in range(1,len(ss)):
                if not ss[z][1]['new']: continue
                a,b=word(ss[:z],R[v][2])[0],word(ss[z:],R[v][2])
                s=max(a.w,b[0].w)+(0 if a.plain().rstrip()[-1:] in ',;' else 60)
                if best is None or s<best[0]: best=(s,a,b)
            assert best and v not in extra,'chart too wide'
            extra[v]=(j,best[1]); C[v][j]=best[2]; X,end=place()
        # spread the columns
        ex=min(9,(W-end)/max(1,m-1)); X=[x+ex*i for i,x in enumerate(X)]; end+=ex*(m-1); width=W if end>.93*W else end
        # music
        q='\\K{%s}'%r1(width)+keysig(key); low=0;hi=8;slo=99;shi=-99; pos=[]
        multi=[any(len(r[0][j])>1 for r in R) for j in range(m)]
        first=len(R)
        heldset=set()
        neumes={}
        for r in R:
            for a in r[1]: neumes[a]=neumes.get(a,0)+1
        for (a,b),nn in neumes.items():
            if b==m-1 and nn==len(R) and b-a==1: heldset|={a,b}
        for j,(st,k) in enumerate(t):
            p,let,al=key.note(st,False); pos.append(p); y=p*SP/2; low=min(low,p); hi=max(hi,p); x=X[j]
            assert al==key.sig.get(let,0)
            if k=='R': q+='\\B{%s}{%s}'%(r1(x-BR/2),r1(y)); a,b=x-BR/2-1,BR+2
            else: q+=('\\H' if j in heldset else '\\N')+'{%s}{%s}'%(r1(x-NH/2),r1(y)); a,b=x-NH/2-.3*SP,NH+.6*SP
            if k=='o': q+='\\OP{%s}{%s}'%(r1(x),r1(y))
            for ll in range(-2,p-1,-2): q+=rule(a,ll*SP/2-.3,b,.6)
            for ll in range(10,p+1,2): q+=rule(a,ll*SP/2-.3,b,.6)
        for (a,b),nn in sorted(neumes.items()):
            sung=sum(1 for r in R if r[0][a] or any(x<=a<=y for x,y in r[1]))
            whole=nn==sung or t[a][1]=='i'
            sq,lo,up=M.slur(X[a:b+1],pos[a:b+1]); q+=sq if whole else sq.replace('\\S{','\\D{'); slo=min(slo,lo); shi=max(shi,up)
        q+=M.bar(':' if h==0 else '::',width-.5)
        y=min(low*SP/2-2,slo+1.0,0)-M.TOP; LH=M.LH
        for v,c in enumerate(C):
            L_=(labels or [str(z+1) for z in range(len(C))])[v]
            if v in extra:
                j,x=extra[v]; q+='\\V{%s}{%s}{%s}'%(r1(lab),r1(y),L_)+M.P(X[j]+left(j,x,v),y,x.tex); y-=LH-1.2
            else: q+='\\V{%s}{%s}{%s}'%(r1(lab),r1(y),L_)
            pv=None
            for j in range(m):
                if not c[j]: continue
                l=X[j]+left(j,c[j][0],v)
                if pv is not None: q+=M.P((pv+l)/2-wid('-')/2,y,'-')
                q+=M.P(l,y,c[j][0].tex); pv=l+c[j][0].w if c[j][1] else None
            if h==0 : 
                e=max(X[j]+left(j,c[j][0],v)+c[j][0].w for j in range(m) if c[j])
            y-=LH
        ht=max(27.4,hi*SP/2+3,shi+1); dp=-(y+LH)+M.BOT
        out.append(('\\Y{%s}{%s}{%s}{%s}'%(r1(ht),r1(dp),r1(LH),q),ht,dp))
    return out
