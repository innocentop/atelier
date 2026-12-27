import os
from fontTools.ttLib import TTFont
from fontTools.t1Lib import T1Font
from fontTools.pens.recordingPen import RecordingPen,DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
X=os.path.expanduser('~/mnt/texmf-dist/fonts/')
def ot(p,g=None,u=None):
    f=TTFont(p); gs=f.getGlyphSet(); g=g or f.getBestCmap()[u]; r=DecomposingRecordingPen(gs); gs[g].draw(r); b=BoundsPen(gs); gs[g].draw(b); return r.value,b.bounds,f['head'].unitsPerEm
def t1(p,code):
    f=T1Font(p); f.parse(); enc=f.font['Encoding']; g=enc[code]; gs=f.getGlyphSet(); r=RecordingPen(); gs[g].draw(r); b=BoundsPen(gs); gs[g].draw(b); return r.value,b.bounds,1000,g
E=ot(X+'opentype/public/lilyglyphs/emmentaler-20.otf','clefs.G'); F=ot(X+'opentype/public/gnu-freefont/FreeSerif.otf',u=0x1D11E); M=t1(X+'type1/public/musixtex-fonts/musix20.pfb',71)
print(E[1:],F[1:],M[1:])
def path(v,scale,dy=0,shear=0,x0=0):
    T=lambda p:'%.3f %.3f'%(((p[0]-x0)+shear*(p[1]+dy))*scale,(p[1]+dy)*scale)
    o='';c=None
    for op,a in v:
        if op=='moveTo': o+=T(a[0])+' m '; c=a[0]
        elif op=='lineTo': o+=T(a[0])+' l '; c=a[0]
        elif op=='curveTo': o+=' '.join(map(T,a))+' c '; c=a[-1]
        elif op=='qCurveTo': raise Exception
        elif op in('closePath','endPath'): o+='h '
    return '\\pdfextension literal{q '+o+'f Q}'
SP=4.7; k=4*SP/1000
OPT=[('Present (LilyPond’s Emmentaler)',path(E[0],k)),('A. MusiXTeX',path(M[0],k,x0=100)),('B. FreeSerif',path(F[0],k*1.535,dy=-291*0+(-635/1.535+291),x0=120)),('C. Present clef, made more upright',path(E[0],k,shear=.075)),('D. Present clef, fully upright',path(E[0],k,shear=.14))]
if __name__=='__main__':
    P=lambda x,y,b:'\\rlap{\\hskip%.2fpt\\raise%.2fpt\\hbox{%s}}'%(x,y,b)
    o=''
    for n,p in OPT:
        q=''.join(P(0,i*SP-.2,'\\vrule width 150pt height .4pt depth 0pt') for i in range(5))+P(2,SP,p)
        q+=''.join(P(30+14*i,d*SP/2,'\\choralglyph{%.2f}{noteheads.s2}'%(4*SP)) for i,d in enumerate([3,2,3,2,1,0,3,5]))
        o+='\\noindent %s\\par\\vskip 16pt\\noindent\\hbox to 0pt{%s\\hss}\\hskip 185pt\\hbox to 0pt{\\pdfextension save\\relax\\pdfextension setmatrix{2 0 0 2}\\hbox to 0pt{%s\\hss}\\pdfextension restore\\hss}\\par\\vskip 34pt\n'%(n,q,q.replace('width 150pt','width 60pt').split(P(30,3*SP/2,'')[:20])[0])
    s=open('dh2.tex').read(); s=s[:s.index('\\begin{document}')]
    open('cf.tex','w').write(s+'\\begin{document}\\pagestyle{empty}\n'+o+'\\end{document}')
