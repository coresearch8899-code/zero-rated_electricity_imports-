"""Carbon accounting of Thai electricity imports, 2011-2025. Reads processed inputs in ../data, writes ../results."""
import os,json,numpy as np,pandas as pd,statsmodels.api as sm
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=R+'/data/';O=R+'/results/';os.makedirs(O,exist_ok=True)
a=pd.read_csv(D+'annual_inputs.csv').set_index('year');res={}
Y=a.index;G=a.supply_twh;I=a.imports_twh;s=I/G
# ---------- 1. accounting rules, combustion CO2 only (kg/kWh)
HS=101.0*3.6/0.34/1000                         # t/MWh, central Hongsa stack intensity (IPCC 101 kg/GJ, 34% net efficiency)
A=pd.DataFrame({'import_share':s,'zero_rated':a.co2_kt/G/1e3,'domestic':a.co2_kt/(G-I)/1e3})
A['hongsa_mt']=a.hongsa_twh*HS
A['consumption']=(a.co2_kt/1e3+A.hongsa_mt)/G; A['hidden']=A.consumption-A.zero_rated
A['hidden_per_kwh_sold']=A.hongsa_mt/a.sales_gwh*1e3
A['eppo_published']=a.eppo_published
A.to_csv(O+'accounting_rules.csv');res['hongsa_stack_t_per_MWh']=HS
dec={}
for y0 in (2011,2014):
    d0=A.zero_rated[2025]-A.zero_rated[y0];d1=A.consumption[2025]-A.consumption[y0]
    dec[y0]=dict(zero_rated_change=d0,consumption_change=d1,boundary=d0-d1,boundary_share=(d0-d1)/d0,pct_zero=d0/A.zero_rated[y0],pct_cons=d1/A.consumption[y0])
res['trend']=dec
# ---------- 2. test of the published TGO factors
T=a[a.tgo_use.notna()];t=pd.DataFrame({'tgo_generation':T.tgo_generation,'domestic':A.domestic[T.index],'zero_rated_gen':A.zero_rated[T.index],
 'tgo_use':T.tgo_use,'zero_rated_per_sale':T.co2_kt/T.sales_gwh,'domestic_per_domestic_sale':T.co2_kt/(T.sales_gwh*(1-s[T.index])),
 'consumption_per_sale':(T.co2_kt+A.hongsa_mt[T.index]*1e3)/T.sales_gwh})
t.to_csv(O+'tgo_test.csv');res['tgo_dev']={'gen_vs_domestic':(t.tgo_generation/t.domestic-1).round(4).to_dict(),'use_vs_zero':(t.tgo_use/t.zero_rated_per_sale-1).round(4).to_dict(),'use_vs_domestic':(t.tgo_use/t.domestic_per_domestic_sale-1).round(4).to_dict(),'use_vs_cons':(t.tgo_use/t.consumption_per_sale-1).round(4).to_dict()}
# ---------- 3. life-cycle Monte Carlo (one draw of each factor applies to all years)
rng=np.random.default_rng(20261231);N=20000;tri=lambda l,m,h:rng.triangular(l,m,h,N)
P=dict(eta=tri(.31,.34,.36),ef_lig=tri(90.9,101,115),up_lig=tri(.8,1.7,5),up_coal=tri(8,16,24),up_pipe=tri(6,12,18),up_lng=tri(14,20,26),
 dom=rng.normal(1,.025,N),re=tri(20,50,120),hyd=tri(10,24,100),lao=np.exp(rng.normal(np.log(49),np.log(1.7),N)),hs_e=rng.normal(1,.03,N))
def run(P):
    out={}
    for y in Y:
        r=a.loc[y];E=r.co2_kt/1e3*P['dom'];hs=r.hongsa_twh*P['hs_e'];lao=r.imports_twh-hs
        gasPJ=r.co2_gas_kt/56.1;coalPJ=r.co2_coal_kt/98.0;lig=r.lignite_share
        up=gasPJ*(r.lng_share*P['up_lng']+(1-r.lng_share)*P['up_pipe'])/1e3+coalPJ*(lig*P['up_lig']+(1-lig)*P['up_coal'])/1e3
        ren=r.re_twh*P['re']/1e3+r.hydro_twh*P['hyd']/1e3
        hstack=hs*P['ef_lig']*3.6/P['eta']/1e3;hup=hs*P['up_lig']*3.6/P['eta']/1e3;lh=lao*P['lao']/1e3
        g=r.supply_twh;out[y]=dict(stack_hidden=hstack,import_lc=hstack+hup+lh,lao_hydro=lh,zero=E/g,cons=(E+hstack)/g,dom_lc=(E+up+ren)/(g-r.imports_twh),zero_lc=(E+up+ren)/g,lc=(E+up+ren+hstack+hup+lh)/g,upstream=up/g,import_int=(hstack+hup+lh)/r.imports_twh)
    return out
o=run(P);q=lambda x:[float(v) for v in np.percentile(np.broadcast_to(x,N),[50,2.5,97.5])]
rows=[{'year':y,'metric':k,**dict(zip(('median','lo','hi'),q(v)))} for y in Y for k,v in o[y].items()];pd.DataFrame(rows).to_csv(O+'lifecycle.csv',index=False)
res['mc_trend']={y0:{'stack_share':q(((o[2025]['zero']-o[y0]['zero'])-(o[2025]['cons']-o[y0]['cons']))/(o[2025]['zero']-o[y0]['zero'])),
 'lc_share':q(((o[2025]['zero_lc']-o[y0]['zero_lc'])-(o[2025]['lc']-o[y0]['lc']))/(o[2025]['zero_lc']-o[y0]['zero_lc'])),
 'lc_pct':q(o[2025]['lc']/o[y0]['lc']-1),'zero_lc_pct':q(o[2025]['zero_lc']/o[y0]['zero_lc']-1),'cons_pct':q(o[2025]['cons']/o[y0]['cons']-1)} for y0 in (2011,2014)}
res['cum_2016_2025']={'stack':q(sum(o[y]['stack_hidden'] for y in range(2016,2026))),'import_lc':q(sum(o[y]['import_lc'] for y in range(2016,2026)))}
res['stack_intensity']=q(P['ef_lig']*3.6/P['eta']/1e3)
target=o[2025]['lc'];res['rank_corr_lc2025']={k:float(pd.Series(v).corr(pd.Series(target),method='spearman')) for k,v in P.items()}
z=o[2025]['import_lc'];res['rank_corr_import2025']={k:float(pd.Series(v).corr(pd.Series(z),method='spearman')) for k,v in P.items()}
c={k:np.array([np.median(v)]) for k,v in P.items()};hi=dict(c);hi['lao']=np.array([133.]);res['lao_hydro_high133_lc2025']=float(run(hi)[2025]['lc'][0]);res['lc2025_central']=float(run(c)[2025]['lc'][0])
x=a.loc[2025];res['implied_ncv_GJ_t']=3.6*.943/.34
res['hongsa_check']={int(y):dict(fuel_mt=float(a.overseas_coal_mt[y]),by_eff=float(A.hongsa_mt[y]),by_ipcc_ncv=float(a.overseas_coal_mt[y]*11.9*.101)) for y in Y if a.overseas_coal_mt[y]==a.overseas_coal_mt[y]}
# ---------- 4. hourly imports, 2023-2024
h=pd.read_csv(D+'hourly_flows.csv',parse_dates=['time']).set_index('time')
h['laohyd']=h.residual+h.li;h['imp']=h.hs+h.laohyd+h.mi;h['sup']=h.gen+h.imp;h['add']=h.hs*HS*1000/h.sup;h['blend']=h.hs*HS*1000/h.imp
h.groupby(h.index.hour)[['dem','gen','hs','laohyd','add','blend']].mean().to_csv(O+'hourly_profile.csv')
res['hourly']=dict(n=int(h['add'].notna().sum()),mean=float(h['add'].mean()),p5=float(h['add'].quantile(.05)),p95=float(h['add'].quantile(.95)),blend_mean=float(h.hs.sum()*HS*1000/h.imp.sum()),blend_p5=float(h.blend.quantile(.05)),blend_p95=float(h.blend.quantile(.95)))
g=h.groupby(h.index.hour)['add'].mean();res['hourly']['max_hour']=[int(g.idxmax()),float(g.max())];res['hourly']['min_hour']=[int(g.idxmin()),float(g.min())]
f=h.asfreq('h');dx=f[['dem','gen','hs','laohyd']].diff().dropna();hr=pd.get_dummies(pd.Index(dx.index.hour*1),drop_first=True).astype(float).values
mar={}
for nm,dd,X in (('hour_diff',dx,None),('day_diff',f[['dem','gen','hs','laohyd']].diff(24).dropna(),None),('hour_diff_hourFE',dx,hr)):
    B=sm.add_constant(dd.dem.values/1e3) if X is None else np.column_stack([np.ones(len(dd)),dd.dem.values/1e3,X])
    mar[nm]={v:(lambda m:[float(m.params[1]/1e3),float(m.bse[1]/1e3)])(sm.OLS(dd[v].values,B).fit(cov_type='HAC',cov_kwds={'maxlags':168})) for v in ('gen','hs','laohyd')}
res['marginal']=mar
# monthly validation of the residual
v=pd.read_csv(D+'monthly_validation.csv');res['residual_check']=dict(r=float(v.residual_gwh.corr(v.dedicated_gwh)),mad=float((v.residual_gwh-v.dedicated_gwh).abs().mean()),sum_ratio=float(v.residual_gwh.sum()/v.dedicated_gwh.sum()),n=len(v))
# ---------- 5. carbon economics, 2025
hs,la=x.hongsa_twh,x.imports_twh-x.hongsa_twh;gi=x.co2_gas_kt/x.gas_twh/1e3;ci=x.co2_coal_kt/x.coal_twh/1e3;bl=hs*HS/x.imports_twh
e=[]
for p in (200,1000,2500):
    e.append(dict(price=p,unpriced_bn=hs*HS*p/1e3,per_kwh_sold=hs*HS*p/x.sales_gwh,dom_gas=gi*p/1e3,dom_coal=ci*p/1e3,hongsa=HS*p/1e3,blend=bl*p/1e3,hydro_overcharge_bn=la*bl*p/1e3,hongsa_undercharge=(HS-bl)*p/1e3))
pd.DataFrame(e).to_csv(O+'carbon_price.csv',index=False);res['intensity2025']=dict(gas=gi,coal=ci,hongsa=HS,blend=bl,blend_undercharge_share=1-bl/HS)
res['scope2_2025']=dict(hidden_per_kwh_sold=float(A.hidden_per_kwh_sold[2025]),relative_to_0475=float(A.hidden_per_kwh_sold[2025]/.475))
b=(x.co2_kt/1e3)/1e0;res['hongsa_vs_domestic_power_co2_2025']=float(A.hongsa_mt[2025]/b)
json.dump(res,open(O+'results.json','w'),indent=1,default=float);print(json.dumps(res,indent=1,default=float));print(A.round(4).to_string());print(t.round(4).to_string());print(pd.DataFrame(e).round(3).to_string())
L=pd.DataFrame(rows).pivot(index='year',columns='metric',values='median');print(L.round(3).to_string());print(pd.DataFrame(rows).query("metric in ['lc','zero_lc','import_int','import_lc','stack_hidden'] and year in [2011,2014,2016,2020,2025]").round(3).to_string())
