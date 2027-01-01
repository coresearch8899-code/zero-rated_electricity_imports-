"""Verification of reported numbers: compares the numbers printed in the manuscript and in Tables S1-S12 with results/ and data/. Exit code 1 if any differs by more than rounding.
This is not a reproduction of the study. Run run_all.py to recompute results/ from data/, and code/00_inputs.py to rebuild the national inputs from the raw files. Table S14 (sources) has no computed values. The values of the hospital and of the 702 kWp plant (Table 6 except the break-even share, Section 3.8, Table S13) are not public and are not checked here. Add -v to list all."""
import os,sys,json,pandas as pd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=R+'/results/'
c=lambda f:pd.read_csv(O+f);J=lambda f:json.load(open(O+f))
A=c('accounting_rules.csv').set_index('year');U=c('factors_sold.csv').set_index('year');t=c('tgo_test.csv').set_index('year');L=c('lifecycle.csv').set_index(['year','metric'])
P=c('carbon_price.csv').set_index('price');V=c('reversal.csv').set_index('year');W=c('omission_index.csv').set_index('year');G=c('tgo_corporate.csv').set_index('period');H=c('hongsa_crosscheck.csv').set_index('year');B=c('response_robustness.csv').set_index(['method','sample','source']);w=c('swaps.csv')
r,x,k=J('results.json'),J('extra.json'),J('robustness.json');a=pd.read_csv(R+'/data/annual_inputs.csv').set_index('year')
# independent recomputation of the main factors from data/, without the results files
e=101*3.6/.34/1e3;z=a.co2_kt/a.supply_twh/1e3;s=z+e*a.hongsa_twh/a.supply_twh
C=[]                                                      # (where, name, printed, decimals, value)
def chk(where,name,printed,dec,val): C.append((where,name,printed,dec,float(val)))
for y,p,q in((2011,.530,.530),(2025,.383,.439)): chk('Abstract/3.3',f'factor zero {y}',p,3,z[y]);chk('Abstract/3.3',f'factor source {y}',q,3,s[y])
chk('Abstract','Hongsa Mt 2025',12.7,1,e*a.hongsa_twh[2025]);chk('3.3','boundary share %',38,0,100*(1-(s[2025]-s[2011])/(z[2025]-z[2011])))
chk('3.4','reported 2014-16 %',-7.4,1,100*(z[2016]/z[2014]-1));chk('3.4','corrected 2014-16 %',2.4,1,100*(s[2016]/s[2014]-1))
for y,v in zip((2018,2022,2023,2024,2025),(.459,.413,.400,.399,.383)): chk('3.1',f'EPPO check {y}',v,3,z[y])
for y,v in {2018:(.487,.500,.570,.575),2019:(.477,.490,.553,.557),2020:(.476,.486,.550,.568),2021:(.486,.477,.541,.567),2022:(.468,.451,.517,.540)}.items():
    for n,q in zip(('tgo_use','zero_rated_per_sale','consumption_per_sale','domestic_per_domestic_sale'),v): chk('Table 3',f'{n} {y}',q,3,t[n][y])
for n,q in zip(('zero_rated_per_sale','consumption_per_sale','domestic_per_domestic_sale'),(2.6,12.3,14.7)): chk('Table 3','mean difference '+n,q,1,100*x['mad'][n])
for y,v in {'2016-2018':(.4999,.516,.582,.585),'2022-2024':(.4750,.442,.504,.523)}.items():
    for n,q,d in zip(('tgo','zero','source','domestic'),v,(4,3,3,3)): chk('Table 4',f'{n} {y}',q,d,G[n][y])
for (i,j),v in {(2011,2025):(-.147,-.091,-.056),(2014,2025):(-.149,-.094,-.056),(2014,2016):(-.040,.013,-.052),(2016,2025):(-.110,-.106,-.004)}.items():
    p,q=z[j]-z[i],s[j]-s[i]
    for n,u,g in zip(('reported','corrected','boundary'),v,(p,q,p-q)): chk('Table 5',f'{n} {i}-{j}',u,3,g)
for y,b in((2024,11.8),(2025,12.7)): chk('Table 6',f'break-even % {y}',b,1,100*U.breakeven_pv_share[y])
for p,v in {200:(.09,.18,.21,.06,.15,1.8),1000:(.46,.89,1.07,.32,.75,8.8),2500:(1.15,2.22,2.67,.81,1.86,22.1)}.items():
    for n,q,d in zip(('dom_gas','dom_coal','hongsa','blend','hongsa_undercharge','hydro_overcharge_bn'),v,(2,2,2,2,2,1)): chk('Table 7',f'{n} at {p}',q,d,P[n][p])
chk('3.4','threshold',.81,2,V.threshold[2016]);chk('3.4','threshold 2019',1.6,1,V.threshold[2019]);chk('3.4','output needed TWh',7.4,1,k['reversal']['output_needed_twh']);chk('3.4','lowest stack intensity',.91,2,k['reversal']['stack_min'])
chk('3.4','draws 2016 %',100,0,100*k['reversal']['p_reversal']['2016']);chk('3.4','draws 2017 %',74,0,100*k['reversal']['p_reversal']['2017']);Q=c('reversal_errors.csv');Qy=Q[Q.errors=='year-specific only'].set_index('year_specific_sd_pct')
for sd_,v in ((1,96),(2,82),(5,65)): chk('3.4',f'draws, independent error {sd_}%',v,0,100*Qy.share_rise[sd_])
chk('3.4','interval at 1%, lower',-.002,3,Qy.lo[1]);chk('3.4','interval at 1%, upper',.030,3,Qy.hi[1])
chk('3.4','life-cycle corrected %',1.8,1,100*k['reversal']['lifecycle_change_2014_16']);chk('3.4','life-cycle reported %',-6.8,1,100*k['reversal']['lifecycle_zero_change_2014_16'])
chk('3.5','omitted share 2016 %',9.6,1,100*W.omission[2016]);chk('3.5','omitted share 2025 %',12.7,1,100*W.omission[2025]);chk('3.5','lower',11.5,1,100*W.lo[2025]);chk('3.5','upper',14.6,1,100*W.hi[2025])
chk('3.5','fuel-based Mt 2025',15.1,1,H.fuel_default_ncv[2025]);chk('3.5','generation-based Mt',12.4,1,H.constant_output[2025]);chk('3.5','fuel-based factor',.450,3,k['fuel_case']['factor2025']);chk('3.5','fuel-based boundary share %',45,0,100*k['fuel_case']['boundary_share']);chk('3.5','implied efficiency %',28.5,1,100*k['fuel_case']['implied_eff'])
for m,v in {'lc':(.532,.504,.560),'zero_lc':(.466,.441,.492)}.items():
    for n,q in zip(('median','lo','hi'),v): chk('3.6',f'{m} 2025 {n}',q,3,L[n][(2025,m)])
for n,q in zip(('median','lo','hi'),(14.7,12.8,17.5)): chk('3.6',f'embodied Mt {n}',q,1,L[n][(2025,'import_lc')])
for n,q in zip(range(3),(40,34,47)): chk('3.6',f'life-cycle boundary share {n}',q,0,100*r['mc_trend']['2011']['lc_share'][n])
m=r['marginal']
for n,q in zip(('gen','laohyd','hs'),(77,25,.2)): chk('3.7',f'hourly response {n} %',q,1 if n=='hs' else 0,100*m['hour_diff_hourFE'][n][0])
for n,q in zip(('gen','laohyd','hs'),(75,24,.8)): chk('3.7',f'24-hour response {n} %',q,1 if n=='hs' else 0,100*m['day_diff'][n][0])
chk('3.7','instrument, Hongsa %',-1.3,1,100*B.b[('IV, day-of-week, hour','all','hs')]);chk('3.7','instrument, s.e.',.8,1,100*B.se[('IV, day-of-week, hour','all','hs')]);chk('2.8','first-stage F',311,0,k['first_stage']['day-of-week, hour']['F'])
chk('3.6','Hongsa stack, share of embodied emissions %',88,0,100*L['median'][(2025,'stack_hidden')]/L['median'][(2025,'import_lc')])
# supplementary tables: every number printed in Tables S1-S12 (paper/supplementary_tables.md)
import re
tx=open(R+'/paper/supplementary_tables.md',encoding='utf-8').read();ST={}
for b in re.split(r'(?=\*\*Table S\d+\.\*\*)',tx)[1:]:
    ls=[l for l in b.split('\n') if l.startswith('|')];ST[re.match(r'\*\*Table (S\d+)',b)[1]]=[[z.strip() for z in l.strip('|').split('|')] for l in ls[2:]]
def nums(t): return [(float(z.replace('−','-').replace(',','')),len(z.split('.')[1]) if '.' in z else 0) for z in re.findall(r'−?\d[\d,]*(?:\.\d+)?',t)]
def table(n,rows):                                          # rows: expected values of every printed number, cell by cell, first column excluded
    assert len(ST[n])==len(rows),(n,len(ST[n]),len(rows))
    for p_,e_ in zip(ST[n],rows):
        got=[q for t_ in p_[1:] for q in nums(t_)];e_=[v for v in e_ if v==v];assert len(got)==len(e_),(n,p_,e_)
        for m_,((v,d),w) in enumerate(zip(got,e_)): chk('Table '+n,f'{p_[0]} | number {m_+1}',v,d,w)
Ya=list(a.index);hx=a.hongsa_twh*e;dm=a.co2_kt/(a.supply_twh-a.imports_twh)/1e3
table('S1',[[a.supply_twh[y],a.imports_twh[y],a.hongsa_twh[y],a.overseas_coal_mt[y],a.co2_kt[y]/1e3,a.sales_gwh[y]/1e3,100*a.lng_share[y]] for y in Ya])
table('S2',[[100*a.imports_twh[y]/a.supply_twh[y],z[y],dm[y],s[y],hx[y],a.eppo_published[y]] for y in Ya])
table('S3',[[L[q][(y,m_)] for m_ in ('zero_lc','lc','import_lc','lao_hydro') for q in ('median','lo','hi')] for y in Ya])
table('S4',[[100*w for v in ('gen','laohyd','hs') for w in m[q][v][:2]] for q in ('hour_diff','hour_diff_hourFE','day_diff')])
table('S5',[[r['rank_corr_lc2025'][q],r['rank_corr_import2025'][q]] for q in ('dom','up_pipe','lao','up_lng','ef_lig','up_coal','re','eta','hs_e','up_lig','hyd')])
mv=pd.read_csv(R+'/data/monthly_validation.csv');table('S6',[[q.residual_gwh,q.dedicated_gwh] for q in mv.itertuples()])
k1=a.supply_twh*1e3/a.sales_gwh;ms_=a.imports_twh/a.supply_twh
table('S11',[[z[y]*k1[y],s[y]*k1[y],100*ms_[y],(hx[y]/a.imports_twh[y])/s[y],100*(s[y]-z[y])/s[y]]+([100*W.lo[y],100*W.hi[y]] if hx[y]>0 else []) for y in Ya])
Eg=pd.read_csv(R+'/data/egat_annual_reports.csv').pivot(index='year',columns='variable',values='value');bb=Eg.ipp_coal_mt/Eg.ipp_coal_gwh;Yd=a.hongsa_twh[2025]/Eg.overseas_coal_mt[2025]
table('S7',[[Eg.all_ipp_coal_mt[y],Eg.ipp_coal_gwh[y],bb.mean()*Eg.ipp_coal_gwh[y]]+[Eg.all_ipp_coal_mt[y]-bb.mean()*Eg.ipp_coal_gwh[y]]+[(Eg.all_ipp_coal_mt[y]-q*Eg.ipp_coal_gwh[y])*Yd for q in (bb.mean(),bb.max(),bb.min())] for y in (2017,2018,2019)])
hf=pd.read_csv(R+'/data/hourly_flows.csv',parse_dates=['time']).set_index('time').hs;mt=hf.groupby(hf.index.year).mean()*pd.Series({2023:8.76,2024:8.784})/1e3
table('S10',[[hx[y],a.overseas_coal_mt[y]*11.9*.101,hf.mean()*8.76/1e3*e,mt.get(y,float('nan'))*e] for y in range(2016,2026)])
R11=c('response_robustness.csv');o11=[]
for (q,sm_),g in R11.groupby(['method','sample'],sort=False):
    g=g.set_index('source');o11.append([g.n.iloc[0]]+[100*w for v in ('gen','lao','hs') for w in (g.b[v],g.se[v])]+([k['first_stage'][q[4:]]['F']] if q.startswith('IV') else []))
table('S12',o11)
xs=a.hongsa_twh/a.supply_twh;table('S9',[[z[y]-z[2014],100*(xs[y]-xs[2014]),-(z[y]-z[2014])/(xs[y]-xs[2014]),s[y]-s[2014],100*k['reversal']['p_reversal'][str(y)]] for y in range(2016,2026)])
Qb=Q[Q.errors!='year-specific only'].set_index('year_specific_sd_pct');table('S8',[[w for g in (Qy,Qb) for w in (100*g.share_rise[q],g['median'][q],g.lo[q],g.hi[q])] for q in Qy.index])
bad=0
for where,n,p,d,v in C:
    ok=abs(v-p)<=.5*10**-d*1.0001;bad+=not ok
    if not ok or '-v' in sys.argv: print('OK  ' if ok else 'DIFF',where,'|',n,'| printed',p,'| computed',round(v,d+2))
ns=sum(q[0].startswith('Table S') for q in C);print(f'{len(C)-bad} of {len(C)} printed values agree with the results ({len(C)-ns} in the manuscript, {ns} in Tables S1-S12)');sys.exit(bad>0)
