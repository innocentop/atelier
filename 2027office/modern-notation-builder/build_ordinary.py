#!/usr/bin/env python3
"""The Ordinary of the Common Tones book in modern notation.

    python3 build_ordinary.py

Reads   ../Common-Tones-book.tex (the chapter “Ordinary”) and its GABC files
Writes  ../varia/ordinary--modern_notation.tex      headings and notes
        ../varia/ordinary--modern_notation--macros.tex        drawing commands (loaded in the preamble of the book)
        (the previous versions are copied to ../varia/backup/ first)
Corrections belong in the GABC files and in the chapter “Ordinary”; then run this again and typeset the book.
The engraving is that of the modern-notation Compline book (compline_engrave.py); here are only the additions
for the outlines of the tones: names above the staff, and notes between two lines.
"""
import os,re,sys,time,shutil
HERE=os.path.dirname(os.path.abspath(__file__)); BOOK=os.path.dirname(HERE); sys.path.insert(0,HERE)
import modern as M, compline_engrave as C
SP,NH,W,r1=M.SP,M.NH,M.W,M.r1
rd=lambda p:open(os.path.join(BOOK,p),encoding='utf-8-sig').read()
GAP=6.5                                  # space between the lines of a chant
# ---------------------------------------------------------------- layout, where it differs from the chant pages
TOGETHER=[('o_lord','o_god'),('short_responsory','short_responsory_advent','short_responsory_lent'),('our_father--roman_missal','pater_noster'),('oration--solemn-hybrid','final_blessing_roman_missal--solemn'),('oration--simple-dominican','let_us_bless--icel')]   # in one key
KEYS={'o_lord':2,'o_god':2,'short_reading-formula':2,'short_responsory':2,'intercessions-formula':2,'versicle_response':2}   # part of a file name -> transposition (0 C, -5 down a fourth, 2 up a step ...); these recite on G
BREAK={'o_god':('tance.','me.')}          # part of a file name -> a new line after these syllables
LAYOUT=[]                                # (text, replacement)
exec(open(os.path.join(HERE,'ordinary_layout.py'),encoding='utf-8').read()) if os.path.exists(os.path.join(HERE,'ordinary_layout.py')) else None
# ---------------------------------------------------------------- reading
def note(t,do):
    x=C.syl_notes(re.sub(r'R','',t),do)[0][0]; x['lin']='R' in t; return x
def read(body):
    """[(outline?, elements)]: text with notes is read by the Compline engraver, an outline of a tone (notes without words) here"""
    body=re.sub(r'(?m)(?<!\\)%.*$','',body).lstrip('\ufeff \n'); m=re.match(r'\s*\([cf]b?\d\)',body); clef=m[0].strip(); body=body[m.end():]; _,do=M.clef(clef)
    S=[]                                 # [kind, gabc or elements]
    for m in re.finditer(r'((?:<v>.*?</v>|<[^>]*>|[^()<])*)\(([^)]*)\)',body):
        raw,n=m[1],m[2].strip(); alt=re.search(r'<alt>(.*?)</alt>',raw); words=re.sub(r'<alt>.*?</alt>|\s','',raw)
        isnote=bool(re.search(r'[a-nA-N]',re.sub(r'[zZ].*','',n)))
        if isnote and not words:
            if not S or S[-1][0]!='tone': S.append(['tone',[]])
            for q in n.split():
                if q[0] in ':;,': S[-1][1].append(dict(k='b',bar=q,tx=C.Txt([]))); continue
                S[-1][1].append(dict(k='n',ns=[note(q,do)],new=True,cont=False,pre=C.Txt([]),tx=C.Txt([]),tr=C.Txt([]),tone=True,alt=alt[1] if alt else None)); alt=None
        elif S and S[-1][0]=='tone' and not words and n[:1] in ':;,': S[-1][1].append(dict(k='b',bar=n,tx=C.Txt([])))
        elif re.fullmatch(r'[zZ].*',n) and S and S[-1][0]=='tone': continue
        else:
            if not S or S[-1][0]!='text': S.append(['text',''])
            S[-1][1]+=m[0]
    out=[]
    for k,x in S:
        if k=='text': out.append((False,C.read(clef+x)))
        elif out and not out[-1][0]: out[-1]=(True,out[-1][1]+x)      # “Let us pray” before the outline, on the same line
        else: out.append((True,x))
    return out
# ---------------------------------------------------------------- additions to the engraving
prep0,draw0=C.prepare,C.draw
LAB=9.5; lw=lambda t:C.wid(t,'i')*LAB/C.FS
def prepare(L,key):
    I=prep0(L,key)
    for e in I:
        if e['k']=='n' and e['ns'][0].get('lin'): e['l']+=1.8; e['r']+=1.8
    e=I[0]
    if e['k']=='n' and (e['pre'] or e['tx']): e['l']=max(e['l'],(14 if e['pre'] else 11.5)-e['tl']-C.x0(key)-3)      # the first word stands clear of the clef
    A=[i for i,e in enumerate(I) if e.get('alt')]                      # the names must not touch
    for a,b in zip(A,A[1:]):
        X,G,end=C.measure(I,key); d=lw(I[a]['alt'])+7-((X[b]-NH/2)-(X[a]-NH/2))
        if d>0: I[b]['l']+=d
    return I
def draw(I,X,key,width,low_words=True):
    t,ht,dp=draw0(I,X,key,width,low_words); add=''
    for i,e in enumerate(I):
        if e['k']!='n': continue
        if e['ns'][0].get('lin'):
            y=e['pp'][0]['p']*SP/2
            for x in(X[i]-NH/2-2.0,X[i]+NH/2+1.5): add+=M.rule(x,y-.62*SP,.5,1.24*SP)
        if e.get('alt'):
            y=max(4*SP+6,max(f['pp'][0]['p'] for f in I if f['k']=='n')*SP/2+7); ht=max(ht,y+8)
            add+='\\L{%s}{%s}{%s}'%(r1(X[i]-(C.BR if e['pp'][0]['rec'] else NH)/2),r1(y),e['alt'])
    q=re.match(r'\\Y\{[^}]*\}\{[^}]*\}\{12\}\{',t); return '\\Y{%s}{%s}{12}{%s'%(r1(ht),r1(dp),t[q.end():-1]+add+'}'),ht,dp
C.prepare,C.draw=prepare,draw
def outline(E,key):
    I=prepare(E,key); X,G,end=C.measure(I,key); w=min(W,end+4.5*len(I)); w=max([W if w>.94*W else w]+[X[i]-NH/2+lw(e['alt'])+4 for i,e in enumerate(I) if e.get('alt')]); Y,_=C.justify(I,X,G,end,w); return draw(I,Y,key,w)
def cut(E,at):
    """divide after the elements for which at() holds"""
    o=[[]]
    for e in E:
        o[-1].append(e)
        if at(e): o.append([])
    return [x for x in o if any(e['k']=='n' for e in x)]
def fits(E,key):
    I=prepare(E,key); X,G,end=C.measure(I,key); return end+4.5*len(I)<=W
def score(S,key,brk=()):
    ls=[]
    for tone,E in S:
        if tone:
            E=[e for e in E if e['k']!='z']; P=[E] if fits(E,key) or all(e['k']!='n' or e['tone'] is False for e in E) else cut(E,lambda e:e['k']=='b' and e['bar'][:2]=='::')
            if len(P)>2: P=[P[0],sum(P[1:],[])]          # a long outline stands on two lines: petitions, responses
            ls+=[outline(p,key) for p in P]
        else:
            o=[]
            for e in E:                                      # the line ends after the bar that follows the syllable
                o.append(e)
                if e['k']=='b' and len(o)>1 and o[-2]['k']=='n' and o[-2]['tx'].plain() in brk: o.append(dict(k='z'))
            E=o
            for p in cut(E,lambda e:e['k']=='z'): ls+=C.lines([e for e in p if e['k']!='z'],key)
    return ls
def thekey(sh,fl,E):
    """up a step: one sharp in the signature where the second (C sharp) is not sung"""
    k=C.Key(sh,fl)
    if k.n==2 and not any(k.note(x['st'],x['fl'])[1]==0 for e in E if e['k']=='n' for x in e['ns']): k.n=1; k.sig={M.SHARPS[0]:1}
    return k
# ---------------------------------------------------------------- comparison with the GABC file, read a second time in another way
DEG=[0,2,4,5,7,9,11]
def norm(x):
    x=re.sub(r'\\(textit|Rbar|Vbar|GreStar|grecross)|<[^>]*>','',x); return re.sub(r'[^a-zæœáéíóúýǽëïœ́]','',x.lower())
def gabc(b):
    b=re.sub(r'(?m)(?<!\\)%.*$','',b); al=re.findall(r'<alt>(.*?)</alt>',b); b=re.sub(r'<sp>[RV]/</sp>|<v>\\(grecross|relax\{\})</v>|<alt>.*?</alt>','',b); do=None;N=[];X=''
    for x,n in re.findall(r'((?:<[^>]*>|[^()<])*)\(([^)]*)\)',b):
        X+=norm(x); m=re.fullmatch(r'\s*([cf])b?(\d)\s*',n)
        if m: do=2*int(m[2])+1+(4 if m[1]=='f' else 0); continue
        for c,s in re.findall(r'([a-nA-N])(r?R?)',re.sub(r'[;,:]\d|[zZ]','',n)): d='abcdefghijklmn'.index(c.lower())-do; N.append((72+12*(d//7)+DEG[d%7],s))
    return N,X,al
def engraved(t):
    N=[];X='';al=[]
    for sy in t.split('\\Y{')[1:]:
        g=re.findall(r'\\(N|H|B|A|R|T|L)\{([^{}]*)\}\{([^{}]*)\}(?:\{((?:[^{}]|\{[^{}]*\})*)\})?(?:\{([^{}]*)\})?',sy[sy.index('}{')+2:]); sig={};nk=0; acc=[(float(a),float(b),c) for k,a,b,c,_ in g if k=='A']
        for a,b,c in acc:
            if abs(a-(3.6*SP+nk*1.02*SP))<.11: sig[round(b/(SP/2))%7]=1 if 'sharp' in c else -1; nk+=1
        assert nk==len(acc),'accidental within the chant: not expected in the Ordinary'
        side=[float(a) for k,a,b,c,d in g if k=='R' and d=='%.2f'%(1.24*SP)]
        for a,b,k in sorted((float(a),float(b),k) for k,a,b,_,_ in g if k in 'NHB'):
            p=round(b/(SP/2)); q=p-5; N.append((72+12*(q//7)+DEG[q%7]+sig.get(p%7,0),'r' if k=='B' else 'R' if any(abs(x-(a-2))<.3 for x in side) else ''))
        X+=''.join(norm(c) for a,b,c in sorted((float(a),float(b),c) for k,a,b,c,_ in g if k=='T')); al+=[c for a,c in sorted((float(a),c) for k,a,b,c,_ in g if k=='L')]
    return N,X,al
def check(name,body,t):
    a,x,p=gabc(body); b,y,q=engraved(t); d={v[0]-u[0] for u,v in zip(a,b)}
    if len(a)!=len(b) or len(d)!=1 or [u[1] for u in a]!=[v[1] for v in b] or x!=y or p!=q: raise SystemExit('DIFFERENT from the GABC file: %s\n%s\n%s\n%s\n%s'%(name,a,b,x,y))
    return len(a)
# ---------------------------------------------------------------- the chapter
def group(t,i):
    d=0
    for k in range(i,len(t)):
        d+=(t[k]=='{')-(t[k]=='}')
        if not d: return k+1
def drop(t,name,n):
    while True:
        m=re.search(re.escape(name)+r'(?![A-Za-z@])',t)
        if not m: return t
        i=m.end()
        for _ in range(n): i=group(t,t.index('{',i))
        t=t[:m.start()]+t[i:]
def chapter():
    t=rd('Common-Tones-book.tex'); a=t.index('\\sectionpage{\\chapter{Ordinary}}'); a=t.index('\n',a)+1; b=t.index('\\sectionpage{',a); return t[a:b]
def main():
    t=chapter(); files=re.findall(r'\\gregorioscore\{([^}]*)\}',t); body={f:rd(f+'.gabc').split('%%\n',1)[1] for f in files}; S={f:read(body[f]) for f in files}
    K={}
    for f in files:
        k=re.sub(r'^chants/(english--)?ordinary--','',f); g=next((x for x in TOGETHER if any(k==y or k.startswith(y+'--') and y=='pater_noster' for y in x)),(k,)); G=[h for h in files if any(re.sub(r'^chants/(english--)?ordinary--','',h).startswith(y) for y in g)]
        sh,fl,rg=C.choose([sum((e for _,e in S[h]),[]) for h in G])
        for p,v in KEYS.items():
            if p in f: sh=v
        K[f]=(sh,fl); print('%-58s %+d  %d–%d  %s'%(f,sh,rg[0]+sh,rg[1]+sh,'%d signs'%thekey(sh,fl,sum((e for _,e in S[f]),[])).n))
    n=0
    for f in files:
        ls=score(S[f],thekey(*K[f],sum((e for _,e in S[f]),[])),next((v for p,v in BREAK.items() if p in f),())); q=('\\G{%s}'%r1(GAP)).join(x[0] for x in ls); n+=check(f,body[f],q)
        t=t.replace('\\gregorioscore{%s}'%f,'\\ordinaryscore{%% %s\n%s}'%(f,q))
    for x,k in(('\\grecommentary',0),('\\gresetinitiallines',1),('\\grechangestyle',2),('\\grechangedim',3),('\\gresetlyriccentering',1),('\\psalmchantspacing',0),('\\commonchantspacing',0),('\\prayerchantspacing',0)):
        if x=='\\grecommentary': t=re.sub(r'\\grecommentary\[[^\]]*\]\{\}','',t); assert '\\grecommentary' not in t; continue
        t=drop(t,x,k)
    t=re.sub(r'\\vspace\{-12pt\}','',t); t=re.sub(r'\\label\{((?:[^{}]|\{[^{}]*\})*)\}',r'\\label{\1 (Modern Notation)}',t); t=re.sub(r'\\index\[(\w+)\]\{([^{}]*)\}',r'\\index[\1]{\2 (Modern Notation)}',t)
    t='\n'.join(re.sub(r' {2,}',' ',l).strip() for l in t.split('\n') if l.strip())+'\n'
    for a,b in LAYOUT: assert t.count(a)==1,('layout',a,t.count(a)); t=t.replace(a,b)
    out={'varia/ordinary--modern_notation.tex':'%% The Ordinary in modern notation, made from Common-Tones-book.tex and the GABC files by modern-notation-builder/build_ordinary.py.\n%% Corrections belong there; this file is written anew each time.\n'+t,'varia/ordinary--modern_notation--macros.tex':macros()}
    stamp=time.strftime('%Y-%m-%d-%H%M%S')
    for p,x in out.items():
        q=os.path.join(BOOK,p)
        if os.path.exists(q):
            if open(q,encoding='utf-8').read()==x: continue
            os.makedirs(os.path.join(BOOK,'varia/backup'),exist_ok=True); z,y=os.path.splitext(os.path.basename(p)); shutil.copyfile(q,os.path.join(BOOK,'varia/backup','%s.%s%s'%(z,stamp,y)))
        open(q,'w',encoding='utf-8').write(x)
    print('%d chants, %d notes: all agree with the GABC files'%(len(files),n))
def macros():
    """the drawing commands of the Hymnal and the Compline book, with names of their own, active only inside a score"""
    s=rd('Compline-book--Modern-Notation.tex'); clef=re.search(r'\\newcommand\{\\gclef\}\{(.*)\}\n',s)[1]
    return MACROS.replace('GCLEF',clef)
MACROS=r'''% Modern notation: drawing commands for the scores made by modern-notation-builder/build_ordinary.py
% (the same drawing as in the modern-notation Hymnal and Compline book; needs the font of the TeX package lilyglyphs)
% The short names \N, \H, \S ... are defined only inside \ordinaryscore, so that they do not touch the rest of the book.
\newfontfamily\modernmusic{emmentaler-20.otf}
\makeatletter
\directlua{function modernglyph(n) tex.sprint("\string\\char"..luaotfload.aux.slot_of_name(font.current(),n).."\string\\relax") end}
\newcommand{\mn@T}[3]{\rlap{\hskip#1pt\raise#2pt\hbox{#3}}}                      % text at x, y
\newcommand{\mn@G}[1]{{\fontsize{18.8}{18.8}\modernmusic\directlua{modernglyph("#1")}}}
\newcommand{\mn@A}[3]{\mn@T{#1}{#2}{\mn@G{#3}}}                                  % sharp, flat
\newsavebox{\mn@black}\newsavebox{\mn@hollow}\newsavebox{\mn@recite}
\AtBeginDocument{\savebox{\mn@black}{\mn@G{noteheads.s2}}\savebox{\mn@hollow}{\mn@G{noteheads.s1}}\savebox{\mn@recite}{\mn@G{noteheads.sM1}}}
\newcommand{\mn@N}[2]{\mn@T{#1}{#2}{\copy\mn@black}}                             % note
\newcommand{\mn@H}[2]{\mn@T{#1}{#2}{\copy\mn@hollow}}                            % lengthened note
\newcommand{\mn@B}[2]{\mn@T{#1}{#2}{\copy\mn@recite}}                            % reciting note
\newcommand{\mn@R}[4]{\mn@T{#1}{#2}{\vrule width #3pt height #4pt depth 0pt}}    % line
\newcommand{\mn@L}[3]{\mn@T{#1}{#2}{\fontsize{9.5}{10}\selectfont\textit{#3}}}   % name of a part of a tone, above the staff
\newcommand{\mn@S}[3]{\mn@T{#1}{#2}{\pdfextension literal{q 0.22 w 1 j \mn@slur#3 }}}
\def\mn@slur#1 #2 #3 #4 #5 #6 #7 #8 #9 {0 0 m #1 #2 #3 #4 #5 #6 c #7 #8 #9 \mn@slurend}
\def\mn@slurend#1 {#1 0 0 c b Q}
\newcommand{\mn@clef}{GCLEF}
\newcommand{\mn@K}[1]{\mn@R{0}{-.2}{#1}{.4}\mn@R{0}{4.5}{#1}{.4}\mn@R{0}{9.2}{#1}{.4}\mn@R{0}{13.9}{#1}{.4}\mn@R{0}{18.6}{#1}{.4}\mn@T{1.9}{4.7}{\mn@clef}}   % staff
\newcommand{\mn@Y}[4]{\par\nointerlineskip\noindent\hbox to 324pt{\vrule width 0pt height #1pt depth #2pt\relax\fontsize{10.5}{#3}\selectfont#4\hss}\par}   % one line of music
\newcommand{\mn@gap}[1]{\nointerlineskip\penalty0\vskip#1pt }
\newcommand{\ordinaryscore}[1]{\par\nopagebreak\begingroup\let\T\mn@T\let\A\mn@A\let\N\mn@N\let\H\mn@H\let\B\mn@B\let\R\mn@R\let\L\mn@L\let\S\mn@S\let\K\mn@K\let\Y\mn@Y\let\G\mn@gap#1\par\endgroup}
\makeatother
'''
if __name__=='__main__': main()
