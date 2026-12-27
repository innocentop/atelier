import json,io,os,base64,sys
from multiprocessing import Pool
from PIL import Image
B=os.path.expanduser('~/mnt/Dominican Liturgy/Graduale Claude/Antiphonarium/');D={'R':'humbert-antiphonarium/img/R/','L':'humbert-antiphonarium-london/L/','S':'humbert-antiphonarium-salamanca/S/'}
O=os.path.dirname(os.path.abspath(__file__));T=os.path.expanduser('~/edpk');os.makedirs(T,exist_ok=True)
def one(a):
    k,n=a;p=f'{T}/{k}{n:04d}.webp'
    if os.path.exists(p): return
    im=Image.open(f'{B}{D[k]}{k}{n:04d}.webp').convert('RGB');w=min(900,im.width)
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);im.save(p+'.t','WEBP',quality=42,method=4);os.rename(p+'.t',p)
N=json.load(open(O+'/need.json'))
if __name__=='__main__':
    L=[tuple(x) for h in N for x in N[h]]
    with Pool(4) as P:
        for i,_ in enumerate(P.imap_unordered(one,L,8)):
            if i%200==0: print(i,len(L),flush=True)
    miss=[];pk={};cur=[];sz=0;n=1
    def flush():
        global cur,sz,n
        if cur: json.dump(cur,open(f'{O}/ms{n:03d}.json','w'),separators=(',',':'));n+=1;cur=[];sz=0
    for h in N:
        for k,i in N[h]:
            b=base64.b64encode(open(f'{T}/{k}{i:04d}.webp','rb').read()).decode();cur.append([f'{k}{i:04d}',b]);sz+=len(b)
        pk[h]=n
        if sz>1500000: flush()
    flush();json.dump(pk,open(O+'/packs.json','w'));print('done',n-1)
