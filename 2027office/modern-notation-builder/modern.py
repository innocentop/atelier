"""Hymnal for the Divine Office: builds the modern-notation edition from the master file and its GABC chants."""
import re,os,sys,math,itertools,json
import keys
from keys import R,TK,SH,ACC,clef,notes
s=open(keys.SRC,encoding='utf-8').read()
# the chant master numbers its hymns itself; here the numbers are set by the builder
HOUR=re.search(r'\\newdimen\\hourheadingwidth\n.*?(?=\\newcommand\{\\hymnnumberbox\})',s,re.S)[0].replace('\\global\\hymnnumberedfalse','').replace('\\newif\\ifhymnnumbered\n','')+'\\makeatother\n\n'   # headings too wide for the number beside them go on two lines, as in the chant edition
s=re.sub(r'%% hymn numbers: counted automatically.*?\\modeannotation\{#1\}\}\n\n',lambda m:HOUR,s,flags=re.S).replace('\\hymnnumber','').replace('no.~\\ref*{','p.~\\pageref*{')
s=re.sub(r'%% an hour that has only a cross-reference.*?\\makeatother\n\n','',s,flags=re.S)
L=s.split('\n')
KEY,_=keys.table()
def over(k,sh): KEY[k]=(sh,KEY[k][1],ACC[sh]-(1 if KEY[k][1] else 0))
for k,sh in {'Melody 25':-5,'Melody 26':-5}.items(): over(k,sh)
for k in list(KEY):
    if k in('Melody 72','Melody 73'): over(k,0)   # Divine Office Hymnal 24 and 25, the Dies irae
    if k=='Melody 75': over(k,-5)
FD=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fontdata.json'),encoding='utf-8')); hm=FD['widths']; em=FD['em']
FS=10.5
def plain(t):
    t=t.replace('\\kern0.12em{}','\u200a'); return re.sub(r'\\[a-z]+|[{}]','',t)
def tw(t): return sum((em*.12 if c=='\u200a' else hm.get(c,FD['space'])) for c in plain(t))/em*FS
W=324.0; SP=4.7; NH=1.32*SP; LH=12.4; GAP=9.0; TOP=13.0; BOT=3.5; G1=0.62*SP
isb=lambda n:n[0] in ';:,'
r1=lambda v:('%.1f'%v).rstrip('0').rstrip('.') if abs(v)>=.05 else '0'
# ---------- reading
def parse(f):
    b,do=clef(open(R+'chants/'+f+'.gabc',encoding='utf-8').read().split('%%\n',1)[1]); V=[];c=[];pre=''
    for x,n in keys.tokens(b,do):
        n=re.sub(r'[Z\s]','',n)
        if not n: pre+=x; continue
        c.append((pre+x,n)); pre=''
        if n.startswith('::'): V.append(c);c=[]
    return do,V
def clean(t):
    t=re.sub(r'<v>\\phantom.*?</v>','',t); t=re.sub(r'<alt>.*?</alt>','',t)
    t=re.sub(r'\{?([^\s{}\[\]]*)\}?\[([^\]]*)\]',lambda m:m[1]+'/\\textit{'+m[2]+'}',t)
    t=re.sub(r'<v>(.*?)</v>',r'\1',t).replace('\\kern0.12em{}','\u200a'); t=re.sub(r'<i>(.*?)</i>',r'\\textit<\1>',t)
    t=re.sub(r'\\textit\{([^}]*)\}',r'\\textit<\1>',t); t=re.sub(r'[{}*]|\d+\.','',t)
    return re.sub(r'\\textit<([^>]*)>',r'\\textit{\1}',t).replace('\u200a','\\kern0.12em{}')
SHARPS,FLATS=[3,0,4,1],[6,2,5,1]            # letters (C=0): F C G D ; B E A D
SPOS,FPOS=[8,5,9,6],[4,7,3,6]
class Key:
    def __init__(k,mel):
        k.sh,k.fl,k.n=KEY[mel]; a=ACC[k.sh]
        k.maj={x:1 for x in SHARPS[:a]} if a>0 else {x:-1 for x in FLATS[:-a]} if a<0 else {}
        k.sig={x:1 for x in SHARPS[:k.n]} if k.n>0 else {x:-1 for x in FLATS[:-k.n]} if k.n<0 else {}
        k.d=SH[k.sh]
    def note(k,st,fl): st2=st+k.d; let=st2%7; return st2+5,let,k.maj.get(let,0)-(1 if fl else 0)
AN={-1:'accidentals.flat',0:'accidentals.natural',1:'accidentals.sharp'}
P=lambda x,y,t:'\\T{%s}{%s}{%s}'%(r1(x),r1(y),t)
def rule(x,y,w,h): return '\\R{%s}{%s}{%s}{%s}'%(r1(x),'%.2f'%y if y%1 else str(int(y)),'%.2f'%w,'%.2f'%h)
def offs(pp):
    o=[0]
    for a,b in zip(pp,pp[1:]):
        d=abs(a['p']-b['p']); o.append(o[-1]+NH*(1.22 if d<=1 else 1.3 if d==2 else 1.42 if d==3 else 1.55)+(7.4 if b['ac'] is not None else 0))
    return o
def slur(xs,ds,signs=(),under=False):   # signs: accidentals inside the group (x, top, foot), which the slur must clear; under: a group with an accidental has its slur below
    ys=[d*SP/2 for d in ds]; side=-1 if max(ds)>=10 or under else 1; gap=G1+1.45
    xa,xb=xs[0],xs[-1]; ya,yb=ys[0]+side*gap,ys[-1]+side*gap; lift=min(2.0,.45*abs(ya-yb))
    if side*(ya-yb)<0: ya+=side*lift
    else: yb+=side*lift
    Ln=math.hypot(xb-xa,yb-ya); h=max(2.9,min(4.4,.29*Ln))
    for xm,ym in zip(xs[1:-1],ys[1:-1]):
        t=(xm-xa)/(xb-xa); c=ya+(yb-ya)*t; h=max(h,side*(ym+side*(gap+.2)-c)/.75)
    for xm,yt,yf in signs:
        t=(xm-xa)/(xb-xa); c=ya+(yb-ya)*t; w=max(.3,3*t*(1-t)); h=max(h,(yt+2.0-c)/w if side>0 else (c-yf+1.6)/w)
    ux,uy=(xb-xa)/Ln,(yb-ya)/Ln; nx,ny=(-uy,ux) if side>0 else (uy,-ux)
    ct=lambda t,hh:(ux*Ln*t+nx*hh,uy*Ln*t+ny*hh)
    q='\\S{%s}{%s}{%s}'%(r1(xa),r1(ya),' '.join('%.1f'%v for v in(*ct(.22,h),*ct(.78,h),xb-xa,yb-ya,*ct(.76,h-.95),*ct(.24,h-.95))).replace('.0 ',' '))
    return q,(min(ya,yb)-h*.8 if side<0 else 99),(max(ya,yb)+h*.8 if side>0 else -99)
def bar(nn,x):
    if nn.startswith('::'): return rule(x,0,.5,4*SP)+rule(x-2.2,0,.5,4*SP)
    if nn[0]==':': return rule(x,0,.5,4*SP)
    if nn[0]==',' or nn[1:]: return rule(x,3.5*SP,.6,SP)
    return rule(x,SP,.5,2*SP)
# ---------- engraving one system
class Slot:
    def __init__(o,bar=None,raw=None,tx=None,tie=False): o.bar,o.raw,o.tx,o.tie=bar,raw,tx,tie
def engrave(slots,labels,key,force=None,amen=False,amen_only=False,short=False):
    """slots: list of Slot; labels: verse labels. amen: last two note slots carry Amen, level with the last verse.
       returns (tex,height,depth,natural slack)"""
    nv=len(labels); state=dict(key.sig); was=set()
    N=[i for i,q in enumerate(slots) if not q.bar]
    for i,q in enumerate(slots):
        if q.bar: state=dict(key.sig); continue
        q.pp=[]
        for st,fl,ep in q.raw:
            p,let,al=key.note(st,fl); ac=None
            if state.get(let,0)!=al: ac=al; state[let]=al
            elif p in was: ac=al
            if al!=key.sig.get(let,0): was.add(p)
            else: was.discard(p)
            q.pp.append(dict(p=p,ac=ac,ep=ep))
        q.o=offs(q.pp)
    lw=max(tw(l+'.') for l in labels); lab=max(17.8,lw); x0=4*SP+(1+1.02*SP*abs(key.n) if key.n else 0)
    ext=lambda q:(NH/2+(6 if q.pp[0]['ac'] is not None else 0),NH/2+q.o[-1])
    AM=N[-2:] if amen else []
    def txt(i,j):
        q=slots[i]
        if i in AM or amen_only: t,new=q.tx[0]
        else: t,new=q.tx[j]
        w=tw(t); return (-NH/2,w-NH/2,new) if len(q.pp)>1 or q.tie else (-w/2,w/2,new)
    gaps=[]
    for u,v in zip(N,N[1:]):
        A,B=slots[u],slots[v]; bars=[q for q in slots[u+1:v]]
        g=ext(A)[1]+ext(B)[0]+(3 if not bars else 13 if bars[0].bar.startswith('::') else 9)
        if B.tie: g=NH*1.3
        for j in range(nv):
            if v==(AM[0] if AM else -1) and j<nv-1 and False: continue
            ta,tb=txt(u,j),txt(v,j); g=max(g,ta[1]-tb[0]+(3.0 if tb[2] else 4.6 if B.tx[0 if v in AM or amen_only else j][0] else -2))
        gaps.append(g)
    fl=max(-txt(N[0],j)[0] for j in range(nv)); start=max(lab+4+fl,x0+ext(slots[N[0]])[0]+3)
    lastr=max(txt(N[-1],j)[1] for j in range(nv)); hyend=any(getattr(slots[N[-1]],'hy',[])); 
    tot=start+sum(gaps)+max(lastr+(5 if hyend else 0),ext(slots[N[-1]])[1]+7)
    slack=W-tot
    if force=='measure': return slack
    full=(not amen_only and not short) if force is None else force
    width=W if full else min(W,tot+len(gaps)*6)
    ex=(width-tot)/max(1,sum(1 for v in N[1:] if not slots[v].tie)); X=[start]
    for g,v in zip(gaps,N[1:]): X.append(X[-1]+g+(0 if slots[v].tie else ex))
    pos=dict(zip(N,X)); q='\\K{%s}'%r1(width); low=0;hi=8;slo=99;shi=-99
    for z in range(abs(key.n)):
        sharp=key.n>0; q+='\\A{%s}{%s}{%s}'%(r1(3.6*SP+z*1.02*SP),r1((SPOS if sharp else FPOS)[z]*SP/2),'accidentals.sharp' if sharp else 'accidentals.flat')
    for a,i in enumerate(N):
        sl=slots[i]; x=pos[i]-NH/2; pp=sl.pp; held=set()
        if len(pp)==2 and i+1<len(slots) and slots[i+1].bar: held={0,1}   # white notes only where both notes of a two-note neume are held before a bar
        elif i==len(slots)-1 and False: held=set()
        if len(pp)>1:
            sq,lo,up=slur([x+NH/2+t for t in sl.o],[n['p'] for n in pp],[(x+t-.75*SP,n['p']*SP/2+1.75*SP,n['p']*SP/2-(.6 if n['ac']<0 else 1.45)*SP) for t,n in list(zip(sl.o,pp))[1:] if n['ac'] is not None],any(n['ac'] is not None for n in pp)); q+=sq; slo=min(slo,lo); shi=max(shi,up)
        if sl.tie:
            pv=N[a-1]; sq,lo,up=slur([pos[pv],pos[i]],[slots[pv].pp[0]['p'],pp[0]['p']]); q+=sq.replace('\\S{','\\D{'); shi=max(shi,up)
        for z,n in enumerate(pp):
            nx=x+sl.o[z]; d=n['p']; y=d*SP/2; low=min(low,d); hi=max(hi,d); hol=z in held
            if n['ac'] is not None: q+='\\A{%s}{%s}{%s}'%(r1(nx-(1.05 if n['ac']<0 else 1.0 if n['ac']==0 else 1.2)*SP),r1(y),AN[n['ac']])
            q+=('\\H{%s}{%s}' if hol else '\\N{%s}{%s}')%(r1(nx-(.03*SP if hol else 0)),r1(y))
            if n['ep'] and not hol: q+=rule(nx+.2,y+.98*SP-.3,NH-.4,.6); shi=max(shi,y+SP+1)
            for ll in range(-2,d-1,-2): q+=rule(nx-.3*SP,ll*SP/2-.3,NH+.6*SP,.6)
            for ll in range(10,d+1,2): q+=rule(nx-.3*SP,ll*SP/2-.3,NH+.6*SP,.6)
    for i,sl in enumerate(slots):
        if not sl.bar: continue
        pr=max(k for k in N if k<i); nx=[k for k in N if k>i]
        q+=bar(sl.bar,((pos[pr]+ext(slots[pr])[1])+(pos[nx[0]]-ext(slots[nx[0]])[0]))/2 if nx else width-.5)
    ty=min(low*SP/2-2,slo+1.0,0)-TOP
    for j in range(nv):
        y=ty-j*LH; q+='\\V{%s}{%s}{%s}'%(r1(lab),r1(y),labels[j]); NN=[i for i in N if i not in AM] if j<nv-1 else N
        for m_,i in enumerate(NN):
            t=slots[i].tx[0 if i in AM or amen_only else j][0]; l,r,_=txt(i,j)
            if t: q+=P(pos[i]+l,y,t)
            nxt=[k for k in NN[m_+1:]]
            if nxt and not txt(nxt[0],j)[2] and slots[nxt[0]].tx[0 if nxt[0] in AM or amen_only else j][0]:
                rr=r; k=i
                if not t: # melisma carried from the slot before
                    k=NN[m_-1]; rr=pos[k]+txt(k,j)[1]-pos[i]
                l2=txt(nxt[0],j)[0]; q+=P((pos[i]+rr+pos[nxt[0]]+l2)/2-tw('-')/2,y,'-')
            if not nxt and hyend and slots[i].hy[j]: q+=P(pos[i]+r+1.5,y,'-')
    ht=max(27.4,hi*SP/2+3,shi+1); dp=-(ty-(nv-1)*LH)+BOT
    return '\\Y{%s}{%s}{%s}{%s}'%(r1(ht),r1(dp),r1(LH),q),ht,dp,slack
# ---------- one hymn
def groups(f):
    """[(labels,[verses])] : verses with the same notes together; plus the Amen"""
    do,V=parse(f); am=V[-1]; vs=[];alts=[];num=0
    for v in V[:-1]:
        t=''.join(x for x,_ in v)
        if re.sub(r'[\W\d]','',t).lower()=='amen': continue    # an Amen after an alternative last verse
        a=re.search(r'<alt>(.*?):?</alt>',v[0][0]); d=re.search(r'(\d+)\.',re.sub(r'<v>.*?</v>','',v[0][0])); num=int(d[1]) if d else 1
        vs.append((num,a and a[1],v))
    labs=[]
    for i,(n,a,v) in enumerate(vs):
        if a: k=sum(1 for m,b,_ in vs[:i] if m==n); labs.append('%d%s'%(n,'abc'[k])); alts.append('%s. %s'%(labs[-1],a))
        else: labs.append(str(n))
    # one verse of Melody 28 divides a syllable: "through" over two notes against "the an-"
    if 'Let_high_hosts' in f:
        n=max(len(v) for _,_,v in vs)
        for i,(a,b,v) in enumerate(vs):
            if len(v)<n:
                w=vs[1][2]; k=next(z for z in range(len(w)) if w[z][1]!=v[z][1]); assert v[k][1]==w[k][1]+w[k+1][1]
                v=v[:k]+[(v[k][0],w[k][1]),('\0',w[k+1][1])]+v[k+1:]; vs[i]=(a,b,v)
    G=[]
    for lb,(n,a,v) in zip(labs,vs):
        sg=[re.sub(r'\s','',x) for _,x in v]
        if G and G[-1][2]==sg: G[-1][0].append(lb); G[-1][1].append(v)
        else: G.append([[lb],[v],sg])
    return do,G,am,alts,str(vs[-1][0])
# line spacing, space between systems, space above and below the text, Amen on the last line?
MODES=[(12.4,9.0,13.0,3.5,False),(12.4,9.0,13.0,3.5,True),(11.7,6.5,13.0,3.5,False),(11.7,6.5,13.0,3.5,True),(11.2,4.0,12.0,2.5,True),(11.2,1.2,10.2,0.8,True)]
MODES.append((13.4,15.0,14.5,4.5,True))   # 16: generous, for the Dies irae
BLOCK=lambda m:30 if m==16 else 16 if m%10<5 else 9   # between groups of verses
# the last only to save a hymn from a third page
FLOWING=('MELODY 72','MELODY 73')   # the Dies irae: always as continuous music, with generous spacing
def build(f,mel,avail1,avail,tail,avail1b=None,minp=1):
    """avail1: room on the first page; avail: on a following page; tail: height of the attribution.
       returns (pages, alts, mode) with pages = [[piece,...],...], piece = list of systems"""
    global LH,GAP,TOP,BOT
    do,G,am,alts,lastn=groups(f); key=Key(mel)
    def slots_of(vs,ks):
        out=[]
        for a,k in enumerate(ks):
            nn=vs[0][k][1]
            if isb(nn): out.append(Slot(bar=nn)); continue
            tx=[];tie=False
            for v in vs:
                raw=v[k][0]
                if raw=='\0': tx.append(('',False)); tie=True; continue
                w=clean(raw); new=(w[:1] in ' \n') or k==0; w=w.strip(); tx.append((w[:-1] if w.endswith('-') else w,new))
            out.append(Slot(raw=notes(nn,do),tx=tx,tie=tie))
        return out
    def amslots(): return [Slot(raw=notes(am[0][1],do),tx=[('A',True)]),Slot(raw=notes(am[1][1],do),tx=[('men.',False)]),Slot(bar='::')]
    def lines(vs):
        T0=vs[0]; out=[];cur=[]
        for k,(x,nn) in enumerate(T0):
            cur.append(k)
            if isb(nn) and (k==len(T0)-1 or T0[k+1][0].startswith('\n')): out.append(cur);cur=[]
        if cur: out.append(cur)
        nt=lambda ks:sum(1 for k in ks if not isb(T0[k][1]))
        dummy=['0']*len(vs)
        if all(nt(k)<=7 for k in out):           # short metre: two phrases on a line
            m=[]
            for i in range(0,len(out),2):
                pair=sum(out[i:i+2],[]); m+=[pair] if engrave(slots_of(vs,pair),dummy,key,'measure')>=0 else out[i:i+2]
            out=m
        res=[]
        def split(ks):
            if engrave(slots_of(vs,ks),dummy,key,'measure')>=0: res.append(ks); return
            n=nt(ks); best=None
            for a in range(len(ks)-1):
                left=nt(ks[:a+1]); k=ks[a]
                if left<3 or n-left<3: continue
                if isb(T0[k][1]): c=abs(left-n/2)*1.0-2.5
                elif isb(T0[ks[a+1]][1]): continue
                else: c=abs(left-n/2)*1.0+6*sum(1 for v in vs if not (clean(v[ks[a+1]][0])[:1] in ' \n'))/len(vs)
                if best is None or c<best[0]: best=(c,a)
            split(ks[:best[1]+1]); split(ks[best[1]+1:])
        mx=max(nt(k) for k in out); sh=[]          # a phrase stops short only if it is much shorter than the longest of its stanza
        for ks in out:
            z=len(res); split(ks); sh+=[nt(ks)<.6*mx]*(len(res)-z)
        return res,sh
    def render(labs,vs,final,tight=False):
        ls,sh=lines(vs); T0=vs[0]; out=[]; nt=lambda ks:sum(1 for k in ks if not isb(T0[k][1]))
        inl=final and (tight or nt(ls[-1])<7)
        for i,ks in enumerate(ls):
            sl=slots_of(vs,ks)
            if i+1<len(ls) and not sl[-1].bar:
                sl[-1].hy=[not (clean(v[ls[i+1][0]][0])[:1] in ' \n') for v in vs]
            if inl and i==len(ls)-1:
                am_=sl+amslots()
                if engrave(am_,labs,key,'measure',amen=True)>=0: out.append(engrave(am_,labs,key,amen=True,short=sh[i])); continue
                inl=False
            out.append(engrave(sl,labs,key,short=sh[i]))
        if final and not inl: out.append(engrave(amslots(),[lastn],key,amen_only=True))
        for o in out:
            if o[3]<-.5: print('TIGHT',f,round(o[3],1))
        return out
    def flow(labs,vs,final):
        '''the stanza as continuous music: lines are filled, breaking at bars or between words where possible'''
        sl=slots_of(vs,range(len(vs[0]))); at=[]             # atoms: a note group with the bars after it
        for q in sl:
            if q.bar: at[-1].append(q)
            else:
                if q.tie: at[-1].append(q)
                else: at.append([q])
        n0=len(at)
        if final: at.append(amslots())
        n=len(at); dummy=labs; best=[(0,None)]+[None]*n
        def mid(j):   # share of verses in which a word is cut by a break before atom j
            if j>=n0: return 0
            return sum(1 for t in at[j][0].tx if not t[1])/len(vs)
        for j in range(1,n+1):
            for i in range(j-1,-1,-1):
                if best[i] is None: continue
                line=sum(at[i:j],[]); am_=final and j==n
                if am_ and i>=n0: continue                  # Amen never alone on a line
                sk=engrave(line,dummy,key,'measure',amen=am_)
                if sk<0: break
                last=at[j-1][-1].bar if j<n else None
                br=0 if j==n else (0 if last and last[0]==':' else .02 if last and last==';' else .05 if last else .12+.5*mid(j))
                if j<n and not last: # no stray word of a phrase at the start of a line, nor its first word at the end
                    if any(q.bar for q in at[j]) or (j+1<n0 and any(q.bar for q in at[j+1])): br+=.3
                    if j>=2 and at[j-2][-1].bar: br+=.2
                c=best[i][0]+1+(max(0,sk-20)/W)**2*2.2+br
                if best[j] is None or c<best[j][0]: best[j]=(c,i)
        if best[n] is None: return None
        cuts=[];j=n
        while j: cuts.append((best[j][1],j)); j=best[j][1]
        out=[]
        for i,j in reversed(cuts):
            line=sum(at[i:j],[]); am_=final and j==n
            if j<n0 and not line[-1].bar: line[-1].hy=[not t[1] for t in at[j][0].tx]
            out.append(engrave(line,labs,key,amen=am_))
        return out
    H=lambda o,gap:sum(x[1]+x[2] for x in o)+gap*(len(o)-1)
    flat=[(gi,k) for gi,g in enumerate(G) for k in range(len(g[0]))]; N=len(flat); memo={}
    def piece(gi,a,b,final,m):
        global LH,GAP,TOP,BOT
        if (gi,a,b,final,m) not in memo:
            fl=m>=10; LH,GAP,TOP,BOT,ti=MODES[m%10]; o=(flow if fl else render)(G[gi][0][a:b],G[gi][1][a:b],final,*(() if fl else (ti,))); memo[gi,a,b,final,m]=(o,H(o,GAP))
        return memo[gi,a,b,final,m]
    def page(a,b,m):      # verses a..b-1 of the whole hymn
        out=[];h=0;i=a
        while i<b:
            gi,k=flat[i]; j=i
            while j<b and flat[j][0]==gi: j+=1
            o,x=piece(gi,k,k+j-i,j==N,m); out.append(o); h+=x+(BLOCK(m) if len(out)>1 else 0); i=j
        return out,h+(tail if b==N else 0)
    for n in range(minp,N+1):
        for m,room in (([(m,avail1) for m in(0,1,2,3,4,10,12,14)]+[(m,avail1b or 0) for m in(0,1,2,3,4,10,12,14)] if n==1 else [(m,avail1) for m in range(6-(n!=2))]) if mel.upper() not in FLOWING else [(m,avail1) for m in (16,10,12,14)]):
            best=None
            for cut in itertools.combinations(range(1,N),n-1):
                e=[0,*cut,N]; pg=[page(p,q,m) for p,q in zip(e,e[1:])]
                if all(h<=room if i==0 else h<=avail for i,(_,h) in enumerate(pg)):
                    inside=sum(1 for c in cut if flat[c][0]==flat[c-1][0]) if len(G)>1 else 0
                    sc=(inside,max(h for _,h in pg)-min(h for _,h in pg))
                    if best is None or sc<best[0]: best=(sc,pg)
            if best: return [p for p,_ in best[1]],alts,m,best[1][0][1]
    raise SystemExit('no layout for '+f)
if __name__=='__main__':
    TH=float(os.environ.get('TH','542'))
    # numbers
    num={};lab={};n=0
    for i,l in enumerate(L):
        if 'gregorioscore{' in l:
            n+=1; num[i]=n
            for k in re.findall(r'\\label\{([^}]*)\}',l): lab[k]=n
    def see(l): return re.sub(r'p\.~\\pageref\*\{([^}]*)\}',lambda m:'no.~%d'%lab[m[1]] if m[1] in lab else m[0],l)
    # what belongs together: headings that must stand on the page with the hymn
    info={};head=[]
    for i,l in enumerate(L):
        if i<L.index('\\chapter{Proper of Time}') or not l.strip() or l.startswith('%'): continue
        if i in num: info[i]=head; head=[]
        elif l.startswith('\\chapter'): head=[i]
        elif l.startswith('\\section'): head=head+[i] if head and L[head[-1]].startswith('\\chapter') else [i]
        elif l.startswith('\\commonref') and head: head.append(i)
        else: head=[]
    def parts(i):
        l=L[i]; mode=re.search(r'greannotation\{([^}]*)\}',l)[1]
        at=l[l.index('\\attribution{'):]; assert re.search(r'\.\}\}$',at),at; at=re.sub(r'\.\}\}$',lambda m:', Mode~%s.}}'%mode,at)
        h=re.sub(r'\\greannotation\{[^}]*\}','',see(l[:l.index('\\gresetinitiallines')])); m=re.match(r'\\subsection\{[^}]*\}',h)
        return (m[0] if m else ''),h[len(m[0]) if m else 0:],at
    pre=re.sub(r'\[latin,english\]\{babel\}','[english]{babel}',s[:s.index('\\begin{titlepage}')])
    if '--probe' in sys.argv:
        o=pre+'\\newlength{\\pw}\n\\typeout{TEXTHEIGHT \\the\\textheight}\n\\makeatletter\\@openrightfalse\\makeatother\n'
        for i in num:
            sub,rest,at=parts(i); hd=info[i]
            strip=lambda x:re.sub(r'\\(index\[[^\]]*\]|label)\{(?:[^{}]|\{[^{}]*\})*\}','',see(x))
            t=re.sub(r'^\\subsection\{|\}$','',sub)
            for tag,hs in(('F',hd),('M',[] if any(L[k].startswith('\\commonref') for k in hd) else hd)):
                o+='\\clearpage\n'+'\n\n'.join(strip(L[k]) for k in hs)+'\n\n'+sub+strip(rest)+'\\par\\typeout{PROBE %d %s \\the\\pagetotal\\space\\the\\pagedepth}x\n'%(num[i],tag)
            o+='\\setbox0\\hbox{\\normalfont\\large\\sc %s}\\setbox1\\vbox{\\hsize=324pt\\parindent=17pt %s}\\typeout{SIZE %d \\the\\wd0\\space\\the\\dimexpr\\ht1+\\dp1\\relax}\n'%(t,at,num[i])
        open('probe.tex','w',encoding='utf-8').write(o+'\\end{document}'); sys.exit()
    pt=lambda x:float(x.replace('pt','')); pl=open('probe.log',encoding='utf-8',errors='replace').read().replace('\n','')if False else open('probe.log',encoding='utf-8',errors='replace').read()
    TH=pt(re.search(r'TEXTHEIGHT (\S+)',pl)[1]); hh={(int(a),b):pt(c)+pt(d) for a,b,c,d in re.findall(r'PROBE (\d+) ([FM]) (\S+?pt) ?(\S+?pt)',pl)}; sz={int(a):(pt(b),pt(c)) for a,b,c in re.findall(r'SIZE (\d+) (\S+?pt) ?(\S+?pt)',pl)}
    assert len(sz)==len(num)==len(hh)/2,(len(sz),len(hh))
    import json
    SPREAD=set(json.load(open('spread.json'))) if os.path.exists('spread.json') else set()   # one-page hymns opened over two facing pages where a blank page would fall
    TUCK={int(a):b for a,b in json.load(open('tuck.json')).items()} if os.path.exists('tuck.json') else {}   # room to keep under a hymn for the references that follow it
    out=[];crowd={};stat={};ms={};before={};after={};body={}
    for i in num:
        k=num[i]; f=re.search(r'gregorioscore\{chants/([^}]*)\}',L[i])[1]; mel=re.search(r'\\textsc\{([^}]*)\}',L[i])[1]; sub,rest,at=parts(i)
        up=bool(sub) and ((324-sz[k][0])/2>36 or ' (' in sub)            # is there room for the number beside the heading?
        ex=(0 if up else 19)+(13 if '<alt>' in open(R+'chants/'+f+'.gabc',encoding='utf-8').read() else 0); tail=sz[k][1]+5.5
        tk=TUCK.get(k,0)
        if tk:
            q=build(f,mel,TH-hh[k,'F']-ex-1-tk,TH-20,tail,TH-hh[k,'M']-ex-1-tk)
            if len(q[0])>1 or q[2]>=10: tk=0
        pg,alts,m,h1=build(f,mel,TH-hh[k,'F']-ex-1-tk,TH-20,tail,TH-hh[k,'M']-ex-1-tk,2 if k in SPREAD else 1); crowd[k]=(len(pg),m,round(h1),sum(len(g[0]) for g in groups(f)[1])); stat[len(pg)]=stat.get(len(pg),0)+1; ms[m]=ms.get(m,0)+1; g=MODES[m%10][1]
        o=sub+('\\HU{%d}'%k if up else '')+rest
        for pi,p in enumerate(pg):
            for b,sy in enumerate(p):
                pc=('\\G{%s}'%r1(g)).join(x[0] for x in sy)+('\\AT{%s}'%at if pi==len(pg)-1 and b==len(p)-1 else '')
                if pi==0 and b==0: o+='\\nopagebreak\\BL{%s%s%s}'%('' if up else '\\HN{%d}'%k,'\\ALT{%s}'%'; '.join(alts) if alts else '',pc)
                elif b==0: o+='\\newpage\\HC{%d}\\BL{%s}'%(k,pc)
                else: o+='\\nopagebreak\\vskip %dpt\\BL{%s}'%(BLOCK(m),pc)
        body[i]=o; first=info[i][0] if info[i] else i
        if len(pg)>1:
            if L[first].startswith('\\chapter'): before[first]='\\FACING{%d}\n'%k
            else: before[first]='\\FACING{%d}\n'%k
        elif any(L[z].startswith('\\commonref') for z in info[i]) and h1<=TH-hh[k,'F']-ex-1: before[first]='\\NEED{%s}\n'%r1(min(TH-2,hh[k,'F']+ex+h1+1))
    for i,l in enumerate(L): out.append(before.get(i,'')+(body[i] if i in num else see(l))+after.get(i,''))
    json.dump(crowd,open('crowd.json','w')); print('spacing used',dict(sorted(ms.items())))
    t='\n'.join(out)
    for i in num:
        f=re.search(r'gregorioscore\{chants/([^}]*)\}',L[i])[1]; do,G,am,al,ln=groups(f); la=[x for g in G for x in g[0]]; nn=[int(re.sub(r'\D','',x)) for x in la]
        if nn[0]!=1 or any(b-a not in(0,1) for a,b in zip(nn,nn[1:])) or (len(set(la))!=len(la)): print('LABELS',f,la)
        for g in G:
            for v in g[1]:
                if not clean(v[0][0]).strip() or any(not clean(x).strip() and not isb(q) and x!='\0' for x,q in v): print('EMPTY',f,[(x,q) for x,q in v if not isb(q) and not clean(x).strip()][:3])
    MAC=r'''
%%%%%%%%%% Modern notation
\newfontfamily\modernmusic{emmentaler-20.otf}
\makeatletter
\directlua{function mg(n) tex.sprint("\string\\char"..luaotfload.aux.slot_of_name(font.current(),n).."\string\\relax") end}
\newcommand{\T}[3]{\rlap{\hskip#1pt\raise#2pt\hbox{#3}}}                       % text at x, y
\newcommand{\MG}[1]{{\fontsize{18.8}{18.8}\modernmusic\directlua{mg("#1")}}}
\newcommand{\A}[3]{\T{#1}{#2}{\MG{#3}}}                                        % accidental
\newsavebox{\blacknote}\newsavebox{\hollownote}
\AtBeginDocument{\savebox{\blacknote}{\MG{noteheads.s2}}\savebox{\hollownote}{\MG{noteheads.s1}}}
\newcommand{\N}[2]{\T{#1}{#2}{\copy\blacknote}}                               % note
\renewcommand{\H}[2]{\T{#1}{#2}{\copy\hollownote}}                              % lengthened note
\newcommand{\R}[4]{\T{#1}{#2}{\vrule width #3pt height #4pt depth 0pt}}        % line
\renewcommand{\S}[3]{\T{#1}{#2}{\pdfextension literal{q 0.22 w 1 j \slurpath#3 }}}
\def\slurpath#1 #2 #3 #4 #5 #6 #7 #8 #9 {0 0 m #1 #2 #3 #4 #5 #6 c #7 #8 #9 \slurend}
\def\slurend#1 {#1 0 0 c b Q}
\newcommand{\D}[3]{\T{#1}{#2}{\pdfextension literal{q 0.6 w 1 J [1.6 1.8] 0 d \dashpath#3 }}} % broken slur
\def\dashpath#1 #2 #3 #4 #5 #6 #7 #8 #9 {0 0 m #1 #2 #3 #4 #5 #6 c S Q\gobbleone}
\def\gobbleone#1 {}
\newcommand{\V}[3]{\T{0}{#2}{\hbox to #1pt{\hss#3.}}}                           % verse number
\newcommand{\K}[1]{\R{0}{-.2}{#1}{.4}\R{0}{4.5}{#1}{.4}\R{0}{9.2}{#1}{.4}\R{0}{13.9}{#1}{.4}\R{0}{18.6}{#1}{.4}\T{1.9}{4.7}{\gclef}}
\newcommand{\gclef}{@CLEF@}
\newcommand{\Y}[4]{\par\nointerlineskip\noindent\hbox to 324pt{\vrule width 0pt height #1pt depth #2pt\relax\fontsize{10.5}{#3}\selectfont#4\hss}\par}
\newcommand{\G}[1]{\nointerlineskip\vskip#1pt }
\newcommand{\HN}[1]{\write-1{HYMN #1 \the\c@page}\hbox{\fontsize{13}{13}\selectfont\textbf{#1}}\nointerlineskip\vskip5pt }
\newcommand{\HC}[1]{\hbox{\fontsize{13}{13}\selectfont\textbf{#1}\small\textit{ (continued)}}\nointerlineskip\vskip5pt }
\newcommand{\ALT}[1]{\hbox{\footnotesize\textit{#1.}}\nointerlineskip\vskip4pt }
\newcommand{\BL}[1]{\par\nointerlineskip\vbox{\hsize=324pt\parindent=17pt\relax#1}}
\renewcommand{\bottomtitlespace}{.07\textheight}
\newcommand{\HU}[1]{\par\write-1{HYMN #1 \the\c@page}\dimen0=\prevdepth\dimen2=\lastskip\ifdim\dimen0<0pt \dimen4=0pt \else\dimen4=\dimen0 \fi\nobreak\nointerlineskip % number beside the heading
  \vbox to 0pt{\vss\hbox{\fontsize{13}{13}\selectfont\textbf{#1}}\kern\dimexpr\dimen2+\dimen4+4.7pt\ifhourtwolines+14pt\fi\relax}\nobreak\prevdepth=\dimen0 }
\newcommand{\FACING}[1]{\clearpage\ifodd\c@page\typeout{BLANK \the\c@page\space #1}\hbox{}\thispagestyle{empty}\newpage\fi}  % two-page hymns begin on the left
\newcommand{\NEED}[1]{\par\ifdim\dimexpr\pagegoal-\pagetotal\relax<#1pt \newpage\fi}
\newcommand{\AT}[1]{\nointerlineskip\vskip5pt #1}
\makeatother
'''.replace('@CLEF@',FD['clef'])
    # the Melody Catalog: hymnal-catalog.lua makes the text; the melodies are engraved here, from chants/melody--N.gabc
    CS=.74; W0=W; cat=''
    for mel in sorted({re.search(r'\\textsc\{([^}]*)\}',L[i])[1] for i in num}):
        nm=re.split('[ ~]',mel)[1]; b,do=clef(open(R+'chants/melody--%s.gabc'%nm,encoding='utf-8').read().split('%%\n',1)[1]); ln=[[]]
        for x,n_ in keys.tokens(b,do):
            n_=n_.strip()
            if n_ in('z','Z'): ln.append([])
            elif n_: ln[-1].append(Slot(bar=n_) if isb(n_) else Slot(raw=notes(n_,do),tx=[('',True)]))
        W=324/CS; o=''
        def fit(l):       # a line too long for the page is divided at the bar nearest its middle
            if engrave(l,['1'],Key(mel),'measure')>=0: return [l]
            bs=[k for k,q in enumerate(l[:-1]) if q.bar]
            k=min(bs,key=lambda k:abs(k-len(l)/2)) if bs else len(l)//2
            return fit(l[:k+1])+fit(l[k+1:])
        for l in [y for l in ln if l for y in fit(l)]:
            q,ht,dp,_=engrave(l,['1'],Key(mel)); lo=float(re.match(r'\\Y\{[^}]*\}\{([^}]*)\}',q)[1])-13+1.5
            q=re.sub(r'\\V\{[^}]*\}\{[^}]*\}\{[^}]*\}','',q); q=re.sub(r'^(\\Y\{[^}]*\})\{[^}]*\}',lambda m:m[1]+'{%s}'%r1(max(lo,2)),q); o+=('\\G{7}' if o else '')+q
        k=o.rindex('\\Y{'); o=o[:k]+re.sub(r'^(\\Y\{[^}]*\})\{([^}]*)\}',lambda z:z[1]+'{%s}'%r1(max(float(z[2]),10)),o[k:])      # the same space under every melody
        cat+='\\expandafter\\def\\csname melody@%s\\endcsname{%s}\n'%(nm,o)
    W=W0
    j=t.index('\\begin{document}'); t=t[:j]+MAC+t[j:]
    t=re.sub(r'\\newcommand\{\\melodyscore\}.*',lambda m:'\\newcommand{\\melodyscore}[1]{\\vskip5pt\\hbox to \\hsize{\\scalebox{%s}{\\vbox{\\hsize=%.1fpt\\csname melody@#1\\endcsname}}\\hss}}'%(CS,324/CS),t,1)
    k=t.index('\\melodycatalog\n',t.index('\\chapter{Melody Catalog}')); t=t[:k]+cat+t[k:]
    def rep(a,b):
        global t
        assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
    rep('{\\hymnalsource}{\\jobname.tex}','{\\hymnalsource}{Hymnal-Divine-Office-2027--Chant-Notation.tex}')
    rep('pdftitle={Hymnal for the Divine Office}','pdftitle={Hymnal for the Divine Office: Modern Notation}')
    rep('\\textsc{Dominican Tradition}\n','\\textsc{Dominican Tradition}\\\\ \\vspace{12pt} \\large \\textsc{in Modern Notation}\n')
    rep('\\vspace*{44pt}','\\vspace*{12pt}')
    t=t.replace('hymns-index','hymns-index-modern').replace('hymns-index-modern.ist','hymns-index.ist')
    rep('\n\\chapter{Proper of Time}','\n\\chapter{Proper of Time}\\makeatletter\\@openrightfalse\\makeatother % later chapters may begin on either side')
    open('mn.tex','w',encoding='utf-8').write(t); print('hymns',n,'blocks',stat,'size',len(t),'page refs left',set(re.findall(r'\\pageref\*?\{([^}]*)\}',t)))
