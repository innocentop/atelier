import functools
"""Organ accompaniments for the melodies of the Hymnal: two staves with one verse between them."""
import json,re,math,os,sys,itertools
A=json.load(open(sys.argv[1],encoding='utf-8')); FD=json.load(open(os.path.expanduser('~/mnt/2027office/modern-notation-builder/fontdata.json'),encoding='utf-8'))
WORDS=False     # the printed accompaniments carry no words; the website's do
FS=11; W=504.0; SP=4.7; NH=6.2; G1=.62*SP
tw=lambda t:sum(FD['widths'].get(c,FD['space']) for c in t)/FD['em']*FS
r1=lambda v:('%.1f'%v).rstrip('0').rstrip('.') if abs(v)>=.05 else '0'
SHARP,FLAT=[3,0,4,1],[6,2,5,1]; SPOS,FPOS=[8,5,9,6],[4,7,3,6]
STEPS={0:0,2:1,5:3,-5:-3,-2:-1,-3:-2,3:2}; ACC={0:0,2:2,5:-1,-5:1,-2:-2,-3:3,3:-3}
AN={-1:'accidentals.flat',0:'accidentals.natural',1:'accidentals.sharp'}
def esc(t): return t.replace('&','\\&').replace('%','\\%').replace('#','\\#')
class Key:
    def __init__(k,sh,n):
        a=ACC[sh]; k.d=STEPS[sh]; k.n=n; k.maj={x:1 for x in SHARP[:a]} if a>0 else {x:-1 for x in FLAT[:-a]} if a<0 else {}
        k.sig={x:1 for x in SHARP[:n]} if n>0 else {x:-1 for x in FLAT[:-n]} if n<0 else {}
    def __call__(k,s,f): p=s+k.d; return p+5,p%7,k.maj.get(p%7,0)-(1 if f else 0)     # position above the lowest treble line
def slur(xs,ds,signs):
    side=-1 if max(ds)>=11 else 1; ys=[d*SP/2 for d in ds]; g=G1+1.45; xa,xb=xs[0],xs[-1]; ya,yb=ys[0]+side*g,ys[-1]+side*g; L=min(2.0,.45*abs(ya-yb))
    if side*(ya-yb)<0: ya+=side*L
    else: yb+=side*L
    Ln=math.hypot(xb-xa,yb-ya); h=max(2.9,min(4.4,.29*Ln))
    for x,y in zip(xs[1:-1],ys[1:-1]):
        t=(x-xa)/(xb-xa); c=ya+(yb-ya)*t; h=max(h,side*(y+side*(g+.2)-c)/.75)
    for x,y in signs:
        t=(x-xa)/(xb-xa); c=ya+(yb-ya)*t; h=max(h,(y+2-c)/max(.3,3*t*(1-t)))
    ux,uy=(xb-xa)/Ln,(yb-ya)/Ln; nx,ny=(-uy,ux) if side>0 else (uy,-ux); ct=lambda t,hh:(ux*Ln*t+nx*hh,uy*Ln*t+ny*hh)
    return arc(xa,ya,[*ct(.22,h),*ct(.78,h),xb-xa,yb-ya,*ct(.76,h-.95),*ct(.24,h-.95)]),max(ya,yb)+h
def arc(x,y,v): return '\\S{%s}{%s}{%s}'%(r1(x),r1(y),' '.join('%.1f'%q for q in v))
def held(xa,xb,y,up):     # a tie from one notehead to the next
    s=1 if up else -1; xa+=1.6; xb-=1.6; L=max(6,xb-xa); h=min(4.3,2.8+.02*L); k=min(.3*L,14)
    return arc(xa,y+s*3.3,[k,s*h,L-k,s*h,L,0,L-k,s*(h-1),k,s*(h-1)])
def rule(x,y,w,h): return '\\R{%s}{%.2f}{%.2f}{%.2f}'%(r1(x),y,w,h)
def system(ns,ids,org,syl,key,number=None,full=True,measure=False):
    """ids: the notes on this system"""
    n0=len(ids); X=[]; x=24+abs(key.n)*4.9+10; te=-99; tx=[]; st=dict(key.sig); marks=[]; heads=[]; nw=set()
    for tr in org:
        for e in tr: nw.add(e[0])
    prev=None; BX={}
    for j,i in enumerate(ids):
        s,f,k,q,d,bar,rr,ep,sep,nl=ns[i]; fresh=prev is None or ns[prev][2]!=k; raw=re.sub(r'^(\s*)\d+\.\s*',r'\1',syl[k]).rstrip('-') if WORDS and fresh and k<len(syl) else ''; w=raw.strip(); many=j+1<n0 and ns[ids[j+1]][2]==k; tl=NH/2+1 if many else tw(w)/2
        p,l,a=key(s,f); ac=None
        if st.get(l,0)!=a: ac=a; st[l]=a
        if j: x+=((19 if fresh else 13.5) if WORDS else (16.5 if fresh else 11.8))+(6 if ac is not None else 0)+(2 if any(e[0]==i for t in org[1:] for e in t) else 0)
        if w:
            need=te+(4 if raw[:1].isspace() else 7)+tl
            if x<need: x=need
            tx.append([j,tl,w,raw[:1].isspace()]); te=x-tl+tw(w)
        X.append(x); heads.append((p,ac)); prev=i
        sus=any(e[0]==i and e[1]>0 for t in org for e in t)
        if sus: x+=13+(6 if any(e[0]==i and e[1]>0 and key(e[2],e[3])[2]!=key.sig.get(key(e[2],e[3])[1],0) for t in org for e in t) else 0)
        if bar: x=max(x+13,te+4); BX[j]=x-X[-1]; marks.append((j,bar)); x+=5 if bar=='::' else 0; st=dict(key.sig)
    tot=x+3
    if measure: return tot
    if tot>W+.5: print('TOO WIDE',round(tot))
    gaps=[j for j in range(1,n0) if ns[ids[j]][2]!=ns[ids[j-1]][2]]; ex=(W-tot)/max(1,len(gaps)) if full else min(5,(W-tot)/max(1,len(gaps)))
    add=0; Xs=[]
    for j in range(n0):
        if j in gaps: add+=ex
        Xs.append(X[j]+add)
    X=Xs; width=W if full else tot+add
    # the held voices on this system
    # a held note is written again, and tied, whenever another voice moves, after a bar, and on a new line
    a0,b0=ids[0],ids[-1]; V=[]; hold=[]; again={e[0] for tr in org for e in tr if not e[1]}|{i for i in ids if i and ns[i-1][5] in(';',':','::')}|{a0}
    for v,tr in enumerate(org):
        for z,e in enumerate(tr):
            nx=tr[z+1] if z+1<len(tr) else None; e1=(nx[0]+(1 if nx[1] else 0)) if nx else len(ns)     # sounding on every note before e1
            if e1<=a0 or e[0]>b0 or e[2] is None: continue     # None: the voice rests
            p,l,a=key(e[2],e[3]); ch=[]
            for i in ids:
                if i!=e[0] and not(e[0]<i<e1 and i in again): continue
                c=i!=e[0]; j=ids.index(i); q=dict(v=v,j=j,x=X[j]+(0 if c or not e[1] else 13+(6 if a!=key.sig.get(l,0) else 0)),p=p,l=l,a=a,c=c,b=(e[4] if len(e)>4 else 0) and not c,i=i,off=0 if c else e[1]); V.append(q); ch.append(q)
            if ch: hold.append((ch,e[0]<a0,e1>b0+1))
    low=min([h[0] for h in heads]+[q['p'] for q in V if q['v']==0]); ty=min(-8,low*SP/2-6)-9.5
    # the bass staff counts from its own lowest line: G2 lies twelve steps under the lowest line of the treble
    hb=max([q['p']+12 for q in V if q['v']]+[8]); by=ty-(9 if WORDS else 5)-max(4*SP,hb*SP/2+4); yb=lambda p:by+(p+12)*SP/2; y1=lambda p:p*SP/2
    o='\\K{%s}'%r1(width); top=4*SP+3
    for i in range(5): o+=rule(0,by+i*SP-.2,width,.4)
    o+=rule(-.4,by-.2,.6,4*SP-by+.4)+'\\T{3}{%s}{\\MG{clefs.F}}'%r1(by+3*SP)
    for z in range(abs(key.n)):
        P=(SPOS if key.n>0 else FPOS)[z]; g=AN[1 if key.n>0 else -1]; o+='\\A{%s}{%s}{%s}'%(r1(19+z*4.9),r1(P*SP/2),g)+'\\A{%s}{%s}{%s}'%(r1(19+z*4.9),r1(by+(P-2)*SP/2),g)
    def led(x,p,yy,lo,hi,off):
        r=''
        for q in range(-2,p+off-1,-2): r+=rule(x-NH/2-1.6,yy(q-off)-.3,NH+3.2,.6)
        for q in range(10,p+off+1,2): r+=rule(x-NH/2-1.6,yy(q-off)-.3,NH+3.2,.6)
        return r
    grp=[]
    def flush():
        nonlocal o,top
        if len(grp)>1:
            q,t=slur([X[j] for j in grp],[heads[j][0] for j in grp],[(X[j]-.75*SP-NH/2,heads[j][0]*SP/2+1.75*SP) for j in grp[1:] if heads[j][1] is not None]); o+=q; top=max(top,t)
        grp.clear()
    for j,i in enumerate(ids):
        if j and ns[ids[j-1]][2]!=ns[i][2]: flush()
        grp.append(j); p,ac=heads[j]; x=X[j]; o+=led(x,p,y1,0,8,0)
        if ac is not None: o+='\\A{%s}{%s}{%s}'%(r1(x-NH/2-(1.05 if ac<0 else 1.0 if ac==0 else 1.2)*SP),r1(y1(p)),AN[ac])
        o+='\\N{%s}{%s}'%(r1(x-NH/2),r1(y1(p))); top=max(top,y1(p)+4)
        if ns[i][7]: o+=rule(x-NH/2,y1(p)+SP,NH,.6)
    flush()
    # a new state of accidentals at every bar
    BI=[ids[j] for j,b in marks]; bl=lambda i:sum(1 for b in BI if b<i); S1={};S2={}
    mel={}  # accidentals already shown by the melody
    for q in sorted(V,key=lambda q:(q['i'],q['off'],q['v'])):
        x,p,v=q['x'],q['p'],q['v']; yy=yb if v else y1; j=q['j']
        if v==0 and abs(heads[j][0]-p)==1 and not q['off']: x-=NH+.6
        if v==0 and heads[j][0]==p and not q['off']: x+=NH-.4      # a unison with the melody: side by side
        if v==1:
            bs=[z for z in V if z['v']==2 and z['j']==j and z['off']==q['off'] and abs(z['p']-p)==1]
            if bs: x+=NH+.6
        S=(S2 if v else S1).setdefault(bl(q['i']),dict(key.sig)); need=S.get(q['l'],0)!=q['a']
        if q['c']: need=q['i']==a0 and q['a']!=key.sig.get(q['l'],0)
        if need or not q['c']: S[q['l']]=q['a']
        o+=led(x,p,yy,0,8,12 if v else 0)
        if need: o+='\\A{%s}{%s}{%s}'%(r1(x-NH/2-(1.05 if q['a']<0 else 1.0 if q['a']==0 else 1.2)*SP),r1(yy(p)),AN[q['a']])
        o+=('\\N' if q['b'] else '\\H')+'{%s}{%s}'%(r1(x-NH/2),r1(yy(p)))
        q['X']=x
    for ch,before,after in hold:
        v=ch[0]['v']; y=(yb if v else y1)(ch[0]['p']); xs=[q['X'] for q in ch]
        if before: o+=held(xs[0]-14,xs[0],y,v==1)
        for xa,xb in zip(xs,xs[1:]): o+=held(xa,xb,y,v==1)
        if after: o+=held(xs[-1],width+3,y,v==1)
    for j,bar in marks:
        i=ids[j]; x=X[j]+BX[j]
        if j==n0-1: x=width-.6
        if bar==',': o+=rule(x,3.5*SP,.6,SP)
        elif bar==';': o+=rule(x,SP,.5,2*SP)+rule(x,by+SP,.5,2*SP)
        else: o+=rule(x,by,.5,4*SP-by)+(rule(x-2.4,by,.5,4*SP-by) if bar=='::' else '')
    pe=None
    for j,tl,w,sp in tx:
        xx=X[j]-tl
        if not sp and pe is not None: o+='\\T{%s}{%s}{-}'%(r1((pe+xx-tw('-'))/2),r1(ty))
        o+='\\T{%s}{%s}{%s}'%(r1(xx),r1(ty),esc(w)); pe=xx+tw(w)
    last=ids[-1]
    if WORDS and last+1<len(ns) and ns[last+1][2]<len(syl) and ns[last+1][2]!=ns[last][2] and not syl[ns[last+1][2]][:1].isspace() and syl[ns[last][2]].strip(): o+='\\T{%s}{%s}{-}'%(r1(pe+1.2),r1(ty))
    lb=min([yb(q['p']) for q in V if q['v']]+[by])-7
    return '\\Y{%s}{%s}{12}{%s}'%(r1(top+2),r1(-lb),o),top+2-lb
def phrases(ns):
    o=[];c=[]
    for i,x in enumerate(ns):
        c.append(i)
        if x[9] or x[5]=='::': o.append(c); c=[]
    return o+([c] if c else [])
def lines2(m):
    # the same lines for both settings, with the same number of phrases in each where that can be done
    from plan import plan
    key=Key(m['sh'],m['key']); ns=m['mel']; ms=lambda ids:max(system(ns,ids,m['org'][w],m['syl'],key,measure=True) for w in(0,1)); P=[]
    def add(ph):
        if ms(ph)<=W: P.append(ph); return
        best=None
        for z in range(4,len(ph)-3):
            a=ph[z-1];b=ph[z]
            if ns[a][2]==ns[b][2]: continue
            c=abs(z-len(ph)/2)-(6 if ns[a][5] else 0)
            if best is None or c<best[0]: best=(c,z)
        add(ph[:best[1]]); add(ph[best[1]:])
    for ph in phrases(ns): add(ph)
    ms2=functools.lru_cache(None)(lambda a,b:ms(sum(P[a:b],[])))
    cc=plan([ns[p[-1]][5] for p in P],lambda a,b:ms2(a,b)<=W,lambda a,b:ms2(a,b)/W); L=[sum(P[a:b],[]) for a,b in zip(cc,cc[1:])]
    m['_cc']=[b-a for a,b in zip(cc,cc[1:])]
    return [(l,ms(l)>.5*W) for l in L]
def setting(m,w):
    if not WORDS: return [system(m['mel'],l,m['org'][w],m['syl'],Key(m['sh'],m['key']),full=f) for l,f in lines2(m)]
    key=Key(m['sh'],m['key']); ns=m['mel']; L=[]; cur=[]
    for ph in phrases(ns):
        if system(ns,ph,m['org'][w],m['syl'],key,measure=True)>W:     # a long phrase breaks at a bar or between words
            best=None
            for z in range(4,len(ph)-3):
                a=ph[z-1];b=ph[z]
                if ns[a][2]==ns[b][2]: continue
                c=abs(z-len(ph)/2)-(6 if ns[a][5] else 0)+(5 if ns[b][2]<len(m['syl']) and not m['syl'][ns[b][2]][:1].isspace() else 0)
                if best is None or c<best[0]: best=(c,z)
            parts=[ph[:best[1]],ph[best[1]:]]
        else: parts=[ph]
        for p in parts:
            if cur and system(ns,cur+p,m['org'][w],m['syl'],key,measure=True)<=W: cur=cur+p
            else:
                if cur: L.append(cur)
                cur=p
    L.append(cur); am=m['am']; out=[]
    aw=system(am,list(range(len(am))),m['oam'][w],m['asyl'],key,measure=True); lw=system(ns,L[-1],m['org'][w],m['syl'],key,measure=True)
    if not WORDS:     # in print one Amen serves both settings
        for l in L: t=system(ns,l,m['org'][w],m['syl'],key,measure=True); out.append(system(ns,l,m['org'][w],m['syl'],key,full=t>.5*W))
        return out
    if lw+aw-34<=W:   # the Amen on the last line
        n=len(ns); K=max(x[2] for x in ns)+1; sy=(m['syl']+['']*K)[:K]; ns2=ns+[[*x[:2],x[2]+K,*x[3:]] for x in am]; sy=sy+[' '+m['asyl'][0]]+m['asyl'][1:]
        og=[a+[[e[0]+n,*e[1:]] for e in b] for a,b in zip(m['org'][w],m['oam'][w])]
        for q,l in enumerate(L):
            ids=l+(list(range(n,n+len(am))) if q==len(L)-1 else []); t=system(ns2,ids,og,sy,key,measure=True); out.append(system(ns2,ids,og,sy,key,full=t>.5*W))
    else:
        for l in L: t=system(ns,l,m['org'][w],m['syl'],key,measure=True); out.append(system(ns,l,m['org'][w],m['syl'],key,full=t>.5*W))
        out.append(system(am,list(range(len(am))),m['oam'][w],[m['asyl'][0]]+m['asyl'][1:],key,full=False))
    return out
R=['','I','II','III','IV','V','VI','VII','VIII']; H=671.0; pages=[]; toc=[]; SC=[]
BOX=json.load(open(os.path.expanduser('~/mnt/2027office/backup/working/chref-box.json'))) if not WORDS else {}; CS=.78
for m in A:
    inc=esc(re.sub(r' \(Melody \w+\)','',m['title'])) if m['title'] else ''; h0=m['hy'][0] if m['hy'] else None
    sub=(('\\textit{%s}'%inc if m['lang']=='la' else inc)+(', no.~%d'%h0[0] if h0 else '')) if inc else ''
    # the heading on the left, the melody in chant notation on the right
    bx=BOX[m['name']]; CS=max(.5,min(272/bx[5],135/bx[6])); cw=bx[5]*CS; ch=bx[6]*CS; lw=504-cw-18; nm=m['name']; rag='\\raggedright\\hyphenpenalty=10000 '
    big=21; lines=lambda t,k:max(1,math.ceil(tw(re.sub(r'\\\\\w+|[{}~]',' ',t))*k/(lw*.93))) if t else 0
    hl=(big+2)+2+12+(15 if m.get('src') else 0)
    head='\\hbox to 504pt{\\vtop{\\vskip0pt\\hsize=%.1fpt\\parindent=0pt%s{\\fontsize{%d}{%d}\\selectfont\\textsc{%s}\\par}\\vskip3pt%s{\\small Mode~%s%s\\par}}\\hfil\\vtop{\\vskip0pt\\hbox{\\includegraphics[page=%d,trim=%.1fpt %.1fpt %.1fpt %.1fpt,clip,scale=%.4f]{chref.pdf}}}}\\vskip14pt '%(lw,rag,big,big+2,nm,'{Divine Office Hymnal, %s%s\\par}\\vskip2pt'%(m['src'],' (\\textit{Stabat mater})' if m['name']=='Melody 81' else '') if m.get('src') else '',R[m['mode']],', '+m['meter'] if m['meter'] else '',bx[0],bx[1]-1,bx[2]-1,bx[3]-1,bx[4]-1,CS)
    hd=max(hl,ch+2)+16
    hh=hd; pg=[]; g=None
    lab=['Based on the Divine Office Hymnal, melody~%s'%m['doh'] if m.get('doh') else 'In the style of the Divine Office Hymnal','Simpler']
    # both settings on one page: the staves shrink a little if they must
    for sc,gs in((1,(18,16,13,11,9,7)),(.94,(11,9,7)),(.88,(11,9,7)),(.82,(11,9,7,5.5)),(.76,(11,9,7,5.5)),(.72,(9,7,5.5)),(.68,(9,7,5.5,4))):
        W=504.0/sc; S=[[(t if sc==1 else '\\par\\nointerlineskip\\noindent\\scalebox{%.2f}{\\vbox{\\hsize=%.2fpt %s}}\\par '%(sc,W,t),h*sc) for t,h in setting(m,w)] for w in(0,1)]
        AM=[(t if sc==1 else '\\par\\nointerlineskip\\noindent\\scalebox{%.2f}{\\vbox{\\hsize=%.2fpt %s}}\\par '%(sc,W,t),h*sc) for t,h in [system(m['am'],list(range(len(m['am']))),m['oam'][0],m['asyl'],Key(m['sh'],m['key']),full=False)]]
        amen='\\vskip16pt {\\noindent\\textit{Amen}\\par}\\nobreak\\vskip5pt '+AM[0][0]; one=lambda g:hh+42+22+36+AM[0][1]+sum(x[1] for w in S for x in w)+g*(len(S[0])+len(S[1])-2)
        g=next((g for g in gs if one(g)<=694),None)
        if m['name'] in('Melody 73','Melody 77'): g=None   # two facing pages, larger notes; this also keeps 74 and 78 on facing pages
        if g: break
    if not g:
        # each setting on a page of its own
        wrap=lambda t:t if sc==1 else '\\par\\nointerlineskip\\noindent\\scalebox{%.2f}{\\vbox{\\hsize=%.2fpt %s}}\\par '%(sc,W,t)
        for sc in(1,.94,.88,.82,.76,.72):
            W=504.0/sc; S=[[(wrap(t),h*sc) for t,h in setting(m,w)] for w in(0,1)]; t,h=system(m['am'],list(range(len(m['am']))),m['oam'][0],m['asyl'],Key(m['sh'],m['key']),full=False)
            S[1].append(('\\vskip10pt{\\noindent\\textit{Amen}\\par}\\nobreak\\vskip5pt '+wrap(t),h*sc+32))
            if all(20+(hh if w==0 else 0)+sum(q[1] for q in S[w])+5*(len(S[w])-1)<=H for w in(0,1)): break
        print('two pages at',sc,end=' ')
    SC.append((m['name'],sc if g else 0)); print(m['name'].replace('Melody ',''),sc if g else 'pp',''.join(map(str,m['_cc'])),end=' | ')
    put=lambda w,L,g:('{\\noindent\\textit{%s}\\par}\\nobreak\\vskip5pt '%lab[w] if L[0]==0 else '')+('\\vskip%.1fpt '%g).join(S[w][q][0] for q in L)
    if g: pg=[head+put(0,range(len(S[0])),g)+'\\vskip22pt '+put(1,range(len(S[1])),g)+amen]
    else:
        for w in(0,1):      # over two pages or more, evenly divided
            n=len(S[w]); hs=[x[1] for x in S[w]]; top=20+(hh if w==0 else 0); need=lambda c,z,g:sum(hs[c:z])+g*(z-c-1)+(top if c==0 else 0)
            for k in range(1,9):
                best=None
                for cuts in itertools.combinations(range(1,n),k-1):
                    cc=[0,*cuts,n]; mx=max(need(cc[t],cc[t+1],5) for t in range(k))
                    if mx<=H and (best is None or mx<best[0]): best=(mx,cc)
                if best: break
            cc=best[1]
            for t in range(k):
                c,z=cc[t],cc[t+1]; g=min(16,5+(H-need(c,z,5))/max(1,z-c-1)); pg.append((head if w==0 and t==0 else '')+put(w,range(c,z),g))
    toc.append((m,len(pages)+1)); pages+=[(m['name'],p) for p in pg]
src=open(os.path.expanduser('~/gen/mock/mnt_.tex'),encoding='utf-8').read(); i=src.index('%%%%%%%%%% Modern notation'); mac=src[i:src.index('\\begin{document}',i)]
pre='''\\documentclass[11pt]{article}
\\usepackage[letterpaper,left=54pt,right=54pt,top=40pt,bottom=46pt,headheight=0pt,headsep=0pt,footskip=26pt]{geometry}
\\usepackage{graphicx}\\usepackage{luaotfload}\\usepackage{fontspec}
\\setmainfont[Ligatures=TeX,BoldFont=MinionPro-Bold,ItalicFont=MinionPro-It,BoldItalicFont=MinionPro-BoldIt]{MinionPro-Regular-Modified.otf}
\\usepackage[hidelinks]{hyperref}\\hypersetup{pdftitle={Organ Accompaniments for the Hymnal for the Divine Office}}
\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{0pt}\\raggedbottom
'''+mac.replace('\\renewcommand{\\bottomtitlespace}{.07\\textheight}','').replace('to 324pt','to \\hsize').replace('{\\rlap{','{\\rlap{').replace('\\hsize=324pt','\\hsize=504pt').replace('\\fontsize{10.5}{#3}','\\fontsize{11}{#3}').replace('\\renewcommand{\\H}','\\renewcommand{\\H}')
pre=re.sub(r'\\newcommand\{\\HU\}.*?\\prevdepth=\\dimen0 \}\n','',pre,flags=re.S)
b='\\begin{document}\\pagenumbering{roman}\\thispagestyle{empty}\\vspace*{150pt}{\\centering\\fontsize{30}{36}\\selectfont\\textsc{Organ Accompaniments}\\par\\vskip16pt\\Large for the\\par\\vskip12pt\\fontsize{24}{28}\\selectfont\\textsc{Hymnal for the Divine Office}\\par}\\vfill{\\small English translation of the hymns © International Commission on English in the Liturgy Corporation. All rights reserved.\\par}\\newpage\n'
b+='{\\centering\\fontsize{21}{25}\\selectfont\\textsc{Contents}\\par}\\vskip12pt '
rows=['\\hbox to \\hsize{\\makebox[58pt][l]{%s}\\makebox[30pt][l]{%s}\\makebox[78pt][l]{%s}%s\\leaders\\hbox to 6pt{\\hss.\\hss}\\hfill \\hyperlink{p%d}{%d}}'%(m['name'],R[m['mode']],m['meter'],('\\textsc{doh}~'+m['src'].split()[1]+' ') if m.get('src') else '',p,p) for m,p in toc]
col=lambda q:'\\vtop{\\hsize=234pt\\parindent=0pt\\fontsize{11}{15}\\selectfont '+'\\par '.join(q)+'\\par}'
z=(len(rows)+1)//2; b+='\\vskip8pt\\hbox to 504pt{'+col(rows[:z])+'\\hfil'+col(rows[z:])+'}\\newpage\n'
b+='\\pagenumbering{arabic}\n'
for k,(n,p) in enumerate(pages): b+='\\typeout{ACC %d %s}\\raisebox{0pt}[0pt][0pt]{\\hypertarget{p%d}{}}\\par\\nointerlineskip %s\\newpage\n'%(k+1,n,k+1,p)
open('acc.tex','w',encoding='utf-8').write(pre+b+'\\end{document}'); json.dump([(n) for n,_ in pages],open('pages.json','w')); print(len(A),'melodies',len(pages),'pages')

import collections; print('scale',collections.Counter(z for _,z in SC),[n for n,z in SC if z in(0,.76)])
