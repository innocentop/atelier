import itertools,functools
def plan(bars,fits,width,cmax=9):
    """cut n phrases into lines of (nearly) equal numbers of phrases; bars[i] ends phrase i. fits(a,b), width(a,b) for phrases a..b-1"""
    n=len(bars); heavy=any(b and b!=',' for b in bars[:-1]); wt={'::':0,':':0,';':.8,',':2.5,'':2}
    for c in range(min(n,cmax),0,-1):
        k=-(-n//c)
        if n>3 and k==1: continue
        if k>1 and c>n-(k-1)*1: continue
        B={(0,0):(0,[0])}
        for t in range(k):
            for z in range(1,n+1):
                for a in range(max(0,z-c),z):
                    if (t,a) not in B or not fits(a,z): continue
                    if z-a<c-1: continue
                    if c>1 and heavy and z<n and bars[z-1]==',': continue
                    q=(B[t,a][0]+(z-a)**2+(wt.get(bars[z-1],1) if z<n else 0)+.5*width(a,z)**2,B[t,a][1]+[z])
                    if (t+1,z) not in B or q<B[t+1,z]: B[t+1,z]=q
        if (k,n) in B: return B[k,n][1]
    return list(range(n+1))
