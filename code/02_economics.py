"""Swap tests, break-even intensities, 2016 base-year check and leakage incentives. Writes results/swaps.csv, results/extra.json."""
import os,json,pandas as pd,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=R+'/results/'
a=pd.read_csv(R+'/data/annual_inputs.csv').set_index('year');A=pd.read_csv(O+'accounting_rules.csv').set_index('year');r=json.load(open(O+'results.json'));i=r['intensity2025'];G=a.supply_twh[2025]
S=[]
for n,dom,imp in(('Imported lignite replaces Thai gas',-i['gas'],i['hongsa']),('Imported lignite replaces Thai coal',-i['coal'],i['hongsa']),('Lao hydropower replaces Thai gas',-i['gas'],0),('Thai gas replaces imported lignite',i['gas'],-i['hongsa'])):
    S.append(dict(swap=n,reported_mt_per_twh=dom,actual_mt_per_twh=dom+imp,factor_change_g=dom/G*1000))
pd.DataFrame(S).to_csv(O+'swaps.csv',index=False)
x={}
h=a.hongsa_twh[2025]
x['close_hongsa_with_gas']=dict(reported_mt=h*i['gas'],actual_mt=h*(i['gas']-i['hongsa']),new_zero_factor=(a.co2_kt[2025]/1e3+h*i['gas'])/G,new_cons=(a.co2_kt[2025]/1e3+h*i['gas'])/G)
y0=2016;d0=A.zero_rated[2025]-A.zero_rated[y0];d1=A.consumption[2025]-A.consumption[y0];x['since2016']=dict(zero=d0,cons=d1,zero_pct=d0/A.zero_rated[y0],cons_pct=d1/A.consumption[y0],boundary=d0-d1)
d0=A.zero_rated[2016]-A.zero_rated[2014];d1=A.consumption[2016]-A.consumption[2014];x['2014to2016']=dict(zero=d0,cons=d1)
# wedge created by a domestic carbon price that skips imports (THB/kWh) and price at which it exceeds given cost gaps
x['wedge_per_100THB']=dict(gas=i['gas']*.1,coal=i['coal']*.1,hongsa=i['hongsa']*.1)
# year-by-year split of change in zero-rated factor: domestic efficiency/mix, clean imports (dilution), lignite imports (dilution)
s=(a.imports_twh/a.supply_twh);sh=a.hongsa_twh/a.supply_twh;f=A.domestic
def dc(y,z):
    # F = f(1-s_hyd-s_hon); symmetric (Shapley) split
    from itertools import permutations
    v0=dict(f=f[y],l=s[y]-sh[y],h=sh[y]);v1=dict(f=f[z],l=s[z]-sh[z],h=sh[z]);F=lambda v:v['f']*(1-v['l']-v['h']);out=dict(f=0,l=0,h=0)
    for p in permutations('flh'):
        v=dict(v0)
        for k in p:
            b=F(v);v[k]=v1[k];out[k]+=(F(v)-b)/6
    return out
x['shapley_2014_2025']=dc(2014,2025);x['shapley_2011_2025']=dc(2011,2025);x['shapley_2016_2025']=dc(2016,2025)
g=pd.read_csv(R+'/data/hourly_flows.csv',parse_dates=['time']).set_index('time');x['hongsa_cf']=float(g.hs.mean()/1473);x['hs_mean']=float(g.hs.mean());x['laohyd_mean']=float((g.residual+g.li).mean());x['hs_gwh']=g.hs.groupby(g.index.year).sum().div(1e3).to_dict();x['n_missing']=int(g.hs.isna().sum())
g['laohyd']=g.residual+g.li;g['sup']=g.gen+g.hs+g.laohyd+g.mi;g['add']=g.hs*1069.41/g.sup;x['month_add']=g['add'].groupby(g.index.month).mean().round(1).to_dict();x['neg_laohyd']=int((g.laohyd<0).sum());x['solar_vs_flat']=float((g['add']*(g.index.hour.isin(range(9,16)))).sum()/g.index.hour.isin(range(9,16)).sum())
x['test_0475']={y:dict(zero=a.co2_kt[y]/a.sales_gwh[y],source=(a.co2_kt[y]+A.hongsa_mt[y]*1e3)/a.sales_gwh[y]) for y in(2022,2023,2024,2025)}
t=pd.read_csv(O+'tgo_test.csv');x['mad']={k:float((t.tgo_use/t[k]-1).abs().mean()) for k in('zero_rated_per_sale','consumption_per_sale','domestic_per_domestic_sale')};x['mad']['gen_domestic']=float((t.tgo_generation/t.domestic-1).abs().mean());x['mad']['gen_zero']=float((t.tgo_generation/t.zero_rated_gen-1).abs().mean())
json.dump(x,open(O+'extra.json','w'),indent=1,default=float);print(json.dumps(x,indent=1,default=float));print(pd.DataFrame(S).round(3).to_string())
