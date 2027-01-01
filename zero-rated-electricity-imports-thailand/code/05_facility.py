"""Facility application: purchased-electricity inventory and rooftop-PV credit of a hospital under both factors.
Uses the yearly totals and regression results in data/site_aggregates.json. Neither this file nor the records behind it are in this repository (see README.md).
Without it, only the national factors per kWh sold and the break-even share (results/factors_sold.csv) are written."""
import os,sys,json,pandas as pd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=R+'/data/';O=R+'/results/'
a=pd.read_csv(D+'annual_inputs.csv').set_index('year');A=pd.read_csv(O+'accounting_rules.csv').set_index('year')
HS=json.load(open(O+'results.json'))['hongsa_stack_t_per_MWh'];out={}
F=pd.DataFrame({'zero':a.co2_kt/a.sales_gwh,'hidden':A.hidden_per_kwh_sold});F['source']=F.zero+F.hidden
F['breakeven_pv_share']=F.hidden/F.source          # s*zero=(1-s)*hidden
F.to_csv(O+'factors_sold.csv');out['breakeven']=F.breakeven_pv_share.to_dict()
if not os.path.exists(D+'site_aggregates.json'): print('data/site_aggregates.json is not public: site results skipped');sys.exit(0)
G=json.load(open(D+'site_aggregates.json'));rows=[]
for y,t in G['yearly_mwh'].items():
    f=F.loc[int(y)];L,p,q=t['load'],t['pv'],t['purchase'];rows.append(dict(year=int(y),load=L,pv=p,purchase=q,missing=t['missing_share'],inv_zero=q*f.zero,inv_source=q*f.source,uncounted=q*f.hidden,reported_cut=p*f.zero,naive_cut=p*f.source,ratio=q*f.hidden/(p*f.zero),pv_share=p/L))
S=pd.DataFrame(rows).set_index('year');S.to_csv(O+'facility_inventory.csv');print(S.T.round(4).to_string())
out['match']=G['match'];mar=out['marginal']=G['marginal']
# operating credit per kWh of PV used on site, 2024 loss ratio
gas=a.co2_gas_kt[2024]/a.gas_twh[2024]/1e3;coal=a.co2_coal_kt[2024]/a.coal_twh[2024]/1e3;loss=a.supply_twh[2024]*1e3/a.sales_gwh[2024];cr={}
for k,m in mar.items():
    b=m['gen'][0];s=m['hs'][0];l=m['lao'][0]
    cr[k]=dict(low=loss*(b*gas+s*HS),high=loss*((b+l)*gas+s*HS),coal20=loss*(b*(.8*gas+.2*coal)+l*gas+s*HS),hongsa_part=loss*s*HS)
out['credit']=cr;out['gas']=gas;out['coal']=coal;out['loss']=loss;out['F2024']=F.loc[2024].to_dict();out['F2025']=F.loc[2025].to_dict()
# uncertainty of stack intensity
u=json.load(open(O+'results.json'))['stack_intensity'];out['uncounted_range']={int(y):[float(S.uncounted[y]*q/HS) for q in u[1:]] for y in S.index}
out['ratio_range']={int(y):[float(S.ratio[y]*q/HS) for q in u[1:]] for y in S.index}
b=lambda q:F.hidden[2025]*q/HS;out['breakeven2025_range']=[float(b(q)/(b(q)+F.zero[2025])) for q in u[1:]]
json.dump(out,open(O+'facility.json','w'),indent=1,default=float);print(json.dumps(out,indent=1,default=float));print(F.round(4).to_string())
