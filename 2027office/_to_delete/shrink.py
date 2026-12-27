import cv2,os,sys,time
from multiprocessing import Pool
cv2.setNumThreads(1)
A=os.path.expanduser('~/mnt/Dominican Liturgy/Graduale Claude/Antiphonarium/')
P={'R':A+'humbert-antiphonarium/img/R/','L':A+'humbert-antiphonarium-london/L/','S':A+'humbert-antiphonarium-salamanca/S/'}
if not os.path.isdir(P['L']): P['L']=A+'humbert-antiphonarium-london/img/L/';P['S']=A+'humbert-antiphonarium-salamanca/img/S/'
ids=open('ids.txt').read().split();T=time.time()
def go(a):
    q,i=a;o=f'im/{q}{i}.jpg'
    if os.path.exists(o) or time.time()-T>150: return 0
    m=cv2.imread(P[q]+q+i+'.webp')
    if m is None: return 0
    f=1500/m.shape[1]
    m=cv2.resize(m,(1500,round(m.shape[0]*f)),interpolation=cv2.INTER_CUBIC if f>1 else cv2.INTER_AREA)
    cv2.imwrite(o,m,[1,88]);return 1
if __name__=='__main__':
    with Pool(4) as p: print(sum(p.imap_unordered(go,[(q,i) for i in ids for q in 'RLS'],4)),len(os.listdir('im')),time.time()-T)
