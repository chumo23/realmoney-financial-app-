"""Published Franke-Westerhoff (2012) DCA-HPM market, compared with FIN-01 test values."""
import json
import numpy as np
from scipy.stats import kurtosis

from capitalworld_sim import market
PHI,CHI,A0,AN,AP,SF,SC,MU=.12,1.5,-.327,1.79,18.43,.758,2.087,.01
def sim(T,paths,seed,p0=0.,burn=1000):
    r=np.random.default_rng(seed);p=np.full(paths,p0);q=p.copy();nf=np.full(paths,.5);R=np.empty((T,paths));L=np.empty((T,paths))
    for t in range(-burn,T):
        df=-PHI*p+SF*r.normal(size=paths);dc=CHI*(p-q)+SC*r.normal(size=paths)
        new=p+MU*(nf*df+(1-nf)*dc);a=AN*(2*nf-1)+A0+AP*p**2
        nf=1/(1+np.exp(-a));q,p=p,new
        if t>=0:R[t]=p-q;L[t]=p
    return R,L
def ac(x,k):
    x=x-x.mean(0);return float(((x[k:]*x[:-k]).mean(0)/x.var(0)).mean())
def describe(R):
    s=np.sort(abs(R),0)[::-1];k=len(R)//20
    return dict(daily_vol=float(R.std()),kurt=float(np.median(kurtosis(R,0))),ret_ac1=ac(R,1),
      abs_ac={j:round(ac(abs(R),j),3) for j in(1,20,100)},hill=float(np.median(1/np.log(s[:k]/s[k]).mean(0))))
R,L=sim(5000,300,1);out={'FW published':describe(R),'max |log mispricing|':float(abs(L).max())}
G,_=market.simulate(market.MarketParams(.0002,.03,.09,.9,1e-4,7.),5000,300,1);out['FIN-01 test values']=describe(np.log1p(G))
for p0 in(.5,1,2,5):
    R2,L2=sim(1000,300,2,p0,0)
    out[f'start {p0}']=dict(finite=bool(np.isfinite(L2).all()),biggest_daily=float(abs(R2).max()),median_gap_after_1000=float(np.median(abs(L2[-1]))))
print(json.dumps(out,indent=1))
