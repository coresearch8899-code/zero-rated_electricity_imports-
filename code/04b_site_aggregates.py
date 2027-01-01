"""Author only: reduces the private site records to the yearly totals and statistical results printed in the article (data/site_aggregates.json).
Needs data/private/hospital_hourly.csv and data/private/pv_profiles.csv, which the hospital and the plant owner do not allow to be published. Run after 01_analysis.py."""
import os,json,numpy as np,pandas as pd,statsmodels.api as sm
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=R+'/data/';V_=D+'private/';O=R+'/results/'
HS=json.load(open(O+'results.json'))['hongsa_stack_t_per_MWh'];out={}
H=pd.read_csv(V_+'hospital_hourly.csv',parse_dates=['time']).set_index('time')
# yearly totals in MWh: missing hours filled by the month-by-hour mean of the same year
g=[H.index.year,H.index.month,H.index.hour];Hf=H.fillna(H.groupby(g).transform('mean'));T=Hf.groupby(Hf.index.year).sum()/1e3;ms=H.load.isna().groupby(H.index.year).mean()
out['yearly_mwh']={str(y):dict(load=round(float(T['load'][y]),1),pv=round(float(T.pv[y]),1),purchase=round(float(T.imp[y]),1),missing_share=round(float(ms[y]),3)) for y in (2024,2025)}
# hourly matching of the uncounted term, g/kWh of supply
h=pd.read_csv(D+'hourly_flows.csv',parse_dates=['time']).set_index('time');h['lao']=h.residual+h.li;h['sup']=h.gen+h.hs+h['lao']+h.mi;h['add']=h.hs*HS*1e3/h.sup
J=h.join(H,how='inner').dropna(subset=['add','imp']);out['match']=dict(n=len(J),flat=round(float(J['add'].mean()),1),purchase=round(float((J.imp*J['add']).sum()/J.imp.sum()),1))
# PV-weighted response of supply
P=pd.read_csv(V_+'pv_profiles.csv').set_index(['month','hour']);f=h.asfreq('h');V=['gen','hs','lao'];mar={}
def fit(d,wt):
    d=d.assign(w=wt).dropna();d=d[d.w>.02]
    return {v:[float(x) for x in (lambda m:(m.params[1],m.bse[1]))(sm.WLS(d[v].values,sm.add_constant(d.dem.values),weights=d.w.values).fit(cov_type='HAC',cov_kwds={'maxlags':168}))] for v in V}|{'n':len(d)}
key=lambda idx,c:P[c].reindex(pd.MultiIndex.from_arrays([idx.month,idx.hour])).values
for c in P:
    for nm,d,k in (('hour_diff',f[['dem']+V].diff(),1),('day_diff',f[['dem']+V].diff(24),24)):
        mar[c+'|'+nm]=fit(d,key(d.index,c))
    d=f[['dem']+V].diff(24);mar[c+'|day_diff_shift1h']=fit(d,key(d.index-pd.Timedelta('1h'),c))
out['marginal']={k:{v:([round(x,6) for x in q] if isinstance(q,list) else q) for v,q in m.items()} for k,m in mar.items()}
json.dump(out,open(D+'site_aggregates.json','w'),indent=1);print('data/site_aggregates.json written')
