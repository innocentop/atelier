"""Compline O.P. 2027: makes the modern-notation edition from Compline-book.tex and its GABC chants.
Run it through build_compline.py."""
import re,os,sys,json
import modern as M
from keys import R,clef
import compline_engrave as C
from compline_layout import LAYOUT,HYMNPAGES,KEYS,SAMEKEY,DIVIDE,GAPS,TURN,FACING
NAME='Compline-book--Modern-Notation'
rd=lambda p:open(R+p,encoding='utf-8-sig').read()
nocom=lambda t:re.sub(r'(?m)(?<!\\)%.*\n[ \t]*|(?<!\\)%.*$','',t)
MAIN=rd('Compline-book.tex'); PRE,BODY=MAIN.split('\\begin{document}',1)
def group(t,i):
    """end of the {...} that begins at i"""
    d=0
    for k in range(i,len(t)):
        if t[k]=='{' and t[k-1]!='\\': d+=1
        if t[k]=='}' and t[k-1]!='\\':
            d-=1
            if not d: return k+1
    raise SystemExit('unbalanced braces near '+t[i:i+60])
def drop(t,name,n):
    """remove a setting and its n arguments"""
    o='';i=0
    for m in re.finditer(re.escape(name)+r'(?![A-Za-z@])',t):
        if m.start()<i: continue
        o+=t[i:m.start()]; i=m.end()
        for _ in range(n): i=group(t,t.index('{',i))
    return o+t[i:]
def settings(t):
    for a,n in (('\\grechangestyle',2),('\\grechangedim',3),('\\gresetinitiallines',1),('\\gresetlyriccentering',1),('\\closerchantspacing',0),('\\normalchantspacing',0)): t=drop(t,a,n)
    t=re.sub(r'\\grechangenextscorelinedim\{[^}]*\}\{[^}]*\}\{[^}]*\}\{[^}]*\}','',t)
    return t
gb=lambda f:rd(f+'.gabc').split('%%\n',1)[1]
# ------------------------------------------------ scores: name -> list of elements
EL={};SRC={}
def elements(k):
    if k not in EL:
        try: EL[k]=C.read(SRC[k])
        except Exception as e: raise SystemExit('%s: %r'%(k,e))
    return EL[k]
use=[]                 # (kind, name) in the order of the book
def snippet(m_src,body):
    k='%s#%d'%(m_src,sum(1 for x in SRC if x.startswith(m_src+'#'))+1)
    for x,b in SRC.items():
        if x.startswith(m_src+'#') and b==body: return x
    SRC[k]=body; return k
def expand(t,src):
    """files with chants in them are taken into the text; files with words only are read as they are"""
    o='';i=0
    for m in re.finditer(r'\\input\{([^}]*)\}',t):
        p=m[1] if os.path.exists(R+m[1]) else m[1]+'.tex'; u=nocom(rd(p))
        if '\\gabcsnippet' in u:
            v='';z=0;u=settings(u)
            for q in re.finditer(r'\\gabcsnippet(?=\{)',u):
                e=group(u,q.end()); v+=u[z:q.start()]+'\\chant{%s}'%snippet(p,u[q.end()+1:e-1]); z=e
            u=v+u[z:]; u=re.sub(r'\n{3,}','\n\n',u.strip())
        else: u=m[0]
        o+=t[i:m.start()]+u; i=m.end()
    return o+t[i:]
HYM=re.compile(r'chants/hy--')
def heading(seg,ann,com):
    """mode and reference level with the heading over the chant, where nothing stands between; otherwise on a line of their own"""
    ann='' if ann is None or ann.strip() in('','~') else ann.strip(); com=(com or '').strip()
    if not ann and not com: return seg
    ks=[m for m in re.finditer(r'\\subsubsection(?=\{)',seg)]
    if ks:
        k=ks[-1]; e=group(seg,k.end()); X=seg[k.end()+1:e-1]; rest=seg[e:]
        bare=re.sub(r'\\vspace\{[^}]*\}|\\(index\[[^\]]*\]|label)\{(?:[^{}]|\{[^{}]*\})*\}|\s','',rest)
        if not bare and '\\\\' not in X:
            m=re.fullmatch(r'\\lectio\{\}\{(.*)\}\{(.*?)\}',X)
            if m: X='\\lectio{%s}{%s}{%s}'%(SM(ann),m[1],m[2] or com)
            else: X='\\lectio{%s}{%s}{%s}'%(SM(ann),X,com)
            return seg[:k.end()]+'{'+X+'}'+rest
    return seg+'\\modernhead{%s}{%s}'%(ann,com)
SM=lambda a:'\\normalsize\\textnormal{%s}'%a if a else ''
def transform():
    t=BODY[BODY.index('\\tableofcontents'):]
    t=settings(expand(nocom(t),'main'))
    t=re.sub(r'\\enlargethispage\{(?!18pt)[^}]*\}|\\vspace\{-[^}]*\}','',t)
    o='';i=0
    for m in re.finditer(r'\\gregorioscore\{([^}]*)\}|\\chant\{([^}]*)\}|\\modernscore\{',t):
        seg=t[i:m.start()]; i=m.end()
        a=[];
        def cut(name,seg):
            out=None
            while True:
                q=re.search(re.escape(name)+r'(\[[^\]]*\])?(?=\{)',seg)
                if not q: return out,seg
                e=group(seg,q.end()); out=seg[q.end()+1:e-1]; seg=seg[:q.start()]+seg[e:]
        ann,seg=cut('\\greannotation',seg); com,seg=cut('\\grecommentary',seg)
        if m[0].startswith('\\modernscore'): o+=seg+m[0]; continue
        k=m[1] or m[2]
        if m[1]:
            SRC.setdefault(k,None)
            if SRC[k] is None: SRC[k]=gb(k)
        if HYM.match(k):
            if k.endswith('--doxologies'):       # printed with the verses
                seg=re.sub(r'\\newpage\s*$','',seg.rstrip()); o+=seg; continue
            o+=seg+'\\modernhymn{%s}'%k; use.append(('h',k,com,ann))
        else:
            o+=heading(seg,ann,com)+'\\chant{%s}'%k; use.append(('c',k,com,ann))
    return o+t[i:]
# ------------------------------------------------ keys: chants sung together stand in the same key
def keytable():
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: x=par[x]
        return x
    def u(a,b): par[f(a)]=f(b)
    ants=[]
    for kind,k,_,ann in use:
        if kind=='h': continue
        f(k)
        if '/' in k and k.startswith('psalms/'):
            for a in ants: u(a,k)
            seen=True; continue
        if 'nunc_dim' in k and '--dominican' not in k:
            u(last,k); last=k; continue
        if k.startswith('chants/an--') and ('antiphon-only' in k or '-adapted' in k or k.endswith('miserere_mihi--dominican')):
            if last.startswith('psalms/'): ants=[]
            ants.append(k)
        elif not k.startswith('chants/an--'): ants=[]
        if k.startswith('varia/'):
            la='latin' if 'latin' in k or 'marian' in k or 'dominic-' in k else 'english'; u(k,('reading ' if 'Short_Reading' in k else 'prayer ')+la)
        if k.startswith('chants/misc'): u(k,'litany')
        last=k
    for a,b in SAMEKEY:
        for x in [x for x in SRC if x==a]: u(a,b)
    G={}
    for x in par:
        if x in SRC: G.setdefault(f(x),[]).append(x)
    K={}
    for g in G.values():
        sh,fl,rg=C.choose([elements(x) for x in g])
        for pat,v in KEYS.items():
            if any(re.search(pat,x) for x in g): sh=v
        for x in g: K[x]=(sh,fl)
        a=M.SH and 0
        if '-v' in sys.argv: print('key',sh,'sig',C.Key(sh,fl).n,'range',rg[0]+sh,rg[1]+sh,'mean %.1f'%(rg[2]+sh),g[:9])
    return K
# ------------------------------------------------ the tones of the Nunc dimittis for the chart form
# letters as in the GABC file; R = recitation, o = only where there is a syllable more, i = intonation of the first verse
TONES={
 'english--nunc_dimitis--Mode3':('gi hi ji jR k jo j i jo j','jR h j i h h'),
 'nunc_dimittis3a':('gi hi ji jR k jo j i jo j','jR h j jo i h'),
 'nunc_dimittis8c':('gi hi jR k jo j','jR h j k jo j'),
 'nunc_dimittis8G':('gi hi jR k jo j','jR i j h go g'),
 'nunc_dimittis5':('di fi hR i ho h','hR i g go h fo f'),
 'nunc_dimittis4E':('hi gi hi hR g h i ho h','hR g h i h go g f e'),
 'nunc_dimittis7a':('hi hi ii iR k jo j i jo j','iR j io i h ho g f')}
def tone(k):
    b=os.path.basename(k)
    if b not in TONES: return None
    _,do=clef(re.sub(r'(?m)(?<!\\)%.*$','',SRC[k]).lstrip('\ufeff \n'))
    return [[(ord(x[0])-97-do,x[1:] or '1') for x in h.split()] for h in TONES[b]]
# ------------------------------------------------ hymns
HT={}
def parse_hymn(f):
    b,do=clef(HT[f]); V=[];c=[];pre=''
    for x,n in M.keys.tokens(b,do):
        n=re.sub(r'[Zz]-?|\s','',n)
        if not n: pre+=x; continue
        c.append((pre+x,n)); pre=''
        if n.startswith('::'): V.append(c);c=[]
    return do,V
M.parse=parse_hymn
G0=M.groups
def groups(f):
    do,G,am,alts,last=G0(f); n=0;cur=''
    for g in G:       # 5a 6a, 5b 6b, 5c 6c
        for z,l in enumerate(g[0]):
            if l[-1].isalpha(): cur=l[-1]
            elif cur: g[0][z]=l+cur
    if f in DIVIDE:         # the verses for each season on a page of their own
        a,b,c=G[0]; n=DIVIDE[f]; G=[[a[:n],b[:n],c],[a[n:],b[n:],c]]
    return do,G,am,alts,last
M.groups=groups
def hymn_text(k):
    t=SRC[k]
    if k.endswith('--verses'): d=gb(k.replace('--verses','--doxologies')); t+='\n'+re.sub(r'^\s*\([cf]\d\)','',d)
    t=re.sub(r'(?m)(?<!\\)%.*$','',t).lstrip('\ufeff \n').replace("<sp>'ae</sp>",'ǽ').replace("'",'’')
    t=re.sub(r'\(([:;,]\d*)\)\s*',lambda m:'(%s)\n'%m[1],t)
    return re.sub(r'(<alt>[^<]*</alt>)(\d+\.\s*\S*?)(?=\()',r'\2\1',t)
def hymns(tail=17.5):
    o='';info=[]
    for kind,k,com,ann in use:
        if kind!='h' or k in HT: continue
        HT[k]=hymn_text(k); mel=com.strip(); 
        if mel not in M.KEY:          # a melody that the Hymnal does not have
            SRC_=C.read(HT[k]); sh,fl,_=C.choose([SRC_]); a=M.ACC[sh]; M.KEY[mel]=(sh,fl,a-(1 if fl else 0)); print('own key',mel,M.KEY[mel])
        room,force=HYMNPAGES.get(k,(None,None))
        if room is None: room=412 if re.search(r'sunday|ferial',k) else 478
        pg,alts,m,h=M.build(k,mel,room,520,tail,None,force or 1); g=M.MODES[m%10][1]; at='\\textsc{%s} (8.8.8.8), Mode~%s.'%(mel,ann.strip())
        info.append((k,len(pg),m,round(h)))
        t=''
        for pi,p in enumerate(pg):
            for b,sy in enumerate(p):
                pc=('\\G{%s}'%M.r1(g)).join(x[0] for x in sy)+('\\AT{\\attribution{%s}}'%at if pi==len(pg)-1 and b==len(p)-1 else '')
                al='\\ALT{%s}'%'; '.join(alts) if alts and any(re.search(r'\{\d[a-c]\}',x[0]) for x in sy) and '\\ALT' not in t else ''
                if b==0: t+=('\\newpage' if pi else '\\nopagebreak')+'\\BL{%s%s}'%(al,pc)
                else: t+='\\nopagebreak\\vskip %dpt\\BL{%s%s}'%(M.BLOCK(m),al,pc)
        o+='\\score{%s}{%s}\n'%(k,t)
    return o,info
# ------------------------------------------------ everything
def stack(sy,gap): return ('\\G{%s}'%M.r1(gap)).join(x[0] for x in sy)
def scores():
    K=keytable(); o='';done=set();stat={}
    for kind,k,_,_ in use:
        if kind=='h' or k in done: continue
        done.add(k); E=elements(k); key=C.Key(*K[k]); A,T=C.split_tone(E); GAP=GAPS.get(k,6.5)
        if '-latin-2010LH' in k and k.startswith('psalms/'): pass
        
        if k in TURN:            # a page turn at a good place
            z=next(i for i,e in enumerate(A) if e['k']=='n' and (e['pre'].plain()+e['tx'].plain()).startswith(TURN[k])); a,b=C.lines(A[:z],key),C.lines(A[z:],key,tone=T); ls=a+b; t=stack(a,GAP)+'\\newpage '+stack(b,GAP)
        else: ls=C.lines(A,key,tone=T); t=stack(ls,GAP)
        o+='\\score{%s}{%s}\n'%(k,t); stat[k]=(len(ls),round(sum(x[1]+x[2] for x in ls)+GAP*(len(ls)-1)))
        tp=tone(k)
        if tp:
            c=C.chart(E,tp,key); o+='\\score{%s@chart}{%s}\n'%(k,stack(c,9)); stat[k+'@chart']=(2,round(sum(x[1]+x[2] for x in c)+9))
    return o,stat
MAC=open(R+'Hymnal-Divine-Office-2027--Modern-Notation.tex',encoding='utf-8').read(); MAC=MAC[MAC.index('%%%%%%%%%% Modern notation'):MAC.index('\\begin{document}')]
MAC=re.sub(r'(?m)^\\newcommand\{\\(HN|HC|HU|FACING)\}.*\n(?:  .*\n)?','',MAC).replace('\\renewcommand{\\bottomtitlespace}{.07\\textheight}\n','')
MAC=MAC.replace('\\newcommand{\\ALT}[1]{\\hbox','\\newcommand{\\ALT}[1]{\\vskip3pt\\hbox')
MAC=MAC.replace('\\makeatother\n',r'''\newsavebox{\recitingnote}\AtBeginDocument{\savebox{\recitingnote}{\MG{noteheads.sM1}}}
\newcommand{\B}[2]{\T{#1}{#2}{\copy\recitingnote}}                             % reciting note
\newcommand{\OP}[2]{\T{#1}{#2}{\hbox to 0pt{\hss\lower3.1pt\hbox{(\kern8pt)}\hss}}} % note used only where there is a syllable more
\newcommand{\PA}[2]{\T{#1}{#2}{\pdfextension literal{q 0.9 w 1 J -0.9 0 m 1.5 3.6 l S Q}}} % accent
\newcommand{\attribution}[1]{{\edef\attrindent{\the\parindent}\raggedright\setlength{\leftskip}{\attrindent}\interlinepenalty=10000\relax #1\par}}
%% scores: \chant{file}, \modernhymn{file}; the notes are in Compline-book--Modern-Notation--scores.tex
\newcommand{\score}[2]{\expandafter\gdef\csname score@#1\endcsname{#2}}
\newcommand{\showscore}[1]{\par\nopagebreak{\parindent=17pt\relax\@ifundefined{score@#1}{\errmessage{No score #1}}{\csname score@#1\endcsname}}\par}
\newif\ifchartcanticles          % the Nunc dimittis note by note, as in the chant
\ifdefined\canticlesinchartform\chartcanticlestrue\fi
\newcommand{\chant}[1]{\ifchartcanticles\@ifundefined{score@#1@chart}{\showscore{#1}}{\showscore{#1@chart}}\else\showscore{#1}\fi}
\newcommand{\modernhymn}[1]{\showscore{#1}}
\newcommand{\modernhead}[2]{\par\nopagebreak\vskip2pt\noindent\hbox to \textwidth{#1\hfil#2}\par\nopagebreak\vskip1pt }  % mode and reference
\makeatother
''')
def keep(body,st):
    """a festal canticle is not divided between two pages where it can stand whole on the next"""
    o='';i=0
    for m in re.finditer(r'\\subsubsection\{Canticum Evangelicum\} *\\paragraph',body):
        k=re.search(r'\\chant\{([^}]*)\}',body[m.end():])[1]
        a=re.findall(r'\\chant\{([^}]*)\}',body[:m.start()])[-1]
        o+=body[i:m.start()]+'\\ifchartcanticles\\NEED{%d}\\else\\NEED{%d}\\fi '%(600 if a in FACING else st[k+'@chart'][1]+58,st[k][1]+58); i=m.start()
    return o+body[i:]
def write():
    body=transform(); H,hi=hymns(); S,st=scores(); body=keep(body,st)
    for a,b,*n in LAYOUT:
        c=body.count(a); assert c==(n[0] if n else 1),('layout',a,c); body=body.replace(a,b)
    pre=PRE.replace('\\hypersetup{pdftitle={Compline O.P. 2027}}','\\hypersetup{pdftitle={Compline O.P. 2027: Modern Notation}}')
    front=BODY[:BODY.index('\\tableofcontents')]; front=settings(front)
    front=re.sub(r'%% Gregorio 6\.2: keep the season.*\n','',front)
    z='\\textsc{Order of Preachers}\n'; assert front.count(z)==1
    front=front.replace(z,'\\textsc{Order of Preachers}\\\\ \\vspace{12pt} \\large \\textsc{in Modern Notation}\n').replace('\\vspace*{70pt}','\\vspace*{44pt}')
    # indices of their own, so that the three books do not overwrite each other's
    pre=re.sub(r'\\makeindex\[name=(\w+),',r'\\makeindex[name=\1\\indexset,',pre); body=re.sub(r'\\(index|printindex)\[(\w+)\]',r'\\\1[\2\\indexset]',body)
    pre=pre.replace('\\usepackage[nonewpage]{imakeidx}','\\usepackage[nonewpage]{imakeidx}\n\\ifdefined\\canticlesinchartform\\newcommand{\\indexset}{--modern-chart}\\else\\newcommand{\\indexset}{--modern}\\fi')
    open(NAME+'.tex','w',encoding='utf-8').write('% Compline O.P. 2027 in modern notation, made from Compline-book.tex by modern-notation-builder/build_compline.py.\n% Corrections belong in Compline-book.tex and the GABC files; this file is written anew each time.\n'+pre+'\n'+MAC+'\\input{%s--scores}\n\\begin{document}'%NAME+front+body)
    open(NAME+'--scores.tex','w',encoding='utf-8').write('% Notes of the modern-notation Compline book; made by modern-notation-builder/build_compline.py\n\\makeatletter\n'+H+S+'\\makeatother\n')
    open(NAME+'--chart-canticles.tex','w',encoding='utf-8').write('%% The same book with the Nunc dimittis in chart form (verses stacked under one melody)\n\\def\\canticlesinchartform{}\n\\input{%s}\n'%NAME)
    json.dump(dict(hymns=hi,scores=st),open('stat.json','w'),indent=0)
    return hi,st
if __name__=='__main__':
    hi,st=write(); print(*hi,sep='\n'); print(*st.items(),sep='\n')
