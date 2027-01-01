"""Trend-reversal condition, omission index, TGO corporate factor, fuel/generation cross-check, response by year and season. Run after 01 and 05."""
import os,json,numpy as np,pandas as pd,statsmodels.api as sm
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=R+'/data/';O=R+'/results/'
a=pd.read_csv(D+'annual_inputs.csv').set_index('year');A=pd.read_csv(O+'accounting_rules.csv').set_index('year');U=pd.read_csv(O+'factors_sold.csv').set_index('year');L=pd.read_csv(O+'lifecycle.csv').pivot(index='year',columns='metric',values='median')
r=json.load(open(O+'results.json'));HS=r['hongsa_stack_t_per_MWh'];lo,hi=r['stack_intensity'][1:];out={}
x=a.hongsa_twh/a.supply_twh;F0=A.zero_rated;Fd=A.domestic
# 1. reversal: dF_src=dF0+e*dx>0 with dF0<0  <=>  e>-dF0/dx
T=pd.DataFrame({'dF0':F0-F0[2014],'dx':x-x[2014]}).loc[2016:];T['threshold']=-T.dF0/T.dx;T['dFsrc']=T.dF0+HS*T.dx;T['dFsrc_lo']=T.dF0+lo*T.dx;T['dFsrc_hi']=T.dF0+hi*T.dx;T.to_csv(O+'reversal.csv')
rev=dict(threshold_2016=T.threshold[2016],stack_low95=lo,stack_min=90.9*3.6/.36/1e3,domestic_2014=Fd[2014],dilution_2014_16=-Fd[2014]*(x[2016]-x[2014]),dF0=T.dF0[2016],output_needed_twh=-T.dF0[2016]/HS*a.supply_twh[2016],output_2016=a.hongsa_twh[2016])
rng=np.random.default_rng(20270101);N=20000;e=rng.triangular(90.9,101,115,N)*3.6/rng.triangular(.31,.34,.36,N)/1e3;hs=rng.normal(1,.03,N);dom=rng.normal(1,.025,N)
rev['p_reversal']={int(y):float(((F0[y]-F0[2014])*dom+e*hs*x[y]>0).mean()) for y in T.index}
# errors in reported Thai emissions: common to both years (2.5%), specific to each year (0-5%), or both; the same 200,000 draws are used in every row
g2=np.random.default_rng(20270102);M=200000;e2=g2.triangular(90.9,101,115,M)*3.6/g2.triangular(.31,.34,.36,M)/1e3*g2.normal(1,.03,M);cm=1+.025*g2.normal(size=M);u14,u16=g2.normal(size=(2,M))
def change(sd,common): c=cm if common else 1.;return F0[2016]*c*(1+sd/100*u16)-F0[2014]*c*(1+sd/100*u14)+e2*x[2016]
er=[]
for sd in (0,.5,1,1.5,2,2.5,3,5):
    for lab_,co in (('year-specific only',False),('common 2.5% and year-specific',True)):
        v=change(sd,co);er.append(dict(year_specific_sd_pct=sd,errors=lab_,share_rise=(v>0).mean(),median=np.median(v),lo=np.percentile(v,2.5),hi=np.percentile(v,97.5)))
E=pd.DataFrame(er);E.to_csv(O+'reversal_errors.csv',index=False);print(E.round(4))
rev['sd_for_95pct']=float(min((s for s in np.arange(.5,2,.01) if (change(s,False)>0).mean()<.95)))
rev['lifecycle_change_2014_16']=float(L.lc[2016]/L.lc[2014]-1);rev['lifecycle_zero_change_2014_16']=float(L.zero_lc[2016]/L.zero_lc[2014]-1);out['reversal']=rev
# 2. omission index w=h/F_src = import share x relative intensity; equals the break-even solar share
m=a.imports_twh/a.supply_twh;W=pd.DataFrame({'omission':A.hidden/A.consumption,'import_share':m,'relative_intensity':(A.hongsa_mt/a.imports_twh)/A.consumption})
q=lambda v:np.percentile(v,[2.5,97.5])
for y in W.index:
    h=e*hs*x[y];W.loc[y,['lo','hi']]=q(h/(h+F0[y]*dom))
W.to_csv(O+'omission_index.csv');assert np.allclose(W.omission,W.import_share*W.relative_intensity);assert np.allclose(W.omission,U.breakeven_pv_share)
# 3. TGO corporate (CFO Scope 2) factors against sales-weighted model values of the base years
rows=[]
for s,t,pub,co2,cfp,up in((2016,2018,.4999,.4954,.5986,.0987),(2022,2024,.4750,np.nan,.5562,.0812)):
    w=a.sales_gwh.loc[s:t];g=lambda v:float((v.loc[s:t]*w).sum()/w.sum());k=a.supply_twh*1e3/a.sales_gwh;dm=U.zero/(1-m)
    rows.append(dict(period=f'{s}-{t}',tgo=pub,tgo_co2_only=co2,zero=g(U.zero),source=g(U.source),domestic=g(dm),position=(pub-g(U.zero))/(g(U.source)-g(U.zero)),tgo_total=cfp,tgo_upstream=up,lc_zero=g(L.zero_lc*k),lc_source=g(L.lc*k),model_upstream_thai=g(L.upstream*k)))
C=pd.DataFrame(rows).set_index('period');C.to_csv(O+'tgo_corporate.csv');print(C.T)
# 4. Hongsa: alternative estimates
cf=a.hongsa_twh.copy();h=pd.read_csv(D+'hourly_flows.csv',parse_dates=['time']).set_index('time');met=h.hs.groupby(h.index.year).mean()*[8.760,8.784]/1e3
cap=1.473*8.76*h.hs.mean()/1473
H=pd.DataFrame({'central':A.hongsa_mt,'fuel_default_ncv':a.overseas_coal_mt*11.9*.101,'constant_output':cap*HS,'metered':met*HS}).loc[2016:]
H.index.name='year';H.to_csv(O+'hongsa_crosscheck.csv');print(H.round(2));out['metered_twh']=met.to_dict()
eg=pd.read_csv(D+'egat_annual_reports.csv').pivot(index='year',columns='variable',values='value');b=(eg.ipp_coal_mt/eg.ipp_coal_gwh).dropna()
tot={y:(eg.all_ipp_coal_mt[y],eg.ipp_coal_gwh[y]) for y in (2017,2018,2019)};Y=a.hongsa_twh[2025]/eg.overseas_coal_mt[2025]
out['by_difference']={y:dict(total_mt=t,ipp_gwh=g,domestic_mt=b.mean()*g,overseas_mt=t-b.mean()*g,output=(t-b.mean()*g)*Y,output_lo=(t-b.max()*g)*Y,output_hi=(t-b.min()*g)*Y) for y,(t,g) in tot.items()};out['burn_kt_per_gwh']=[b.min()*1e3,b.mean()*1e3,b.max()*1e3]
def share(f):   # boundary share 2011-2025 with Hongsa emissions scaled by f
    h=A.hidden[2025]*f;d=F0[2025]-F0[2011];return -h/d
f=float((H.fuel_default_ncv/H.central).dropna().mean());out['fuel_case']=dict(ratio=f,mt2025=float(H.fuel_default_ncv[2025]),factor2025=float(F0[2025]+A.hidden[2025]*f),boundary_share=float(share(f)),omission=float(A.hidden[2025]*f/(F0[2025]+A.hidden[2025]*f)),implied_eff=3.6*Y/11.9)
# 5. response by year and season, and with temperature as instrument
h['lao']=h.residual+h.li;V=['gen','hs','lao'];fr=h.asfreq('h');d=fr[['dem']+V].diff(24);d['dT']=pd.read_csv(D+'temperature_hourly.csv',parse_dates=['time']).set_index('time').temp_c.diff(24)
out['temperature_hours']=len(pd.read_csv(D+'temperature_hourly.csv'));d=d.dropna();mo=d.index.month;S=np.select([np.isin(mo,[3,4,5]),np.isin(mo,[6,7,8,9,10])],['hot','wet'],'cool');G={'all':np.ones(len(d),bool),'2023':d.index.year==2023,'2024':d.index.year==2024,**{s:S==s for s in('hot','wet','cool')}}
HAC=dict(cov_type='HAC',cov_kwds={'maxlags':168});rows=[]
for k,g in G.items():
    z=d[g]
    for v in V:
        t=sm.OLS(z[v].values,sm.add_constant(z.dem.values)).fit(**HAC);rows.append(dict(sample=k,method='OLS',source=v,b=t.params[1],se=t.bse[1],n=len(z)))
D_=lambda v:pd.get_dummies(pd.Series(np.asarray(v)),drop_first=True).astype(float).values
one=np.ones(len(d));wk=D_(d.index.dayofweek);hr=D_(d.index.hour);ym=D_(d.index.year*100+d.index.month);mh=D_(d.index.month*100+d.index.hour)
# month-hour effects contain the hour effects; with year-month effects one calendar-month set is redundant, so least squares use a full-rank basis
def basis(X):
    q,rr=np.linalg.qr(X);return X[:,np.abs(np.diag(rr))>1e-8*np.abs(np.diag(rr)).max()]
SP={'day-of-week, hour':np.column_stack([one,wk,hr]),'day-of-week, hour, year-month':np.column_stack([one,wk,hr,ym]),'day-of-week, year-month, month-hour':basis(np.column_stack([one,wk,ym,mh]))}
def hac_se(P,u,L_=168):
    M_=np.linalg.inv(P.T@P);q_=P*u[:,None];Sg=q_.T@q_
    for j in range(1,L_+1): c=q_[j:].T@q_[:-j];Sg+=(1-j/(L_+1))*(c+c.T)
    return float(np.sqrt((M_@Sg@M_)[0,0]))
out['first_stage']={}
for k,X in SP.items():
    f1=sm.OLS(d.dem.values,np.column_stack([d.dT.values,X])).fit();se1=hac_se(np.column_stack([d.dT.values,X]),f1.resid);ft=f1.fittedvalues;out['first_stage'][k]=dict(F=float((f1.params[0]/se1)**2),mw_per_C=float(f1.params[0]),effects=X.shape[1])
    for v in V:
        P=np.column_stack([d.dem.values,X]);ols=sm.OLS(d[v].values,P).fit();rows.append(dict(sample='all',method='OLS, '+k,source=v,b=ols.params[0],se=hac_se(P,ols.resid),n=len(d)))
    for v in V:
        P=np.column_stack([ft,X]);s=sm.OLS(d[v].values,P).fit();u=d[v].values-np.column_stack([d.dem.values,X])@s.params   # 2SLS residuals
        rows.append(dict(sample='all',method='IV, '+k,source=v,b=s.params[0],se=hac_se(P,u),n=len(d)))
B=pd.DataFrame(rows);B.to_csv(O+'response_robustness.csv',index=False);print((B.assign(s=(B.b*100).round(2).astype(str)+' ('+(B.se*100).round(2).astype(str)+')').pivot_table(index=['method','sample'],columns='source',values='s',aggfunc='first')))
json.dump(out,open(O+'robustness.json','w'),indent=1,default=float);print(json.dumps(out,indent=1,default=float));print(T.round(4));print(W.round(4))
