import re,os,sys,glob
S=sys.argv[1]
def ed(f,*rs):
    p=f'{S}/{f}'
    if not os.path.exists(p): print('-- absent',f);return
    raw=open(p,'rb').read();bom=raw[:3]==b'\xef\xbb\xbf';t=o=raw.decode('utf-8-sig')
    for a,b,n in rs:
        t,k=re.subn(a,b,t)
        if k!=n and n>=0: print('!! COUNT',f,a,k,'want',n)
    if t!=o:
        d=os.path.dirname(p)+'/backup';os.makedirs(d,exist_ok=True)
        bk=d+'/'+re.sub(r'(\.\w+)$',r'-before-review\1',os.path.basename(p))
        if not os.path.exists(bk): open(bk,'wb').write(raw)
        open(p,'wb').write((b'\xef\xbb\xbf' if bom else b'')+t.encode())
        for x,y in zip(o.split('\n'),t.split('\n')):
            if x!=y: print(f'{os.path.basename(f)[:44]}: …{y[:150]}')
c='chants/'
ed(c+'english--rb--into_your_hands_alleluia.gabc',(r'%%\s*\nIn\(f\)to',r'%%\n(c4) In(f)to',1))
ed('varia/or-compline-2-monday.tex',(r'seed\(h\)s\(h\)','seeds(h)',1),(r'labors\(h\)','la(h)bors(h)',1))
for d in ('advent','ferial','sunday--first-vespers','sunday--second-vespers'):
    ed(c+f'hy--te_lucis--{d}.english.gabc',(r' Our\(',' our(',1),(r'(ac\([^)]*\))cust(\([^)]*\))omed',r'\1cus\2tomed',1),(r'\bSpi(\([^)]*\))rit',r'Spir\1it',1))
for f in ('hy--te_lucis--christmas.english','hy--te_lucis--christmas.english--doxologies'):
    ed(c+f+'.gabc',(r'\bSpi(\([^)]*\))rit',r'Spir\1it',2))
ed(c+'hy--christe_qui_lux.english.gabc',(r'In\(h\) You,','In(h) you,',1),(r'O\(g\) Lord\(h\) we','O(g) Lord,(h) we',1),(r'For\(g\)e\(h\)ver\(',r'For(g)ev(h)er(',1),(r'\b([Ss])pi(\([^)]*\))rit',r'\1pir\2it',-1))
ed(c+'hy--iesu_nostra_redemptio.english.gabc',(r'Tri\(g\)umph\(gh\)ant','Tri(g)um(gh)phant',1),(r'A\(g\)ri\(hj\)sen','A(g)ris(hj)en',1),(r' e\(gh\)ver\(',' ev(gh)er(',1),(r' e\(e!fg\)ver\(',' ev(e!fg)er(',1),(r'\b([Ss])pi(\([^)]*\))rit',r'\1pir\2it',-1))
ed('varia/final_antiphons--english.tex',(r'Light of the church','Light of the Church',1))
ed('varia/responsories--th-fr.tex',(r'Triduum: [^\n]*\n\n','',1))
ed('varia/appendix--responsories--thursday_friday.tex',(r'Triduo paschali: [^\n]*\n\n','',1))
for d in ('saturday','sunday'):
    ed(f'varia/responsories--{d}.tex',(r'\{This is the day \(Responsorium\)\}, or','{This is the day (Responsory)} or',1))
    ed(f'varia/canticles--{d}.tex',(r'\nAscension: ',r'\nAscension until Pentecost: ',1),(r'\nFeasts of the Blessed',r'\nSolemnities and Feasts of the Blessed',1))
ed('varia/canticles--weekdays.tex',(r'\nAscension: ',r'\nAscension until Pentecost: ',1))
for d in ('after_first_vespers','after_second_vespers','weekdays'):
    ed(f'varia/appendix--canticles--{d}.tex',(r'In Ascensione Domini:','Ab Ascensione Domini usque ad Pentecosten:',1),*(((r'In festis Beatæ','In sollemnitatibus et festis Beatæ',1),) if d!='weekdays' else ()))
ed('varia/appendix--hymns--saturday_and_sunday.tex',(r'^Adventu:','Tempore Adventus:',1))
ed(c+'an--ne_intres_in--dominican-adapted.gabc',(r'ín\(gh\)tres','in(gh)tres',1))
ed(c+'hy--christe_qui_lux.gabc',(r'4\. O\(fg\)cu','4. Ó(fg)cu',1))
ed(c+'an--ecce_completa--dominican.gabc',(r' An\(f\)ge',' Án(f)ge',1))
ed(c+'an--alma_redemptoris--simple.gabc',(r'lo :\(j\)','lo:(j)',1))
for m in ('3a','4E','5','7a','8G','8c'):
    ed(c+f'nunc_dimittis{m}.gabc',(r'Is(\([^)]*\))ra(\([^)]*\))\{ë\}l',r'Ís\1ra\2el',1))
ed(c+'misc.litaniae.bmv.tex',(r'(\\begin\{multicols\}\{2\}\n)(\n\\noindent Sedes)',r'\1\\raggedcolumns\n\2',1))
