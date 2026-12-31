# Builds 2027office/Gospel_Canticle_Antiphons--Lent.tex from other-elements-antiphons.tex (Proper of Time)
# and the list S below (Proper of Saints, Lent 2027). Run it again after changing other-elements-antiphons.tex.
import re,os,sys,openpyxl
B=os.path.expanduser('~/mnt/2027office/')
src=open(B+'other-elements-antiphons.tex',encoding='utf8').read().split('\n')
T={'I':['h+gfg+','g+fgh+','f+gf+','g+ecd+'],'II':['f+ef+','h+gfg+','h+ghi+','g+ef+'],'III':['g+hg+','h+gh+','g+hg+','h+gfe+'],
'IV':['h+egh+','i+gh+','j+ihi+','h+ghe+'],'V':['h+fh+','i+hfh+','f+efh+','f+efd+'],'VI':['f+edf+','f+efg+','h+gi?h+','h+ghf+'],
'VII':['i+gi+','k+jhi+','h+gfg+','h+fge+'],'VIII':['g+efg+','h+gh+','h+fhj+','h+ig+']}
def check(mode,g):
    g=re.sub(r'^\([cf]\d\)','',g); ph=[p for p in re.split(r'\((?:;|:|::)\)',g) if p.strip()]
    ix={1:[3],2:[0,3],3:[0,1,3],4:[0,1,2,3]}.get(len(ph))
    if not ix: return 'phrases %d'%len(ph)
    bad=[]
    for p,k in zip(ph,ix):
        n=''.join(re.findall(r'\(([a-m]+)\)',p.replace('ixi','i')))
        if not re.fullmatch(T[mode][k],n): bad.append((k+1,n,re.sub(r'\([^)]*\)','',p).strip()))
    return bad
TIGHT=['This is the steward','No one laid','When I am lifted up from','For eighty-six']
def score(mode,ref,g,title):
    space='0pt' if not ref else ('6pt' if '(k)' in g else '3pt') if mode=='VII' else '1pt'
    s=(r"\paragraph{%s} \greannotation{%s} \grecommentary[%s]{%s} \gresetinitiallines{1} \grechangestyle{initial}{\fontsize{36}{36}\selectfont} \grechangedim{maxbaroffsettextleft@nobar}{12 cm}{scalable} \grechangedim{spaceabovelines}{0.05cm}{scalable} \gresetlyriccentering{syllable} \grechangedim{maxbaroffsettextleft}{0 cm}{scalable} \gabcsnippet{%s} \grechangedim{maxbaroffsettextleft}{0.6 cm}{scalable}"%(title,mode,space,ref,g))
    w=re.sub(r'\([^)]*\)','',g)
    return r'\tightchantspacing '+s+r' \commonchantspacing' if any(k in w for k in TIGHT) else s
L='Lauds: Benedictus Antiphon'; V='Vespers: Magnificat Antiphon'
days=[];cur=None
for l in src[:357]:
    m=re.match(r'\\subsubsection\{(.*)\}',l)
    if m: cur=[m[1],[]]; days.append(cur); continue
    if l.startswith('\\paragraph'):
        t=re.match(r'\\paragraph\{(.*?)\}',l)[1]; mo=re.search(r'greannotation\{(.*?)\}',l)[1]
        c=re.search(r'grecommentary\[.*?\]\{(.*?)\}',l); g=re.search(r'gabcsnippet\{(.*)\}\s*$',l)[1]
        cur[1].append((mo,c[1] if c else '',g,t))
sec=None; out=[]; nt=0; issues=[]
for name,items in days:
    if name.startswith('Easter'): continue
    if 'Ash Wednesday' in name: s='Ash Wednesday and the Days after Ash Wednesday'
    elif re.match(r'(\w+) Sunday of Lent',name): s=name.split()[0]+' Week of Lent'
    elif name.startswith('Palm'): s='Holy Week'
    elif 'Supper' in name: s='The Sacred Paschal Triduum'
    else: s=sec
    if s!=sec:
        h='[%s]{Ash Wednesday and the\\\\ Days after Ash Wednesday}'%s if s.startswith('Ash') else '{%s}'%s
        out.append('\\clearpage \\section%s\n'%h); sec=s
    h=name.replace(' [Holy Week]','' if name.startswith('Palm') else ' of Holy Week')
    h=re.sub(r' \[(\w+ Week of Lent)\]',r' of the \1',h)
    for a,b,c,d in items:
        x=check(a,c)
        if x: issues.append((h,d,a,x))
    nt+=len(items); sc=[score(*i) for i in items]; hd=r'\subsection{%s}'%h+'\n '
    if len(items)<=2: out.append('\\begin{keep} '+hd+'\n '.join(sc)+' \\end{keep}\n')
    else: out.append('\\begin{keep} '+hd+sc[0]+' \\end{keep}\n'+''.join('\\begin{keep} '+x+' \\end{keep}\n' for x in sc[1:]))
temp=''.join(out)
ws=openpyxl.load_workbook(os.path.expanduser('~/mnt/2026–2030 Provincial Liturgical Commission/Music Subcommittee 2026/Other_Elements_Oct2026_structured.xlsx'),data_only=True)['Other Elements']
x=lambda r: ws.cell(r,10).value.split('\n')[0].strip()
doctor='(c3)Those(i) who(i) are(i) wise(i) will(i) shine(i) bright(i)ly(i) like(i) the(i) splen(i)dor(i) of(i) the(g) fir(i)ma(i)ment(i) (;) and(k) those(k) who(k) lead(k) the(k) man(k)y(j) to(h) jus(i)tice(i) (;) shall(h) be(h) like(h) the(h) stars(f) for(g) ev(e)er.(e) (::)'
pl=('VIII','Matthew 10:20','(c4)It(g) is(g) not(g) you(e) who(f) speak,(g) (;) but(h) the(h) Spir(h)it(h) of(h) your(h) Fa(h)ther(h) who(h) speaks(h) in(i) you.(g) (::)',L)
pv=('III','Cf. Luke 12:42','(c4)This(g) is(g) the(g) stew(g)ard,(g) faith(g)ful(g) and(h) pru(g)dent,(g) (;) whom(h) the(h) Lord(h) set(h) o(h)ver(h) his(g) house(h)hold(h) (;) to(h) give(h) them(h) their(h) al(h)low(h)ance(h) of(h) food(h) at(h) the(h) prop(g)er(f) time.(e) (::)',V)
cas=[c for a,b,c,d in dict((d[0],d[1]) for d in days)['Fourth Sunday of Lent'] if 'Who(g)ev(g)er(g) does(g) the(g) truth' in c][0]
C='Commemoration'
S=[
('February 11','Our Lady of Lourdes',C,[
 ('VIII','Cf. Malachi 3:20; Luke 1:78','(c4)Vir(g)gin(g) Mar(g)y,(g) bright(g) dawn(g)ing(g) of(e) sal(f)va(g)tion,(g) (;) from(h) you(h) has(h) come(h) forth(h) the(h) Sun(h) of(g) Jus(h)tice,(h) (;) the(h) Dawn(h) from(h) on(h) high(h) who(h) has(i) vis(g)it(g)ed(g) us.(g) (::)',L),
 ('I','Luke 1:28, 42','(c4)Hail,(h) Mar(h)y,(h) full(g) of(f) grace,(g) (;) the(g) Lord(f) is(g) with(h) you.(h) (:) Bless(f)ed(f) are(f) you(f) a(f)mong(g) wom(f)en,(f) (;) and(g) bless(g)ed(g) is(g) the(g) fruit(g) of(e) your(c) womb.(d) (::)',V)]),
('February 13','Bl.~Jordan of Saxony, Priest',C,[pl,pv]),
('February 17','The Seven Holy Founders of the Servite Order',C,[
 ('I','Psalm 133:1','(c4)Be(h)hold,(h) how(h) good(h) and(h) how(h) pleas(h)ant(g) it(f) is,(g) (;) when(g) broth(g)ers(g) live(e) in(c) u(d)ni(d)ty!(d) (::)',L),
 ('VII','','(c3)Where(i) broth(i)ers(i) glo(i)ri(i)fy(i) God(i) in(g) u(i)ni(i)ty,(i) (;) there(h) the(h) Lord(h) will(h) be(h)stow(f) his(g) bless(e)ing.(e) (::)',V)]),
('February 18','Bl.~John of Fiesole (Fra Angelico), Priest',C,[pl,pv]),
('February 22','The Chair of St.~Peter the Apostle','Feast',[('VIII','Luke 22:32',x(2287),L),('I','Cf. Matthew 16:19',x(2295),V)]),
('February 23','St.~Polycarp, Bishop and Martyr',C,[
 ('VII','','(c3)For(i) eigh(i)ty-(i)six(i) years(i) I(i) have(i) served(g) Christ,(i) (;) and(k) not(k) once(k) has(k) he(k) brought(k) me(j) to(h) harm.(i) (;) How(h) could(h) I(h) curse(h) my(h) King(h) who(f) has(g) saved(e) me?(e) (::)',L),
 ('I','','(c4)Lord(h) God(h) Al(h)might(h)y,(g) I(f) bless(g) you,(g) (;) for(g) you(g) have(g) made(g) me(g) wor(g)thy(g) to(g) be(g) num(g)bered(g) a(g)mong(f) the(g) Mar(h)tyrs(h) (;) and(g) so(g) re(g)ceive(g) a(g) share(g) in(g) the(g) chal(g)ice(g) of(e) your(c) Christ.(d) (::)',V)]),
('February 27','St.~Gregory of Narek, Abbot and Doctor~of~the~Church',C,[('VII','Daniel 12:3',doctor,L),
 ('II','','(f3)O(f) no(f)blest(f) Doc(f)tor,(f) light(f) of(f) ho(f)ly(e) Church,(f) (;) and(h) lov(h)er(h) of(h) the(h) di(g)vine(f) law:(g) (:) O(h) bless(g)ed(h) Greg(i)o(i)ry,(i) (;) pray(g) for(g) us(g) to(g) the(g) Son(g) of(e) God.(f) (::)',V)]),
('March 3','St.~Katharine Drexel, Virgin',C+' (U.S.A.)',[
 ('I','','(c4)Be(h)hold,(h) a(h) pru(h)dent(h) Vir(h)gin(h) has(h) gone(g) to(f) Christ;(g) (;) a(g)mong(g) the(g) choirs(f) of(g) Vir(h)gins,(h) (;) she(g) shines(g) like(g) the(g) sun(g) in(g) heav(g)en(e)ly(c) splen(d)dor.(d) (::)',L),
 ('VIII','','(c4)Come,(g) bride(g) of(g) Christ,(g) re(g)ceive(e) the(f) crown,(g) (;) which(h) the(h) Lord(h) has(h) pre(h)pared(h) for(h) you(h) for(h) e(i)ter(g)ni(g)ty.(g) (::)',V)]),
('March 4','St.~Casimir',C,[('VIII','John 3:21',cas,L),
 ('III','Matthew 25:21','(c4)Good(g) and(g) faith(g)ful(h) ser(g)vant,(g) (;) en(h)ter(h) in(h)to(h) the(h) joy(h) of(g) your(f) Lord.(e) (::)',V)]),
('March 8','St.~John of God, Religious',C,[
 ('VII','John 13:35','(c3)This(i) is(i) how(i) all(i) will(i) know(i) that(i) you(i) are(i) my(i) dis(g)ci(i)ples:(i) (;) if(h) you(h) have(h) love(h) for(h) one(f) an(g)oth(e)er.(e) (::)',L),
 ('I','Matthew 25:40, 34','(c4)A(h)men,(h) I(h) say(h) to(h) you:(h) what(h)ev(h)er(h) you(h) did(h) for(h) one(h) of(h) the(h) least(h) of(g) my(f) breth(g)ren,(g) (;) you(g) did(g) it(f) for(g) me.(h) (:) Come,(f) you(f) bless(f)ed(f) of(f) my(g) Fa(f)ther,(f) (;) re(g)ceive(g) the(g) king(g)dom(g) pre(g)pared(g) for(g) you(g) from(g) the(g) foun(g)da(g)tion(g) of(e) the(c) world.(d) (::)',V)]),
('March 9','St.~Frances of Rome, Religious',C,[
 ('I','Matthew 12:50','(c4)Who(h)ev(h)er(h) does(h) the(h) will(h) of(g) my(f) Fa(g)ther(g) (;) is(g) my(g) broth(g)er,(g) sis(g)ter,(g) and(g) moth(g)er,(g) says(e) the(c) Lord.(d) (::)',L),
 ('I','Cf. Matthew 19:27–29','(c4)You(h) who(h) have(h) left(h) ev(h)ery(h)thing(h) and(h) fol(g)lowed(f) me,(g) (;) will(g) re(g)ceive(f) a(g) hun(h)dred(h)fold,(h) (;) and(g) will(g) pos(g)sess(g) e(g)ter(e)nal(c) life.(d) (::)',V)]),
('March 17','St.~Patrick, Bishop',C,[
 ('VIII','Matthew 28:19','(c4)Go(g) and(g) make(g) dis(g)ci(g)ples(g) of(e) all(f) na(g)tions,(g) (;) bap(h)tiz(h)ing(h) them(h) in(h) the(h) name(h) of(h) the(h) Fa(h)ther,(h) and(h) of(h) the(g) Son,(h) (;) and(h) of(h) the(h) Ho(h)ly(i) Spir(g)it.(g) (::)',L),
 ('VIII','Matthew 8:11','(c4)Man(g)y(g) will(g) come(g) from(g) east(e) and(f) west(g) (;) and(h) re(h)cline(h) at(h) ta(h)ble(h) with(h) A(h)bra(h)ham,(h) I(h)saac,(h) and(g) Ja(h)cob(h) (;) in(h) the(h) King(h)dom(h) of(i) Heav(g)en.(g) (::)',V)]),
('March 18','St.~Cyril of Jerusalem, Bishop and Doctor~of~the~Church',C,[('VII','Daniel 12:3',doctor,L)]),
('March 19','St.~Joseph, Spouse of the Blessed~Virgin~Mary','Solemnity',[('VIII','Cf. Luke 12:42',x(2327),'First '+V),('VIII','Matthew 2:23',x(2340),L),
 ('I','Luke 3:23','(c4)When(h) Je(h)sus(h) was(h) be(h)gin(h)ning(g) his(f) min(g)is(g)try,(g) (;) he(g) was(g) a(g)bout(g) thir(g)ty(f) years(g) old(h) (;) and(g) was(g) thought(g) to(g) be(g) the(g) son(e) of(c) Jo(d)seph.(d) (::)','Second '+V)]),
]
oe=re.sub(r'[^a-z]','',os.popen('pdftotext -layout "$HOME/mnt/2026–2030 Provincial Liturgical Commission/Other Elements - October 2026.pdf" -').read().lower())
sa=''; ns=0
for d,nm,rk,it in S:
    toc=nm.split(',')[0]; J='Joseph,' in nm; ns+=len(it)
    sa+='\\clearpage\\markright{%s}%s\n\\begin{keep} %s\\saint{%s}{%s}{%s}{%s}\n '%(toc,r'\enlargethispage{12pt}' if J else '',r'\titlespacing*{\paragraph}{0pt}{3pt}{0pt}\grechangedim{baselineskip}{46pt}{scalable} ' if J else '',d,nm,rk,toc)+'\n '.join(score(*i) for i in it)+' \\end{keep}\n'
    for a,b,c,t in it:
        w=re.sub(r'[^a-z]','',re.sub(r'\([^)]*\)','',c).lower())
        if w not in oe: print('TEXT?',nm,t)
        k=check(a,c)
        if k: print('TONE?',nm,t,a,k)
print('temporale',nt,'sanctoral',ns,'varies:',issues)
p=open(B+'North_Guilford--6-Benedictus_and_Magnificat_Antiphons.tex',encoding='utf8').read()
pre=p[:p.index('\\bookletcover{')]
pre=re.sub(r'% choral tones.*?\\input\{varia/choral_tones--macros\}\n','',pre,flags=re.S); pre=re.sub(r'% layout of the Psalm Tone Guide\n\\input\{.*?\}\n','',pre)
pre=pre.replace('pdftitle={Common Tones for the Divine Office}','pdftitle={Gospel Canticle Antiphons for Lent}').replace('% North Guilford workshop booklets: a plain','% plain')
pre=pre.replace(r'\textsc{Common Tones for the Divine Office}\par',r'\textsc{According to the Liturgy of the Hours, Second Edition}\par').replace('December 27, 2026','December 31, 2026')
pre=pre.replace('\\begin{document}',r'''% the saints: date, name and rank, as in the Hymnal
\newcommand{\saint}[4]{\section[#4]{{\normalfont\normalsize\itshape #1}\\ #2\\ {\normalfont\small #3}}}
\begin{document}''',1)
body='\\bookletcover{Gospel Canticle\\\\ Antiphons\\\\ for Lent\\\\ {\\LARGE 2027}}\n\\tableofcontents\\clearpage\n%% Proper of Time: from other-elements-antiphons.tex\n\\markboth{Proper of Time}{}\\phantomsection\\addcontentsline{toc}{chapter}{Proper of Time}\n'+temp.replace('\\clearpage ','',1)+'%% Proper of Saints: days from Ordo 2027, texts from Other Elements (October 2026)\n\\clearpage\\markboth{Proper of Saints}{}\\phantomsection\\addcontentsline{toc}{chapter}{Proper of Saints}\n'+sa.replace('\\clearpage','',1)+'\\bookletend\n\\end{document}\n'
open(B+'Gospel_Canticle_Antiphons--Lent.tex','w',encoding='utf8').write(pre+body)
