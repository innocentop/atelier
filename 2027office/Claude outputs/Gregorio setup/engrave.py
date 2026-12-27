"""engrave.py OUT.pdf FILE.gabc ...   Gregorio 6.2.0 (or GREG=6.1.0), Greciliae op, Minion Pro, preamble of the Compline book.
Soft flats and naturals (X, Y) go to Gregorio exactly as written; it is 6.1+ that understands them."""
import sys,os,re,subprocess,shutil
G=os.path.expanduser('~/greg');P=os.path.expanduser('~/mnt/2027office/Compline-antiphons-responsories-test.tex')
def pre():
    t=open(P,encoding='utf-8').read().split('\\begin{document}')[0]
    return re.sub(r'\\hypersetup\{pdftitle=.*','',t)
def ann(g):
    m=re.search(r'^mode:\s*(\d)',g,re.M);R=['','I','II','III','IV','V','VI','VII','VIII'];return R[int(m[1])] if m and int(m[1])<9 else ''
def body(fs,above='0.5cm'):
    o=[]
    for f in fs:
        g=open(f,encoding='utf-8-sig').read();n=re.sub(r'[^A-Za-z0-9_-]','_',os.path.basename(f)[:-5]);h,b=(g.split('%%',1)+[''])[:2] if '%%' in g else ('',g)
        com=re.search(r'^commentary:\s*(.*?);',h,re.M);open(n+'.gabc','w').write(g)
        o.append('\\gresetinitiallines{1}\\gresetlyriccentering{vowel}\\grechangedim{spaceabovelines}{%s}{scalable}\\greannotation{%s}%s\\gregorioscore{%s}'%(above,ann(h),'\\grecommentary{%s}'%com[1].replace('&','\\&') if com and com[1] else '',n))
    return '\n\n\\bigskip\n\n'.join(o)
def run(out,fs,wd):
    os.makedirs(wd,exist_ok=True);fs=[os.path.abspath(f) for f in fs];out=os.path.abspath(out);os.chdir(wd)
    open('p.tex','w').write(pre()+'\\begin{document}\\pagestyle{empty}\n'+body(fs)+'\n\\end{document}\n')
    for k in range(3):
        r=subprocess.run(['luahbtex','--shell-escape','--interaction=nonstopmode','--fmt=lualatex','--progname=lualatex','p.tex'],capture_output=True,text=True,errors='replace',stdin=subprocess.DEVNULL)
        L=open('p.log',errors='replace').read()
        if 'Rerun to fix' not in L and 'Rerun' not in L: break
    E=re.findall(r'^! .*|^.*Module gregoriotex (?:Error|Warning).*|^.*gregorio.*error.*',L,re.M|re.I);print(k+1,'runs',E[:12]);print(re.findall(r'gregorio-6_\d_0|v6\.\d\.0',L)[:3])
    if os.path.exists('p.pdf'): shutil.copy(p:='p.pdf',out)
if __name__=='__main__': run(sys.argv[1],sys.argv[2:],os.path.expanduser('~/greg/t/'+os.environ.get('GREG','x')))
