# Builds the booklets of Benedictus and Magnificat antiphons:  python3 gospel_booklets.py lent | easter | commons   (commons: commons_list.py)
# Proper of Time from 2027office/other-elements-antiphons.tex; Proper of Saints and Commons from the lists below (2027).
# It overwrites Gospel_Canticle_Antiphons--Lent.tex or --Easter.tex; run it again after changing other-elements-antiphons.tex.
import re,os,sys,openpyxl
WHICH=sys.argv[1]; EASTER=WHICH=='easter'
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
        n=''.join(re.findall(r'\(([a-m]+)\)',re.sub('i[xX]i','i',p)))
        if not re.fullmatch(T[mode][k],n): bad.append((k+1,n,re.sub(r'\([^)]*\)','',p).strip()))
    return bad
TIGHT=['This is the steward','No one laid','When I am lifted up from','For eighty-six','The disciple whom Jesus loved','Peace be with you, it is I, alleluia','Simon, son of John','his deeds have been done in God, al']
def score(mode,ref,g,title):
    space='0pt' if not ref else ('6pt' if '(k)' in g else '3pt') if mode=='VII' else '1pt'
    s=(r"\paragraph{%s} \greannotation{%s} \grecommentary[%s]{%s} \gresetinitiallines{1} \grechangestyle{initial}{\fontsize{36}{36}\selectfont} \grechangedim{maxbaroffsettextleft@nobar}{12 cm}{scalable} \grechangedim{spaceabovelines}{0.05cm}{scalable} \gresetlyriccentering{syllable} \grechangedim{maxbaroffsettextleft}{0 cm}{scalable} \gabcsnippet{%s} \grechangedim{maxbaroffsettextleft}{0.6 cm}{scalable}"%(title,mode,space,ref,g))
    w=re.sub(r'\([^)]*\)','',g)
    return r'\tightchantspacing '+s+r' \commonchantspacing' if any(k in w for k in TIGHT) else s
L='Lauds: Benedictus Antiphon'; V='Vespers: Magnificat Antiphon'

days=[];cur=None
for l in src:
    m=re.match(r'\\subsubsection\{(.*)\}',l)
    if m: cur=[m[1],[]]; days.append(cur); continue
    if l.startswith('\\paragraph'):
        t=re.match(r'\\paragraph\{(.*?)\}',l)[1]; mo=re.search(r'greannotation\{(.*?)\}',l)[1]
        c=re.search(r'grecommentary\[.*?\]\{(.*?)\}',l); g=re.search(r'gabcsnippet\{(.*)\}\s*$',l)[1]
        cur[1].append((mo,c[1] if c else '',g,t))
cut=[i for i,d in enumerate(days) if d[0].startswith('Easter Sunday')][0]
days=days[cut:] if EASTER else days[:cut]
D=dict((d[0],d[1]) for d in days)
def one(day,start):   # a setting already in other-elements-antiphons.tex
    return [c for a,b,c,d in D[day] if re.sub(r'\([^)]*\)','',c).startswith(start)][0]
sec=None; out=[]; nt=0; issues=[]
for name,items in days:
    if 'Ash Wednesday' in name: s='Ash Wednesday and the Days after Ash Wednesday'
    elif re.match(r'(\w+) Sunday of (Lent|Easter)',name): m=re.match(r'(\w+) Sunday of (Lent|Easter)',name); s='%s Week of %s'%(m[1],m[2])
    elif name.startswith('Palm'): s='Holy Week'
    elif 'Supper' in name: s='The Sacred Paschal Triduum'
    elif name.startswith('Easter Sunday'): s='Easter Sunday and the Octave of Easter'
    elif name.startswith('Pentecost'): s='Pentecost'
    else: s=sec
    if s!=sec:
        h='[%s]{Ash Wednesday and the\\\\ Days after Ash Wednesday}'%s if s.startswith('Ash') else '{%s}'%s
        out.append('\\clearpage \\section%s\n'%h); sec=s
    h=name.replace(' [Holy Week]','' if name.startswith('Palm') else ' of Holy Week')
    h=re.sub(r' \(Solemnity\)( \[.*\])?','',h)
    h=re.sub(r' \[(\w+ Week of (?:Lent|Easter))\]',r' of the \1',h)
    for a,b,c,d in items:
        x=check(a,c)
        if x: issues.append((h,d,a,x))
    nt+=len(items); sc=[score(*i) for i in items]; hd=r'\subsection{%s}'%h+'\n '
    if len(items)<=2: out.append('\\begin{keep} '+hd+'\n '.join(sc)+' \\end{keep}\n')
    else: out.append('\\begin{keep} '+hd+sc[0]+' \\end{keep}\n'+''.join('\\begin{keep} '+x+' \\end{keep}\n' for x in sc[1:]))
temp=''.join(out)
ws=openpyxl.load_workbook(os.path.expanduser('~/mnt/2026–2030 Provincial Liturgical Commission/Music Subcommittee 2026/Other_Elements_Oct2026_structured.xlsx'),data_only=True)['Other Elements']
x=lambda r: ws.cell(r,10).value.split('\n')[0].strip()
F='First '+V; Z='Second '+V
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from commons_list import C
TAIL={'I':'(g) al(e)le(c)lu(d)ia.(d)','II':'(g) al(g)le(e)lu(f)ia.(f)','III':'(h) al(g)le(f)lu(e)ia.(e)','IV':'(h) al(g)le(h)lu(e)ia.(e)','V':'(f) al(e)le(f)lu(d)ia.(d)','VI':'(h) al(g)le(h)lu(f)ia.(f)','VII':'(h) al(f)le(g)lu(e)ia.(e)','VIII':'(h) al(h)le(i)lu(g)ia.(g)'}
def easter(mode,g):   # the last phrase stays on its reciting note, and the alleluia takes the cadence
    h=g[:g.rindex(' (::)')]; k=max(h.rfind('(;)'),h.rfind('(:)'))+3; n=TAIL[mode][1]
    last=re.sub(r'\([a-m]\)','(%s)'%n,h[k:]); last=re.sub(r'[.!]\(%s\)$'%n,',',last)
    return h[:k]+last+TAIL[mode]+' (::)'
ANN=[('VIII','Cf. Luke 1:35','(c4)The(g) Ho(g)ly(g) Spir(g)it(g) will(g) come(g) down(g) up(g)on(g) you,(e) O(f) Mar(g)y,(g) (;) and(h) the(h) pow(h)er(h) of(h) the(h) Most(h) High(h) will(h) o(h)ver(i)shad(g)ow(g) you.(g) (::)',F),
 ('VIII','Cf. Ephesians 2:4; Romans 8:3','(c4)Be(g)cause(g) of(g) the(g) great(g) love(g) with(g) which(e) God(f) loved(g) us,(g) (;) he(h) sent(h) his(h) Son(h) in(h) the(h) like(h)ness(h) of(h) sin(h)ful(i) flesh.(g) (::)',L),
 ('VII','Luke 1:26, 28, 42','(c3)The(i) An(i)gel(i) Ga(i)bri(i)el(i) spoke(i) to(i) Mar(i)y,(g) say(i)ing:(i) (;) Hail,(k) full(k) of(k) grace,(k) the(k) Lord(j) is(h) with(i) you;(i) (;) bless(h)ed(h) are(h) you(h) a(f)mong(g) wom(e)en.(e) (::)',Z)]
if not EASTER:
    S=[('February 22','The Chair of St.~Peter the Apostle','Feast',[('VIII','Luke 22:32',x(2287),L),('I','Cf. Matthew 16:19',x(2295),V)]),
    ('March 19','St.~Joseph, Spouse of the Blessed~Virgin~Mary','Solemnity',[('VIII','Cf. Luke 12:42',x(2327),F),('VIII','Matthew 2:23',x(2340),L),
     ('I','Luke 3:23','(c4)When(h) Je(h)sus(h) was(h) be(h)gin(h)ning(g) his(f) min(g)is(g)try,(g) (;) he(g) was(g) a(g)bout(g) thir(g)ty(f) years(g) old(h) (;) and(g) was(g) thought(g) to(g) be(g) the(g) son(e) of(c) Jo(d)seph.(d) (::)',Z)]),
    ('March 25','The Annunciation of the Lord','Solemnity',ANN)]
    COM=[]
else:
    BVM,OM,SM,PA,DO,VI,VV,HM,HW,RE='the Blessed Virgin Mary','One Martyr','Several Martyrs','Pastors','Doctors of the Church','One Virgin','Several Virgins','Holy Men','Holy Women','Religious'
    O='Optional Memorial'; M='Memorial'; AL='(h) al(h)le(i)lu(g)ia.(g) (::)'
    com=lambda n,h,r: [(m,ref,easter(m,g),V if 'Magn' in h else L) for nm,l in C if nm==n for a,b,m,ref,g,k in l if a==h and b==r][0]
    S=[
    ('March 25','The Annunciation of the Lord','Solemnity',[(a,b,easter(a,c),d) for a,b,c,d in ANN]),
    ('April 2','St.~Francis of Paola, Hermit',O,[
     ('VIII','Cf. Revelation 3:20','(c4)Be(g)hold,(g) I(g) stand(g) at(g) the(g) door(e) and(f) knock:(g) (;) if(h) an(h)y(h)one(h) hears(h) my(h) voice(h) and(h) o(h)pens(h) the(g) door(h) to(h) me,(h) (;) I(h) will(h) en(h)ter(h) his(h) house(h) and(h) dine(h) with(h) him,(h) and(h) he(h) with(h) me,'+AL,L),
     ('VIII','Cf. Song of Songs 8:7','(c4)If(g) one(g) of(g)fers(g) out(g) of(g) love(g) all(g) the(g) wealth(g) of(e) his(f) house,(g) (;) he(h) would(h) re(h)gard(h) it(h) as(h) noth(h)ing,'+AL,V)]),
    ('April 4','St.~Isidore, Bishop and Doctor~of~the~Church',O,[PA,DO]),
    ('April 7','St.~John Baptist de la Salle, Priest','Memorial',[
     ('VI','','(c4)Who(f)ev(f)er(e) shows(d) mer(f)cy(f) (;) teach(h)es(h) and(h) in(h)structs(h) as(h) a(h) shep(h)herd(h) does(h) his(h) flock,(h) al(g)le(h)lu(f)ia.(f) (::)',L),
     ('VII','Cf. Matthew 19:14','(c3)Let(i) the(i) chil(i)dren(i) come(i) to(g) me:(i) (;) for(h) to(h) such(h) as(h) these(h) be(h)longs(h) the(h) King(h)dom(h) of(h) Heav(h)en,(h) al(f)le(g)lu(e)ia.(e) (::)',V)]),
    ('April 11','St.~Stanislaus, Bishop and Martyr',M,[OM,PA]),
    ('April 13','St.~Martin I, Pope and Martyr','Optional Memorial',[OM]),
    ('April 20','St.~Agnes of Montepulciano, Virgin','Optional Memorial',[VI,RE]),
    ('April 21','St.~Anselm, Bishop and Doctor~of~the~Church','Optional Memorial',[PA,DO]),
    ('April 23','St.~George, Martyr','Optional Memorial',[OM]),
    ('April 23','St.~Adalbert, Bishop and Martyr','Optional Memorial',[OM,PA]),
    ('April 24','St.~Fidelis of Sigmaringen, Priest and Martyr','Optional Memorial',[OM,PA]),
    ('April 25','St.~Mark, Evangelist','Feast',[
     ('I','','(c4)By(h) the(h) grace(h) of(h) Je(g)sus(f) Christ,(g) (;) teach(g)ers(g) and(g) E(g)van(g)ge(g)lists(f) were(g) sent(h) (;) in(g) ser(g)vice(g) of(g) the(g) faith(g) to(g) those(g) who(g) be(g)lieve,(g) al(e)le(c)lu(d)ia.(d) (::)',L),
     ('VIII','1 Peter 1:25','(c4)The(g) word(g) of(g) the(g) Lord(g) re(g)mains(e) for(f) ev(g)er;(g) (;) this(h) is(h) the(h) word(h) that(h) has(h) been(h) pro(h)claimed(h) to(h) you,'+AL,V)]),
    ('April 28','St.~Peter Chanel, Priest and Martyr','Optional Memorial',[OM,PA]),
    ('April 28','St.~Louis Grignion de Montfort, Priest','Optional Memorial',[PA,HM]),
    ('April 29','St.~Catherine of Siena, Virgin and Doctor~of~the~Church','Feast',[
     ('IV','','(c4)The(h) ho(h)ly(h) Vir(h)gin(h) Cath(h)er(h)ine(h) did(h) not(h) cease(h) call(h)ing(h) out(h) to(e) the(g) Lord(h) (;) to(h) re(h)store(h) peace(h) to(h) his(h) ho(h)ly(h) Church,(h) al(g)le(h)lu(e)ia.(e) (::)',L),
     ('IV','','(c4)Al(h)ways(h) and(h) ev(h)ery(h)where(h) Cath(h)er(h)ine(e) sought(g) God,(h) (;) find(i)ing(i) and(i) pos(g)sess(h)ing(h) him(h) (;) through(h) true(h) af(h)fec(h)tion(h) and(h) a(h) un(h)ion(h) of(h) love,(h) al(g)le(h)lu(e)ia.(e) (::)',V)]),
    ('April 30','St.~Pius V, Pope','Memorial',[PA]),
    ('May 1','St.~Joseph the Worker','Optional Memorial',[
     ('VII','','(c3)Saint(i) Jo(i)seph(i) faith(i)ful(i)ly(i) prac(i)ticed(i) the(i) car(i)pen(i)ter’s(g) trade:(i) (;) he(h) shines(h) as(h) a(h) no(h)ble(h) mod(h)el(h) of(h) work,(h) al(f)le(g)lu(e)ia.(e) (::)',L),
     ('VII','','(c3)Christ(i) the(i) Lord(i) was(g) pleased(i) (;) to(h) be(h) known(h) as(h) a(h) car(h)pen(h)ter’s(h) son,(h) al(f)le(g)lu(e)ia.(e) (::)',V)]),
    ('May 2','St.~Athanasius, Bishop and Doctor~of~the~Church',M,[PA,DO]),
    ('May 3','Sts.~Philip and James, Apostles','Feast',[
     ('VIII','John 1:45','(c4)Phil(g)ip(g) found(g) Na(g)than(g)a(g)el(e) and(f) told(g) him:(g) (;) We(h) have(h) found(h) the(h) one(h) of(h) whom(h) Mo(h)ses(h) wrote(h) in(h) the(h) law,(h) and(h) al(h)so(h) the(g) proph(h)ets,(h) (;) Je(h)sus,(h) son(h) of(h) Jo(h)seph,(h) from(h) Naz(h)a(h)reth,(h) al(h)le(i)lu(g)ia.(g) (::)',L),
     ('VII','John 15:7',one('Wednesday [Fifth Week of Easter]','If you abide'),V)]),
    ('May 5','St.~Vincent Ferrer, Priest','Memorial',[
     ('VIII','Matthew 10:20','(c4)It(g) is(g) not(g) you(e) who(f) speak,(g) (;) but(h) the(h) Spir(h)it(h) of(h) your(h) Fa(h)ther(h) who(h) speaks(h) in(h) you,(h) al(h)le(i)lu(g)ia.(g) (::)',L),
     ('III','1 Corinthians 9:22','(c4)I(g) have(g) be(g)come(g) all(g) things(g) to(h) all,(g) (;) that(h) I(h) might(h) save(h) all,(h) al(g)le(f)lu(e)ia.(e) (::)',V)]),
    ('May 8','The Patronage of the Blessed~Virgin~Mary','Optional Memorial',[BVM]),
    ('May 10','St.~Antoninus of Florence, Bishop','Optional Memorial',[PA]),
    ('May 10','St.~John of Avila, Priest and Doctor~of~the~Church','Optional Memorial',[PA,DO]),
    ('May 10','St.~Damien de Veuster, Priest','Optional Memorial (U.S.A.)',[PA]),
    ('May 12','Sts.~Nereus and Achilleus, Martyrs','Optional Memorial',[SM]),
    ('May 12','St.~Pancras, Martyr','Optional Memorial',[OM]),
    ('May 13','Our Lady of Fatima','Optional Memorial',[BVM]),
    ('May 14','St.~Matthias, Apostle','Feast',[
     ('VIII','Acts 1:21–22','(c4)It(g) is(g) nec(g)es(g)sar(g)y(g) that(g) one(g) of(e) these(f) men(g) (;) who(h) ac(h)com(h)pa(h)nied(h) us(h) the(h) whole(g) time(h) (:) the(h) Lord(h) Je(h)sus(h) came(h) and(h) went(f) a(h)mong(j) us(j) (;) should(h) be(h)come(h) with(h) us(h) a(h) wit(h)ness(h) to(h) his(h) Res(h)ur(h)rec(h)tion,(h) al(h)le(i)lu(g)ia.(g) (::)',L),
     ('VIII','John 15:16','(c4)It(g) was(g) not(g) you(g) who(g) chose(g) me,(g) but(g) I(e) who(f) chose(g) you(g) (;) and(h) ap(h)point(h)ed(h) you(h) to(h) go(h) and(h) bear(g) fruit,(h) (;) fruit(h) that(h) will(h) last,(h) al(h)le(i)lu(g)ia.(g) (::)',V)]),
    ('May 15','St.~Isidore','Optional Memorial (U.S.A.)',[HM]),
    ('May 18','St.~John I, Pope and Martyr',O,[OM,PA]),
    ('May 19','St.~Francis Coll Guitart, Priest',O,[PA,RE]),
    ('May 20','St.~Bernardine of Siena, Priest',O,[PA,RE]),
    ('May 21','St.~Christopher Magallanes, Priest, and~Companions,~Martyrs',O,[SM]),
    ('May 22','St.~Rita of Cascia, Religious',O,[RE,HW]),
    ('May 24','The Translation of St.~Dominic',M,[PA,RE]),
    ('May 25','St.~Bede the Venerable, Priest and Doctor~of~the~Church',O,[DO,RE]),
    ('May 25','St.~Gregory VII, Pope',O,[PA]),
    ('May 25','St.~Mary Magdalene de’ Pazzi, Virgin',O,[VI,RE]),
    ('May 26','St.~Philip Neri, Priest',M,[PA,RE]),
    ('May 27','St.~Augustine of Canterbury, Bishop',O,[PA]),
    ('May 28','St.~Pier Giorgio Frassati',O,[HM]),
    ('May 29','St.~Paul VI, Pope',O,[PA]),
    ('May 31','The Visitation of the Blessed~Virgin~Mary','Feast',[
     ('VIII','Luke 1:41–43','(c4)When(g) she(g) heard(g) Mar(e)y’s(f) greet(g)ing,(g) (;) E(h)liz(h)a(h)beth(h) cried(h) out(h) in(h) a(h) loud(h) voice(h) and(g) said:(h) (:) How(h) does(h) this(h) hap(h)pen(f) to(h) me,(j) (;) that(h) the(h) moth(h)er(h) of(h) my(h) Lord(h) should(h) come(h) to(h) me?(h) Al(h)le(i)lu(g)ia.(g) (::)',L),
     com('The Blessed Virgin Mary','First Vespers: Magnificat Antiphon','Option 2')]),
    ('June 1','St.~Justin, Martyr',M,[
     ('I','','(c4)In(h) all(g) our(f) of(g)fer(g)ings,(g) (;) let(g) us(g) praise(g) the(g) Cre(g)a(g)tor(g) of(f) the(g) u(h)ni(h)verse(h) (;) through(g) his(g) Son(g) Je(g)sus(g) Christ(g) and(g) through(g) the(g) Ho(g)ly(g) Spir(g)it,(g) al(e)le(c)lu(d)ia.(d) (::)',L),
     ('VII','','(c3)Im(i)me(i)di(i)ate(i)ly(i) a(i) fire(i) was(i) kin(i)dled(i) in(i) my(g) soul,(i) (;) and(k) a(k) love(k) for(k) the(k) proph(k)ets(k) and(k) for(k) those(k) friends(j) of(h) Christ(i) (;) rushed(h) in(h)to(h) me,(h) al(f)le(g)lu(e)ia.(e) (::)',V)]),
    ('June 2','Sts.~Marcellinus and Peter, Martyrs',O,[SM]),
    ('June 3','St.~Charles Lwanga and Companions, Martyrs',M,[SM]),
    ('June 4','St.~Peter of Verona, Priest and Martyr',M,[OM,PA]),
    ('June 5','St.~Boniface, Bishop and Martyr',M,[OM,PA]),
    ('June 6','St.~Norbert, Bishop',O,[PA,RE]),
    ('June 8','Bls.~Diana and Cecilia, Virgins',O,[VV,RE]),
    ('June 9','St.~Ephrem, Deacon and Doctor~of~the~Church',O,[DO]),
    ('June 11','St.~Barnabas, Apostle',M,[
     ('VIII','Acts 11:25–26','(c4)Bar(g)na(g)bas(g) set(g) out(g) for(g) Tar(g)sus(g) to(g) look(e) for(f) Saul.(g) (;) When(h) he(h) had(h) found(h) him,(h) he(h) brought(h) him(h) to(g) An(h)ti(h)och,(h) (:) and(h) there(h) they(h) met(h) with(f) the(h) Church(j) (;) and(h) taught(h) a(h) great(h) man(h)y(h) peo(h)ple,'+AL,L),
     ('I','Acts 15:12','(c4)The(h) whole(h) as(h)sem(h)bly(g) fell(f) si(g)lent,(g) (;) and(g) they(g) lis(g)tened(g) to(g) Bar(g)na(g)bas(f) and(g) Paul(h) (:) as(f) they(f) de(f)scribed(f) the(f) great(f) signs(f) and(g) won(f)ders(f) (;) that(g) God(g) had(g) worked(g) through(g) them(g) a(g)mong(g) the(g) Gen(g)tiles,(g) al(e)le(c)lu(d)ia.(d) (::)',V)]),
    ]
    rejoice=('IV','Cf. Matthew 5:12','(c4)Re(h)joice(h) and(h) be(h) glad,(h) all(e) you(g) Saints,(h) (;) for(h) your(h) re(h)ward(h) shall(h) be(h) great(h) in(h) heav(h)en,(h) al(g)le(h)lu(e)ia.(e) (::)',L)
    COM=[
    (BVM,[('I','','(c4)The(h) gate(h) of(h) par(h)a(h)dise(h) was(h) closed(h) to(h) all(g) through(f) Eve,(g) (;) yet(g) through(g) the(g) Vir(g)gin(g) Mar(g)y(g) it(g) has(g) been(g) o(g)pened,(g) al(e)le(c)lu(d)ia.(d) (::)',L),
      ('VIII','Luke 1:45','(c4)Bless(g)ed(g) are(g) you,(g) O(g) Mar(g)y,(g) who(g) have(e) be(f)lieved(g) (;) that(h) what(h) was(h) said(h) to(h) you(h) by(h) the(g) Lord(h) (;) will(h) be(h) ful(h)filled(h) in(h) you,(h) al(h)le(i)lu(g)ia.(g) (::)',V)]),
    (SM,[rejoice,('VII','Cf. Matthew 25:34','(c3)Re(i)joice,(i) you(i) Saints,(i) in(i) the(i) pres(i)ence(i) of(i) the(g) Lamb;(i) (;) a(k) king(k)dom(k) has(k) been(k) pre(k)pared(j) for(h) you(i) (;) from(h) the(h) foun(h)da(h)tion(h) of(h) the(h) world,(h) al(f)le(g)lu(e)ia.(e) (::)',V)]),
    (OM,[rejoice,('I','John 12:24','(c4)Un(h)less(h) a(h) grain(h) of(h) wheat(h) falls(h) in(h)to(h) the(h) ground(h) and(h) dies,(h) it(h) re(h)mains(h) a(h) sin(g)gle(f) grain;(g) (;) but(g) if(g) it(g) dies,(g) it(g) bears(g) much(g) fruit,(g) al(e)le(c)lu(d)ia.(d) (::)',V)]),
    (PA,[('VIII','Matthew 10:20','(c4)It(g) is(g) not(g) you(e) who(f) speak,(g) (;) but(h) the(h) Spir(h)it(h) of(h) your(h) Fa(h)ther(h) who(h) speaks(h) in(h) you,(h) al(h)le(i)lu(g)ia.(g) (::)',L),
      ('III','Cf. Luke 12:42','(c4)This(g) is(g) the(g) stew(g)ard,(g) faith(g)ful(g) and(h) pru(g)dent,(g) (;) whom(h) the(h) Lord(h) set(h) o(h)ver(h) his(g) house(h)hold(h) (;) to(h) give(h) them(h) their(h) al(h)low(h)ance(h) of(h) food(h) at(h) the(h) prop(h)er(h) time,(h) al(g)le(f)lu(e)ia.(e) (::)',V)]),
    (DO,[('VII','Daniel 12:3','(c3)Those(i) who(i) are(i) wise(i) will(i) shine(i) bright(i)ly(i) like(i) the(i) splen(i)dor(i) of(i) the(g) fir(i)ma(i)ment(i) (;) and(k) those(k) who(k) lead(k) the(k) man(k)y(j) to(h) jus(i)tice(i) (;) shall(h) be(h) like(h) the(h) stars(h) for(h) ev(h)er,(h) al(f)le(g)lu(e)ia.(e) (::)',L),
      ('II','','(f3)O(f) no(f)blest(f) Doc(f)tor,(f) light(f) of(f) ho(f)ly(e) Church,(f) (;) and(h) lov(h)er(h) of(h) the(h) di(g)vine(f) law:(g) (:) O(h) bless(g)ed(h) N.,(i) (;) pray(g) for(g) us(g) to(g) the(g) Son(g) of(g) God,(g) al(g)le(e)lu(f)ia.(f) (::)',V)]),
    (VI,[('I','','(c4)Be(h)hold,(h) a(h) pru(h)dent(h) Vir(h)gin(h) has(h) gone(g) to(f) Christ;(g) (;) a(g)mong(g) the(g) choirs(f) of(g) Vir(h)gins,(h) (;) she(g) shines(g) like(g) the(g) sun(g) in(g) heav(g)en(g)ly(g) splen(g)dor,(g) al(e)le(c)lu(d)ia.(d) (::)',L),
      ('VIII','','(c4)Come,(g) bride(g) of(g) Christ,(g) re(g)ceive(e) the(f) crown,(g) (;) which(h) the(h) Lord(h) has(h) pre(h)pared(h) for(h) you(h) for(h) e(h)ter(h)ni(h)ty,(h) al(h)le(i)lu(g)ia.(g) (::)',V)]),
    (VV,[com('Virgins',L,'For several Virgins'),com('Virgins','Second '+V,'For several Virgins')]),
    (HM,[('III','John 3:21',one('Wednesday [Second Week of Easter]','Whoever does'),L),
      ('III','Matthew 25:21','(c4)Good(g) and(g) faith(g)ful(h) ser(g)vant,(g) (;) en(h)ter(h) in(h)to(h) the(h) joy(h) of(h) your(h) Lord,(h) al(g)le(f)lu(e)ia.(e) (::)',V)]),
    (HW,[com('Holy Women',L,''),com('Holy Women','Second '+V,'')]),
    (RE,[('I','Matthew 12:50','(c4)Who(h)ev(h)er(h) does(h) the(h) will(h) of(g) my(f) Fa(g)ther(g) (;) is(g) my(g) broth(g)er,(g) sis(g)ter,(g) and(g) moth(g)er,(g) says(g) the(g) Lord,(g) al(e)le(c)lu(d)ia.(d) (::)',L),
      ('I','Cf. Matthew 19:27–29','(c4)You(h) who(h) have(h) left(h) ev(h)ery(h)thing(h) and(h) fol(g)lowed(f) me,(g) (;) will(g) re(g)ceive(f) a(g) hun(h)dred(h)fold,(h) (;) and(g) will(g) pos(g)sess(g) e(g)ter(g)nal(g) life,(g) al(e)le(c)lu(d)ia.(d) (::)',V)]),
    ]
oe=re.sub(r'E\.T\.','',os.popen('pdftotext -layout "$HOME/mnt/2026–2030 Provincial Liturgical Commission/Other Elements - October 2026.pdf" -').read())
oe=re.sub(r'\n\s*(?:\d{3} +\S.*|\S.* {5,}\d{3})(?=\n)','\n',oe); oe=re.sub(r'[^a-z]','',oe.lower())
def verify(nm,it):
    for a,b,c,t in it:
        w=re.sub(r'[^a-z]','',re.sub(r'\([^)]*\)','',c).lower())
        if w not in oe: print('TEXT?',nm,t,'(without alleluia: %s)'%(re.sub('alleluia$','',w) in oe))
        k=check(a,c)
        if k: print('TONE?',nm,t,a,k)
sa=''; ns=0
for d,nm,rk,it in S:
    toc=nm.split(',')[0]; J='Joseph, Spouse' in nm
    if isinstance(it[0],str):
        refs='\\\\ \\textit{or} '.join('Common of %s, p.~\\pageref{common:%s}'%(c,c) for c in it)
        sa+='\\par\\penalty0\\markright{%s}\n\\begin{keep} {\\let\\addcontentsline\\nocontentsline \\saint{%s}{%s}{%s}{%s}}\n {\\centering\\itshape %s\\par} \\end{keep}\n'%(toc,d,nm,rk,toc,refs.replace('\\textit{or}','or')); continue
    ns+=len(it); verify(nm,it)
    sa+='\\clearpage\\markright{%s}%s\n\\begin{keep} %s\\saint{%s}{%s}{%s}{%s}\n '%(toc,r'\enlargethispage{12pt}' if J else '',r'\titlespacing*{\paragraph}{0pt}{3pt}{0pt}\grechangedim{baselineskip}{46pt}{scalable} ' if J else '',d,nm,rk,toc)+'\n '.join(score(*i) for i in it)+' \\end{keep}\n'
co=''
for nm,it in COM:
    ns+=len(it); verify(nm,it)
    co+='\\clearpage\\markright{Common of %s}\n\\begin{keep} \\section[Common of %s]{Common of %s}\\label{common:%s}\n '%(nm,nm,nm,nm)+'\n '.join(score(*i) for i in it)+' \\end{keep}\n'
print(WHICH,'temporale',nt,'saints and commons',ns,'varies:',issues)
p=open(B+'North_Guilford--6-Benedictus_and_Magnificat_Antiphons.tex',encoding='utf8').read()
pre=p[:p.index('\\bookletcover{')]
pre=re.sub(r'% choral tones.*?\\input\{varia/choral_tones--macros\}\n','',pre,flags=re.S); pre=re.sub(r'% layout of the Psalm Tone Guide\n\\input\{.*?\}\n','',pre)
pre=pre.replace('pdftitle={Common Tones for the Divine Office}','pdftitle={Gospel Canticle Antiphons for Lent}').replace('% North Guilford workshop booklets: a plain','% plain')
pre=pre.replace(r'\textsc{Common Tones for the Divine Office}\par',r'\textsc{According to the Liturgy of the Hours, Second Edition}\par').replace('December 27, 2026','December 31, 2026')
pre=pre.replace('\\begin{document}',r'''% the saints: date, name and rank, as in the Hymnal
\newcommand{\saint}[4]{\section[#4]{{\normalfont\normalsize\itshape #1}\\ #2\\ {\normalfont\small #3}}}
\begin{document}''',1)

if EASTER: pre=pre.replace('Antiphons for Lent','Antiphons for Easter Time')
part=lambda n,b: '\\clearpage\\markboth{%s}{%s}\\phantomsection\\addcontentsline{toc}{chapter}{%s}\n'%(n,(re.findall(r'^\\clearpage\\markright\{(.*?)\}',b) or [''])[0],n)+b.replace('\\clearpage','',1)
if WHICH=='commons':
    pre=pre.replace('Antiphons for Lent','Antiphons: The Commons').replace(r'\setcounter{tocdepth}{1}',r'\setcounter{tocdepth}{1}')
    co='';n=0
    for nm,l in C:
        t='' if nm.startswith('Those') else ('for ' if nm=='Educators' else '')
        head='Common of %s'%(nm[0].lower()+nm[1:] if nm.startswith('The ') else nm) if not nm in('Religious','Those Who Practiced Works of Mercy','Educators') else 'For '+nm
        first=True
        for a,b,m,ref,g,k in l:
            v=[score(m,ref,g,a+(' (%s)'%b if b else ''))]
            if not k:
                e=easter(m,g); assert not check(m,e),(e,check(m,e)); v.append(score(m,ref,e,'Easter Time'))
            assert not check(m,g),(nm,a,b,check(m,g)); n+=len(v)
            co+=('\\clearpage\\markright{%s}\n'%head if first else '\\par\\penalty0 ')+'\\begin{keep} '+(r'\section[%s]{%s}'%(head,head)+'\n ' if first else '')+'\n '.join(v)+' \\end{keep}\n'; first=False
    print('commons: scores',n)
    if EASTER is False:
        body='\\bookletcover{Gospel Canticle\\\\ Antiphons\\\\ {\\LARGE The Commons}}\n\\tableofcontents\n'+co.replace('\\clearpage\\markright','\\clearpage\\markboth{Commons}{}\\markright',1)+'\\bookletend\n\\end{document}\n'
        open(B+'Gospel_Canticle_Antiphons--Commons.tex','w',encoding='utf8').write(pre+body); sys.exit()
body='\\bookletcover{Gospel Canticle\\\\ Antiphons\\\\ for %s}\n\\tableofcontents\n'%('Easter Time' if EASTER else 'Lent')+part('Proper of Time',temp)+part('Proper of Saints',sa)+(part('Commons',co) if co else '')+'\\bookletend\n\\end{document}\n'
N='Gospel_Canticle_Antiphons--'+('Easter' if EASTER else 'Lent')+'.tex'
open(B+N,'w',encoding='utf8').write(pre+body)
