"""Split each NDVI series into crop cycles (descriptive; not used by the model)."""
import numpy as np
import pandas as pd
from scipy.signal import find_peaks, savgol_filter
from common import PROC

d=pd.read_csv(PROC/'ndvi_series_clean.csv',parse_dates=['date'])
curves={}
cyc=[]; curves={}
for pid,s in d.groupby('pivot'):
    s=s[(s.ndvi_suspect==0)&(s.NDVI_mean>=0)].set_index('date').NDVI_mean.sort_index()
    # retirer les chutes isolées (nuage, voile de sable)
    nb=pd.concat([s.shift(1),s.shift(-1)],axis=1).min(axis=1)
    s=s[~((nb-s)>0.15)]
    idx=pd.date_range('2019-09-01','2026-06-30')
    day=s.reindex(idx).interpolate(method='time',limit_area='inside').ffill().bfill()
    sm=pd.Series(savgol_filter(day.values,31,2),index=idx).clip(0,1)
    curves[pid]=(s,sm)
    v=sm.values
    pk,_=find_peaks(v,height=0.4,prominence=0.25,distance=75)
    for k,p in enumerate(pk):
        lo=pk[k-1] if k>0 else 0; hi=pk[k+1] if k+1<len(pk) else len(v)-1
        l=lo+np.argmin(v[lo:p+1]); r=p+np.argmin(v[p:hi+1])
        tl=v[l]+0.2*(v[p]-v[l]); tr=v[r]+0.2*(v[p]-v[r]); ts=v[r]+0.8*(v[p]-v[r])
        a=np.where(v[l:p+1]<=tl)[0]; b=np.where(v[p:r+1]<=tr)[0]; c=np.where(v[p:r+1]<=ts)[0]
        em=l+a[-1] if len(a) and v[l]<0.3 else None
        en=p+b[0] if len(b) and v[r]<0.3 else None
        se=p+c[0] if len(c) else None
        D=lambda i: None if i is None else idx[i]
        st,fi=D(em),D(en)
        obs=s[(st or idx[max(p-60,0)]):(fi or idx[min(p+60,len(v)-1)])].index
        gap=obs.to_series().diff().dt.days.max() if len(obs)>1 else 999
        m=idx[p].month
        typ='hiver' if m in (1,2,3,4,5) else ('automne' if m in (9,10,11,12) else 'ete')
        cyc.append(dict(pivot=pid,type=typ,saison=f"{idx[p].year-(idx[p].month<9)}/{idx[p].year+(idx[p].month>=9)}",
          levee=st,pic=idx[p],debut_senescence=D(se),fin_cycle=fi,ndvi_pic=round(float(v[p]),2),
          duree_j=(fi-st).days if st is not None and fi is not None else None,
          fiable=int(st is not None and fi is not None and gap<=30)))
c=pd.DataFrame(cyc)
c.columns=['pivot','type','season','green_up','peak','senescence_start','end','peak_ndvi','duration_days','reliable']
c['type']=c['type'].map({'hiver':'winter','automne':'autumn','ete':'summer'})
c.to_csv(PROC/'crop_cycles.csv',index=False,date_format='%Y-%m-%d')
print(len(c),'cycles,',int(c.reliable.sum()),'reliable')
