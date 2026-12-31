#!/usr/bin/env python3
"""Build the modern-notation edition of the Compline book, with the Nunc dimittis note by note, as in the chant.

    python3 build_compline.py
    python3 build_compline.py --chart     also the version with the canticles in chart form

Reads   ../Compline-book.tex, ../chants/, ../psalms/, ../varia/ (and the Hymnal's chant and modern-notation files, for keys and drawing commands)
Writes  ../Compline-book--Modern-Notation.tex, ...--scores.tex, .pdf
        (the previous versions are copied to ../backup/ first)
Page breaks and spacing that differ from the chant edition are in compline_layout.py.
Needs   Python 3 and a TeX installation with LuaLaTeX, Gregorio and the lilyglyphs package.
"""
import os,re,shutil,subprocess,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); BOOK=os.path.dirname(HERE); WORK=os.path.join(HERE,'work-compline'); N='Compline-book--Modern-Notation'; JOBS=(N,N+'--chart-canticles') if '--chart' in sys.argv else (N,)
os.environ['PATH']=os.environ.get('PATH','')+os.pathsep+'/Library/TeX/texbin'; os.environ['TEXINPUTS']=os.pathsep.join(['.',BOOK,os.environ.get('TEXINPUTS','')])
def stop(m): print('\nSTOPPED: '+m+'\nThe book in your folder has not been changed.'); sys.exit(1)
def say(m): print(time.strftime('%H:%M:%S ')+m,flush=True)
def python(s):
    r=subprocess.run([sys.executable,os.path.join(HERE,s)],cwd=WORK,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    if r.returncode: stop('%s:\n%s'%(s,r.stdout[-1500:]))
    return r.stdout
if not shutil.which('lualatex'): stop('LuaLaTeX was not found.')
os.makedirs(WORK,exist_ok=True); os.makedirs(os.path.join(BOOK,'backup'),exist_ok=True)
say('Setting the chants'); python('compline.py')
say('Checking every note and word against the GABC files'); print('  '+python('compline_check.py').strip().split('\n')[-1])
pages={}
for j in JOBS:
    say('Typesetting '+j)
    for i in range(3):
        log=os.path.join(WORK,j+'.log')
        if os.path.exists(log): os.remove(log)
        pre=os.environ.get('COMPLINE_TEX_PREFIX','')
        subprocess.run(['lualatex','-interaction=nonstopmode','-jobname='+j,pre+'\\input{%s}'%j],cwd=WORK,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for x in os.listdir(WORK):
            if x.endswith('.idx'): subprocess.run(['makeindex','-q',x],cwd=WORK,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if not os.path.exists(log): stop('LuaLaTeX did not run.')
    l=open(log,encoding='utf-8',errors='replace').read(); e=re.findall(r'(?m)^! .*(?:\n.*){0,3}',l)
    if e: stop('LuaLaTeX reported an error (full log: modern-notation-builder/work-compline/%s.log):\n%s'%(j,e[0]))
    m=re.search(r'\((\d+)\s+pages',l); pages[j]=m[1] if m else '?'
stamp=time.strftime('%Y-%m-%d-%H%M%S')
for f in [N+'--scores.tex']+[j+x for j in JOBS for x in ('.tex','.pdf')]:
    old=os.path.join(BOOK,f); a,b=os.path.splitext(f)
    if os.path.exists(old): shutil.copyfile(old,os.path.join(BOOK,'backup','%s.%s%s'%(a,stamp,b)))
    shutil.copyfile(os.path.join(WORK,f),old)
say('Done: '+'; '.join('%s, %s pages'%(j,p) for j,p in pages.items()))
