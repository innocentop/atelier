"""The accompaniment book's own engraving, as shapes for the melody catalogue page."""
import re,json,os,sys
B=os.path.expanduser('~/mnt/2027office/backup/working/'); sys.argv=['x',B+'acc.json']
s=open('accomp.py',encoding='utf-8').read(); s=s[:s.index("R=['','I',")]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("        o+='\\\\N{%s}{%s}'%(r1(x-NH/2),r1(y1(p)))","        o+='\\\\I{%d}{-1}\\\\N{%s}{%s}'%(i,r1(x-NH/2),r1(y1(p)))")
r("        o+=('\\\\N' if q['b'] else '\\\\H')+","        o+='\\\\I{%d}{%d}'%(q['i'],v)+('\\\\N' if q['b'] else '\\\\H')+")
r("    by=ty-(9 if WORDS else 5)-max(4*SP,hb*SP/2+4);" if "    by=ty-9-max" in s else "by=ty-(9 if WORDS else 5)-max(4*SP,hb*SP/2+4);","by=ty-(9 if WORDS else 5)-max(4*SP,hb*SP/2+4) if org else 0;")
r("    for i in range(5): o+=rule(0,by+i*SP-.2,width,.4)\n","    if org:\n     for i in range(5): o+=rule(0,by+i*SP-.2,width,.4)\n")
r("    o+=rule(-.4,by-.2,.6,4*SP-by+.4)+","    if org: o+=rule(-.4,by-.2,.6,4*SP-by+.4)+")
r("+'\\\\A{%s}{%s}{%s}'%(r1(19+z*4.9),r1(by+(P-2)*SP/2),g)","+('\\\\A{%s}{%s}{%s}'%(r1(19+z*4.9),r1(by+(P-2)*SP/2),g) if org else '')")
r("    lb=min([yb(q['p']) for q in V if q['v']]+[by])-7\n","    lb=min([yb(q['p']) for q in V if q['v']]+[by])-7 if org else ty-5\n")
# long phrases may need more than one break on a narrow page
i=s.index("        if system(ns,ph,m['org'][w]"); j=s.index("        for p in parts:")
s=s[:i]+'''        def cut(ph):
            if system(ns,ph,m['org'][w],m['syl'],key,measure=True)<=W: return [ph]
            best=None
            for z in range(3,len(ph)-2):
                a=ph[z-1];b=ph[z]
                if ns[a][2]==ns[b][2]: continue
                c=abs(z-len(ph)/2)-(6 if ns[a][5] else 0)+(5 if ns[b][2]<len(m['syl']) and not m['syl'][ns[b][2]][:1].isspace() else 0)
                if best is None or c<best[0]: best=(c,z)
            return cut(ph[:best[1]])+cut(ph[best[1]:]) if best else [ph]
        parts=cut(ph)
'''+s[j:]
exec(s.replace('WORDS=False','WORDS=True'))
A+=json.load(open(B+'acc-doh.json',encoding='utf-8'))     # versions from the Divine Office Hymnal, for the website only
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
H0=os.path.expanduser('~/mnt/'); MF=TTFont(H0+'texmf-dist/fonts/opentype/public/lilyglyphs/emmentaler-20.otf'); TF=TTFont(H0+'Fonts/MinionPro-Regular-Modified.otf'); cm=TF.getBestCmap()
GP={};paths=[]
def glyph(f,name,size):
    k=(id(f),name)
    if k not in GP:
        gs=f.getGlyphSet(); q=SVGPathPen(gs,lambda v:('%.2f'%v).rstrip('0').rstrip('.')); z=size/f['head'].unitsPerEm; gs[name].draw(TransformPen(q,(z,0,0,-z,0,0))); GP[k]=len(paths); paths.append(q.getCommands())
    return GP[k]
gc=re.search(r'newcommand\{\\gclef\}\{\\pdfextension literal\{q (.*?) [fF]\*? ?Q? ?\}',open(os.path.expanduser('~/gen/mock/mnt_.tex'),encoding='utf-8').read())[1]
tk=gc.split(); st=[]; d=''
for t in tk:
    if re.fullmatch(r'-?[\d.]+',t): st.append(float(t)); continue
    if t in 'mlc': d+={'m':'M','l':'L','c':'C'}[t]+' '.join('%.2f'%(-v if n%2 else v) for n,v in enumerate(st))
    elif t=='h': d+='Z'
    else: print('op',t)
    st=[]
GC=len(paths); paths.append(d)
def adv(c): return TF['hmtx'][cm[ord(c)]][0]/TF['head'].unitsPerEm*FS
MACRO=re.compile(r'\\(I|N|H|A|R|T|S|K)((?:\{(?:[^{}]|\{[^{}]*\})*\})+)')
n1=lambda v:round(v,1)
def shapes(x,nmel):
    tex,h=x; m=re.match(r'\\Y\{([^}]*)\}\{([^}]*)\}\{12\}\{(.*)\}$',tex,re.S); top=float(m[1]); o=dict(h=n1(h),w=0,u=[],r=[],p=[],n=[]); cur=None; Y=lambda y:n1(top-y); left=MACRO.sub('',m[3]); assert not left.strip(),left[:80]
    for q in MACRO.finditer(m[3]):
        a=re.findall(r'\{((?:[^{}]|\{[^{}]*\})*)\}',q[2]); k=q[1]
        if k=='I': cur=[int(a[0]),int(a[1])]; continue
        if k=='K':
            o['w']=float(a[0]); o['r']+=[[0,round(top-i*SP-.2,2),o['w'],.4] for i in range(5)]; o['u'].append([GC,1.9,Y(4.7)]); continue
        x0,y0=float(a[0]),float(a[1])
        if k in 'NH':
            g=glyph(MF,'noteheads.s2' if k=='N' else 'noteheads.s1',18.8); o['u'].append([g,n1(x0),Y(y0)]); i,v=cur; o['n'].append([1 if i>=nmel else 0,i-nmel if i>=nmel else i,v,len(o['u'])-1])
        elif k=='A': o['u'].append([glyph(MF,a[2],18.8),n1(x0),Y(y0)])
        elif k=='R': o['r'].append([n1(x0),round(top-y0-float(a[3]),2),float(a[2]),float(a[3])])
        elif k=='S': v=[float(z) for z in a[2].split()]; o['p'].append([n1(x0),Y(y0)]+[n1(-z if n%2 else z) for n,z in enumerate(v)])
        elif k=='T':
            if 'clefs.F' in a[2]: o['u'].append([glyph(MF,'clefs.F',18.8),n1(x0),Y(y0)]); continue
            t=a[2].replace('\\&','&').replace('\\%','%').replace('\\#','#'); assert '\\' not in t,t
            for c in t:
                if c!=' ': o['u'].append([glyph(TF,cm[ord(c)],FS),n1(x0),Y(y0)])
                x0+=adv(c)
    return o
S={};O={}
import io,contextlib
for m in A:
    if 'DOH' in m['name'] or not m['name'].startswith('Melody'): continue   # the version kept for comparison is added by the site
    n=m['name'].split()[-1]; S[n]=[];O[n]=[]; L=len(m['mel'])
    # an Amen on a line of its own is numbered from nought: mark it
    def go(mm,w):
        out=setting(mm,w); res=[shapes(x,L) for x in out]; seen=set()
        for q in res:
            ii=[z[1] for z in q['n'] if z[2]==-1 and not z[0]]
            if ii and set(ii)<=seen: 
                for z in q['n']: z[0]=1
            seen|=set(ii)
        got=sorted((z[0],z[1]) for q in res for z in q['n'] if z[2]==-1); assert got==[(0,i) for i in range(L)]+[(1,i) for i in range(len(m['am']))],(n,got[-6:])
        return res
    for W in(504.0,300.0):
        solo=dict(m,org=[[],[]],oam=[[],[]]); S[n].append(go(solo,0)); O[n].append([go(m,0),go(m,1)])
dump=lambda o,f:open(f,'w').write(json.dumps(o,separators=(',',':')))
dump(dict(paths=paths,m=S),'modern.json'); dump(O,'organ.json')
print(len(S),len(paths),os.path.getsize('modern.json'),os.path.getsize('organ.json'),max(q['w'] for x in S.values() for y in x for q in y))
