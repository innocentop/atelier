import re,os,sys
from fontTools.ttLib import TTFont
R=os.path.expanduser('~/mnt/2027office/'); s=open(R+'Hymnal-Divine-Office-2027.tex').read(); L=s.split('\n')
pre=s[:s.index('\\begin{titlepage}')].replace('[latin,english]{babel}','[english]{babel}')
a=[i for i,l in enumerate(L) if l.startswith('\\chapter{Dominican Daily')][0]; b=[i for i,l in enumerate(L) if l.startswith('\\chapter{Four-Week')][0]
num={};lab={};n=0
for i,l in enumerate(L):
    if 'gregorioscore{' in l:
        n+=1; num[i]=n
        for k in re.findall(r'\\label\{([^}]*)\}',l): lab[k]=n
print('hymns',n)
def see(l): return re.sub(r'\\textit\{p\.~\\pageref\*\{([^}]*)\}\.\}',lambda m:'\\textit{no.~%d.}'%lab[m[1]],l)
NUM=r'''
\newcommand{\hymnnumber}[2]{\par\nointerlineskip\vbox to 0pt{\vskip#2\hbox to 0pt{\fontsize{13}{13}\selectfont\textbf{#1}\hss}\vss}\nointerlineskip}
'''
# --- chant
o=''
for i in range(a,b):
    l=see(L[i]); l=re.sub(r'\\index\[[^\]]*\]\{(?:[^{}]|\{[^}]*\})*\}(\\nopagebreak)?|\\label\{[^}]*\}(\\nopagebreak)?','',l)
    if i in num: l=l.replace('\\gregorioscore','\\hymnnumber{%d}{-2pt}\\gregorioscore'%num[i])
    o+=l+'\n'
open('dh1.tex','w').write(pre.replace('\\begin{document}',NUM+'\\begin{document}')+'\\setcounter{page}{151}\n'+o+'\\end{document}')
# --- modern
F=TTFont(os.path.expanduser('~/mnt/Fonts/MinionPro-Regular-Modified.otf')); cm=F.getBestCmap(); hm=F['hmtx']; em=F['head'].unitsPerEm
FS=10.5
def tw(t): return sum(hm[cm.get(ord(c),'space')][0] for c in t)/em*FS
W=324.0; SP=4.7; NH=1.32*SP
TK=re.compile(r'((?:<v>.*?</v>|[^()])*)\(([^)]*)\)')
def parse(f):
    t=open(R+'chants/'+f+'.gabc').read().split('%%\n')[1].strip(); m=re.match(r'\(([cf])(b?)(\d)\)',t); t=t[m.end():]
    ref='bdfhj'[int(m[3])]; base=(ord(ref)-97) if m[1]=='c' else ord(ref)-97+4  # do
    V=[];c=[]
    for x,nn in TK.findall(t):
        c.append((x,nn))
        if nn=='::': V.append(c);c=[]
    return base,V
def pitches(n,base):
    out=[];acc={}
    for m in re.finditer(r'([a-m])([xXyY#])?',re.sub(r'v|w|s','',n) if False else re.sub(r'[vwso~<>!/\'_.]','',n).replace('G','g').replace('F','f').replace('E','e').replace('D','d').replace('C','c').replace('H','h').replace('I','i')):
        if m[2]: acc[m[1]]='flat' if m[2] in 'xX' else 'natural'; continue
        d=ord(m[1])-97-base   # steps from do (C5)
        out.append((d+5,acc.pop(m[1],None)))      # staff position: C5 = third space = 5 (E4 line=0)
    return out
isb=lambda n:n[0] in ';:,'
def clean(t): return re.sub(r'[{}*]|\d+\.','',t)
P=lambda x,y,b:'\\choralput{%.2f}{%.2f}{%s}'%(x,y,b)
def rule(x,y,w,h): return P(x,y,'\\vrule width %.2fpt height %.2fpt depth 0pt'%(w,h))
def gl(x,y,g,sc=1): return P(x,y,'\\choralglyph{%.2f}{%s}'%(4*SP*sc,g))

G1=0.62*SP
def offs(pp):
    """x offsets of the notes of one neume: a little wider, and wider still for leaps"""
    o=[0]
    for (a,_),(b,_) in zip(pp,pp[1:]):
        d=abs(a-b); o.append(o[-1]+NH*(1.22 if d<=1 else 1.3 if d==2 else 1.42 if d==3 else 1.55))
    return o
def slur(pp,x):
    """returns drawing and extreme y; one arc shape, bowed square to the line joining the outer notes"""
    o=offs(pp); xs=[x+NH/2+q for q in o]; ys=[d*SP/2 for d,_ in pp]
    best=None
    for side in((-1,) if max(d for d,_ in pp)>=10 else (1,)):   # above the notes; below only if the group reaches ledger lines above the staff
        gap=G1+1.45; xa,xb=xs[0],xs[-1]; ya,yb=ys[0]+side*gap,ys[-1]+side*gap
        # soften the tilt: move the end lying nearer the staff side outward, at most 2pt
        lift=min(2.0,0.45*abs(ya-yb))
        if side*(ya-yb)<0: ya+=side*lift
        else: yb+=side*lift
        L=((xb-xa)**2+(yb-ya)**2)**.5; h=max(2.9,min(4.4,0.29*L)); need=h
        for xm,ym in zip(xs[1:-1],ys[1:-1]):
            t=(xm-xa)/(xb-xa); c=ya+(yb-ya)*t; need=max(need,(side*(ym+side*(gap+.2)-c))/0.75)
        ext=need-h; pos=0 if (sum(ys)/len(ys)<4*SP/2)==(side<0) else 1
        k=(ext>0.4,ext if ext>0.4 else 0,pos)
        if best is None or k<best[0]: best=(k,side,need,xa,ya,xb,yb,L)
    _,side,h,xa,ya,xb,yb,L=best
    ux,uy=(xb-xa)/L,(yb-ya)/L; nx,ny=(-uy,ux) if side>0 else (uy,-ux)
    def ct(t,hh): return ux*L*t+nx*hh, uy*L*t+ny*hh
    a1=ct(.22,h);a2=ct(.78,h);b1=ct(.24,h-0.95);b2=ct(.76,h-0.95)
    q='\\pdfextension literal{q 0.22 w 1 j 0 0 m %.2f %.2f %.2f %.2f %.2f %.2f c %.2f %.2f %.2f %.2f 0 0 c b Q}'%(*a1,*a2,xb-xa,yb-ya,*b2,*b1)
    return P(xa,ya,q),side,(min(ya,yb)-h*.8 if side<0 else 99),(max(ya,yb)+h*.8 if side>0 else -99)
def bar(nn,x):
    if nn=='::': return rule(x,0,0.5,4*SP)+rule(x-2.2,0,0.5,4*SP)
    if nn[0]==':': return rule(x,0,0.5,4*SP)
    if nn[0]==',' or nn[1:]: return rule(x,3.5*SP,0.6,SP)      # quarter bar: crosses one line
    return rule(x,SP,0.5,2*SP)                                   # half bar: middle of the staff
LONG='hollow'
import clefs
CLEF=clefs.OPT[1][1]   # MusiXTeX G clef
def hymn(f,mode):
    base,V=parse(f); vs=V[:-1]; am=V[-1]; nv=len(vs)
    # systems: split at (;) and (:) line ends = tokens followed by newline
    sysl=[];cur=[]
    T0=vs[0]
    for k,(x,nn) in enumerate(T0):
        cur.append(k)
        if isb(nn) and (k==len(T0)-1 or T0[k+1][0].startswith('\n')): sysl.append(cur);cur=[]
    out=[]
    inl=sum(1 for k in sysl[-1] if not isb(T0[k][1]))<7   # short last phrase: Amen on the same line, level with the last verse
    if not inl: sysl.append('A')
    for si,ks in enumerate(sysl):
        last=inl and si==len(sysl)-1; slots=[]; A_=ks=='A'; nv=1 if A_ else len(vs)
        if A_: slots=[('n',pitches(am[0][1],base),[('A',True)],None),('n',pitches(am[1][1],base),[('men.',False)],None),('b','::',None,None)]; ks=[]
        for k in ks:
            nn=T0[k][1]
            if isb(nn): slots.append(('b',nn,None,None)); continue
            tx=[]
            for v in vs:
                raw=v[k][0]; w=clean(raw); new=(w[:1] in ' \n') or k==0; w=w.strip(); hy=w.endswith('-'); tx.append((w.rstrip('-'),new))
            slots.append(('n',pitches(nn,base),tx,None))
        if last:
            slots.append(('n',pitches(am[0][1],base),None,'A')); slots.append(('n',pitches(am[1][1],base),None,'men.')); slots.append(('b','::',None,None))
        x0=4.0*SP; nums=9.5
        # extents of each slot: left/right of anchor (centre of first note)
        def ext(sl):
            if sl[0]=='b': return None
            p=sl[1]; r=NH/2+offs(p)[-1]; l=NH/2+(5 if p[0][1] else 0); return l,r
        def txt(sl,j):
            if sl[2] is None: t=sl[3]; new=(t=='A')
            else: t,new=sl[2][j]
            w=tw(t)
            if len(sl[1])>1: return -NH/2,w-NH/2,new
            return -w/2,w/2,new
        N=[i for i,q in enumerate(slots) if q[0]=='n']; gaps=[]
        for u,v in zip(N,N[1:]):
            A,B=slots[u],slots[v]; bars=[q for q in slots[u+1:v]]
            g=ext(A)[1]+ext(B)[0]+(3.0 if not bars else 13.0 if bars[0][1]=='::' else 9.0)
            for j in range(nv):
                ta=txt(A,j);tb=txt(B,j); g=max(g,ta[1]-tb[0]+(3.0 if tb[2] else 4.6))
            gaps.append(g)
        fl=max(-txt(slots[N[0]],j)[0] for j in range(nv)); start=max(x0+nums-6.5+fl, x0+ext(slots[N[0]])[0]+3)
        lastr=max([ext(slots[N[-1]])[1]]+[txt(slots[N[-1]],j)[1] for j in range(nv)]); endb=7.0
        tot=start+sum(gaps)+max(lastr,ext(slots[N[-1]])[1]+endb)
        if last: am2=len(gaps)-2
        slack=W-tot; full=slack<W*0.42 and not last
        width=W if full else tot+(len(gaps))*6
        ex=(width-tot)/len(gaps)
        X=[start]
        for g in gaps: X.append(X[-1]+g+ex)
        if slack<0: print('TIGHT',f,si,round(slack,1))
        q=''
        for i in range(5): q+=rule(0,i*SP-0.2,width,0.4)
        q+=P(0.4*SP,SP,CLEF)
        low=0;hi=8;slo=99;shi=-99
        pos=dict(zip(N,X))
        for i in N:
            sl=slots[i]; x=pos[i]-NH/2; pp=sl[1]
            held=set()
            if i+1<len(slots) and slots[i+1][0]=='b': held={len(pp)-1}|({0} if len(pp)==2 else set())
            sd=-1
            if len(pp)>1:
                sq,sd,lo,up=slur(pp,x); q+=sq; slo=min(slo,lo); shi=max(shi,up)
            oo=offs(pp)
            for z,(d,ac) in enumerate(pp):
                nx=x+oo[z]; low=min(low,d); hi=max(hi,d); hol=z in held and LONG=='hollow'
                if ac: q+=gl(nx-1.05*SP,d*SP/2,'accidentals.'+ac)
                q+=gl(nx-(0.03*SP if hol else 0),d*SP/2,'noteheads.s1' if hol else 'noteheads.s2')
                if z in held and LONG=='dash':
                    e=-sd; yy=d*SP/2+e*(1.0*SP); q+=rule(nx+0.1,yy-0.3,NH-0.2,0.6)
                for ll in range(-2,d-1,-2): q+=rule(nx-0.3*SP,ll*SP/2-0.3,NH+0.6*SP,0.6)
                for ll in range(10,d+1,2): q+=rule(nx-0.3*SP,ll*SP/2-0.3,NH+0.6*SP,0.6)
        for i,sl in enumerate(slots):
            if sl[0]!='b': continue
            pr=max(k for k in N if k<i); nx=[k for k in N if k>i]
            bx=((pos[pr]+ext(slots[pr])[1])+(pos[nx[0]]-ext(slots[nx[0]])[0]))/2 if nx else width-0.5
            q+=bar(sl[1],bx)
        ty=min(low*SP/2-2,slo+1.0,0)-13.0; LH=12.4
        for j in range(nv):
            y=ty-j*LH; q+=P(0,y,'\\hbox to %.2fpt{\\hss %d.}'%(x0+nums-10.5,len(vs) if A_ else j+1)) if si==0 or True else ''
            for m_,i in enumerate(N):
                sl=slots[i]
                if sl[2] is None: continue
                l,r,new=txt(sl,j); t=sl[2][j][0]; q+=P(pos[i]+l,y,t)
                if m_+1<len(N) and slots[N[m_+1]][2] is not None:
                    l2,r2,new2=txt(slots[N[m_+1]],j)
                    if not new2: hx=(pos[i]+r+pos[N[m_+1]]+l2)/2; q+=P(hx-tw('-')/2,y,'-')
                    
        if last:
            y=ty-(nv-1)*LH; ii=[i for i in N if slots[i][2] is None]
            for i in ii: l,r,_=txt(slots[i],0); q+=P(pos[i]+l,y,slots[i][3])
            r=pos[ii[0]]+txt(slots[ii[0]],0)[1]; l=pos[ii[1]]+txt(slots[ii[1]],0)[0]; q+=P((r+l)/2-tw('-')/2,y,'-')
        ht=max(27.4,hi*SP/2+3,shi+1); dp=-(ty-(nv-1)*LH)+3.5
        out.append('\\hymnsystem{%.2f}{%.2f}{%s}'%(ht,dp,q))
    return out
MAC=r'''
\newfontfamily\choralmusicfont{emmentaler-20.otf}[Path=/PATH/]
\newcommand{\choralput}[3]{\rlap{\hskip#1pt\raise#2pt\hbox{#3}}}
\makeatletter
\newcommand{\choralglyph}[2]{{\fontsize{#1}{#1}\choralmusicfont\directlua{local s=luaotfload.aux.slot_of_name(font.current(),"#2") tex.sprint("\string\\char"..s.."\string\\relax")}}}
\makeatother
\newcommand{\hymnsystem}[3]{\par\nointerlineskip\noindent\hbox to 324pt{\vrule width 0pt height #1pt depth #2pt\relax\fontsize{10.5}{12.4}\selectfont #3\hss}\par}
\newcommand{\systemskip}{\nointerlineskip\vskip 9pt}
'''.replace('/PATH/',os.path.expanduser('~/mnt/texmf-dist/fonts/opentype/public/lilyglyphs/'))
o='';
for i in range(a,b):
    l=see(L[i])
    if i not in num: o+=l+'\n'; continue
    h=re.match(r'\\subsection\{([^}]*)\}',l)[1]; f=re.search(r'chants/([^}]*)\}',l)[1]; mode=re.search(r'greannotation\{([^}]*)\}',l)[1]; at=re.search(r'\\attribution\{.*$',l)[0]
    S=hymn(f,mode)
    at=re.sub(r'\)\.\}\}$',lambda m:'), Mode~%s.}}'%mode,at); assert 'Mode~' in at
    o+='\\subsection{%s}\\nopagebreak\\nointerlineskip\\vbox{\\hsize=324pt \\parindent=17pt \\hbox{\\fontsize{13}{13}\\selectfont\\textbf{%d}}\\nointerlineskip\\vskip5pt%s\\nointerlineskip\\vskip5pt %s}\n'%(h,num[i],'\\systemskip '.join(S),at)
open('dh2.tex','w').write(pre.replace('\\begin{document}',NUM+MAC+'\\begin{document}')+'\\setcounter{page}{151}\n'+o+'\\end{document}')

