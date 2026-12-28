#!/usr/bin/env python3
"""Build the modern-notation edition of the Hymnal for the Divine Office.

    python3 build.py            rebuild the book
    python3 build.py --settle   also work out again which hymns to open over two pages (slower)

Reads   ../Hymnal-Divine-Office-2027--Chant-Notation.tex, ../hymnal-catalog.lua and ../chants/
Writes  ../Hymnal-Divine-Office-2027--Modern-Notation.tex and .pdf
        (the previous versions are copied to ../backup/ first)
Needs   Python 3 and a TeX installation with LuaLaTeX and the lilyglyphs package.
"""
import json,os,re,shutil,subprocess,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); BOOK=os.path.dirname(HERE); WORK=os.path.join(HERE,'work')
NAME='Hymnal-Divine-Office-2027--Modern-Notation'
os.environ['PATH']=os.environ.get('PATH','')+os.pathsep+'/Library/TeX/texbin'
os.environ['TEXINPUTS']=os.pathsep.join(['.',BOOK,os.environ.get('TEXINPUTS','')])   # pictures are found in the book's folder
def stop(m): print('\nSTOPPED: '+m+'\nThe book in your folder has not been changed.'); sys.exit(1)
def say(m): print(time.strftime('%H:%M:%S ')+m,flush=True)
def python(script,*a):
    r=subprocess.run([sys.executable,os.path.join(HERE,script),*a],cwd=WORK,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    if r.returncode: stop('%s failed:\n%s'%(script,r.stdout[-1500:]))
    return r.stdout
def read(f): return open(os.path.join(WORK,f),encoding='utf-8',errors='replace').read()
def tex(job):
    log=os.path.join(WORK,job+'.log'); t0=os.path.getmtime(log) if os.path.exists(log) else 0
    subprocess.run(['lualatex','-shell-escape','-interaction=nonstopmode',job+'.tex'],cwd=WORK,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if not os.path.exists(log) or os.path.getmtime(log)==t0: stop('LuaLaTeX did not run.')
    l=read(job+'.log'); e=re.findall(r'(?m)^! .*(?:\n.*){0,3}',l)
    if e: stop('LuaLaTeX reported an error (full log: modern-notation-builder/work/%s.log):\n%s'%(job,e[0]))
    if not re.search(r'Output\s+written\s+on',l): stop('LuaLaTeX made no PDF; see modern-notation-builder/work/%s.log'%job)
    return l
def store(name,v): json.dump(v,open(os.path.join(WORK,name),'w'))
def layout():
    """engrave and typeset once -> blank pages, page of each hymn, layout of each hymn"""
    python('modern.py'); l=tex('mn')
    return [(int(a),int(b)) for a,b in re.findall(r'BLANK (\d+) (\d+)',l)],{int(a):int(b) for a,b in re.findall(r'HYMN (\d+) (\d+)',l)},{int(k):v for k,v in json.loads(read('crowd.json')).items()}
def settle():
    """open a crowded hymn over two facing pages wherever a blank page would fall"""
    S=set(); store('spread.json',[])
    for i in range(12):
        B,H,C=layout(); say('  round %d: %d blank pages'%(i+1,len(B)))
        if not B: break
        n0=len(S)
        for p,n in (B[:1] if i>8 else B):
            m=n-1; cand=[]
            while m>0 and C[m][0]==1:
                if H[m]%2==0 and C[m][3]>=5 and H.get(m-1)!=H[m]: cand.append(((C[m][1]>=3,C[m][3],C[m][1],-(n-m)),m))
                m-=1
            if cand: S.add(max(cand)[1])
        store('spread.json',sorted(S))
        if len(S)==n0: break
    return B,H,C
def index():
    if os.path.exists(os.path.join(WORK,'hymns-index-modern.idx')):
        subprocess.run(['makeindex','-r','-s','hymns-index.ist','hymns-index-modern.idx'],cwd=WORK,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
if not shutil.which('lualatex'): stop('LuaLaTeX was not found.')
r=subprocess.run(['kpsewhich','emmentaler-20.otf'],stdout=subprocess.PIPE,text=True)
if not r.stdout.strip(): stop('the font emmentaler-20.otf was not found; install the TeX package “lilyglyphs”.')
os.makedirs(WORK,exist_ok=True); os.makedirs(os.path.join(BOOK,'backup'),exist_ok=True)
for f in('spread.json','tuck.json'): shutil.copyfile(os.path.join(HERE,f),os.path.join(WORK,f))
say('Measuring the headings'); python('modern.py','--probe'); tex('probe')
say('Setting the hymns'); B,H,C=layout()
if B or '--settle' in sys.argv: say('Arranging the pages'); B,H,C=settle()
say('Making the contents and index')
for i in range(3): index(); l=tex('mn')
say('Checking every note and word against the GABC files'); c=python('check.py').split('\n'); m=next((x for x in c if x.startswith('hymns with differences')),''); print('  '+m)
if not m.startswith('hymns with differences 0 '): stop('the new book does not agree with the GABC files:\n'+'\n'.join(c[:12]))
stamp=time.strftime('%Y-%m-%d-%H%M%S')
for new,ext in(('mn.tex','.tex'),('mn.pdf','.pdf')):
    old=os.path.join(BOOK,NAME+ext)
    if os.path.exists(old): shutil.copyfile(old,os.path.join(BOOK,'backup','%s.%s%s'%(NAME,stamp,ext)))
    shutil.copyfile(os.path.join(WORK,new),old)
shutil.copyfile(os.path.join(WORK,'spread.json'),os.path.join(HERE,'spread.json'))
p=re.search(r'Output\s+written\s+on.*?\((\d+)\s+pages',l,re.S)
say('Done: %d hymns, %s pages, %s'%(len(H),p[1] if p else '?','no blank pages' if not B else 'blank pages: '+', '.join(str(a) for a,_ in B)))
