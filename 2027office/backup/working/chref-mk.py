import json,re,sys
TK=re.compile(r'((?:<[^>]*>|[^()])*)\(([^)]*)\)'); A=json.load(open('/'.join([__import__('os').path.expanduser('~'),'mnt/2027office/backup/working/acc.json']))); D=json.load(open('chref.json')); src='/'.join([__import__('os').path.expanduser('~'),'gen/cat/'])
WD=float(sys.argv[1]); names=[];WW=[]
s=open(src+'cat.tex',encoding='utf-8').read(); pre=s[:s.index('\\begin{document}')]
pre=re.sub(r'(?m)^\\usepackage\[inner=0\.5in.*$',r'\\usepackage[left=20pt,right=20pt,top=20pt,bottom=20pt,papersize={%.1fpt,560pt},head=0pt,headheight=0pt,headsep=0pt,foot=0pt]{geometry}'%(480),pre,1)
b='\\begin{document}\\pagestyle{empty}\\gresetinitiallines{0}\\gresetlastline{justified}\\grechangedim{spacelinestext}{-0.12cm}{scalable}\\grechangedim{spacebeneathtext}{0cm}{scalable}\\grechangedim{spaceabovelines}{0.12cm}{scalable}\\grechangedim{baselineskip}{1cm}{scalable}\n'.replace('\\grechangedim{baselineskip}{1cm}{scalable}','')
for k,x in enumerate(A):
    n=x['name']
    if n in D: body=D[n]
    else:
        g=open(src+'m%s.gabc'%n.split()[1],encoding='utf-8').read().split('%%')[-1]; body=' '.join('(%s)'%re.sub(r'\s','',q) for _,q in TK.findall(g))
    # lines end at the divisions of the melody
    G=re.findall(r'\(([^)]*)\)',body); clef=G[0]; U=[];c=[]
    for q in G[1:]:
        c.append(q)
        if q[:1] in ';:,': U.append(c); c=[]
    if c: U.append(c)
    wd=lambda u:sum(8 if q[:1] in ';:,' else 12.3+5*(len(re.findall('[a-mA-M]',re.sub('[a-m][xXyY]','',q)))-1)+(6 if re.search('[xXyY]',q) else 0) for q in u)
    # the same number of phrases to a line; the Amen stays with the line before it
    if len(U)>2: U=U[:-2]+[U[-2]+U[-1]]
    # half-lines that belong together are kept together
    fl=[bool(q[9]) or q[5]=='::' for q in x['mel'] if q[5]]
    if len(fl)==len(U):
        V=[];c=[]
        for u,f in zip(U,fl):
            c=c+u
            if f: V.append(c); c=[]
        U=V+([c] if c else [])
    else: print('??',x['name'],len(fl),len(U))
    from plan import plan
    w=[wd(u) for u in U]; n=len(U); br=[u[-1] if u[-1][:1] in ';:,' else '' for u in U]; br=['::' if q[:2]=='::' else q[:1] for q in br]; br[-1]='::'
    best=None
    for W1 in (WD,430):
        cc=plan(br,lambda a,b:sum(w[a:b])<=W1-30,lambda a,b:sum(w[a:b])/W1)
        if best is None or len(cc)<len(best[0]): best=(cc,W1)
        if len(cc)<=3: break
    cc,W1=best
    LN=[U[a:z] for a,z in zip(cc,cc[1:])]; WW.append(W1); print(x['name'].replace('Melody ',''),W1,''.join(str(b-a) for a,b in zip(cc,cc[1:])),end=' | ')
    body='(%s) '%clef+' (z) '.join(' '.join('(%s)'%q for u in l for q in u) for l in LN)
    open('r%d.gabc'%k,'w').write('name: r;\n%%\n'+body+'\n'); names.append(x["name"])
    b+='{\\hsize=%.1fpt\\linewidth=\\hsize\\textwidth=\\hsize\\noindent\\gregorioscore{r%d}\\par}\\clearpage\n'%(W1,k)
open('chref.tex','w',encoding='utf-8').write(pre+b+'\\end{document}'); json.dump([names,WW],open('names.json','w'))
