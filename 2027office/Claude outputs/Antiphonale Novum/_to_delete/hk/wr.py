import json,os,hashlib,shutil,difflib,subprocess,sys
C=os.path.expanduser('~/mnt/2027office/chants/');K=C+'backup/2026-12-27 before Graduale conventions/';D=json.load(open(sys.argv[1]));T=os.path.expanduser('~/hkt/');os.makedirs(T,exist_ok=True)
md=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()
ch=[f for f,(m,t) in D.items() if md(C+f)!=m];print('changed meanwhile',ch)
fail=[]
for f,(m,t) in D.items():
    open(T+f,'w',encoding='utf-8',newline='').write(t);r=subprocess.run([os.path.expanduser('~/greg/bin-6.2.0/gregorio'),'-W','-o',T+'x.gtex',T+f],capture_output=True,text=True,errors='replace')
    if r.returncode or 'error' in r.stderr.lower(): fail.append((f,r.stderr[:120]))
print('gregorio fails',fail)
if fail or ch or len(sys.argv)<3: sys.exit()
os.makedirs(K);log=[]
for f in D: shutil.copy2(C+f,K+f);assert md(K+f)==D[f][0]
for f,(m,t) in D.items():
    o=open(C+f,encoding='utf-8-sig',newline='').read();open(C+f,'w',encoding='utf-8',newline='').write(t)
    log+=['=== '+f]+[l.rstrip('\r') for l in difflib.unified_diff(o.split('\n'),t.split('\n'),lineterm='',n=0) if l[:2] not in('--','++','@@')]
open(K+'changes, line by line.txt','w').write('\n'.join(log));print('written',len(D),sum(open(C+f,encoding='utf-8',newline='').read()==D[f][1] for f in D))
