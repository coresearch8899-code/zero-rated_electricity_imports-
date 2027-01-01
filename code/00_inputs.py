"""Rebuilds the yearly and hourly inputs from the raw public files and compares them with the files used in the paper, if these are in data/. Needs data/SOURCES.csv and data/egat_annual_reports.csv, which are not in this repository (see README.md).
  python code/00_inputs.py            downloads missing raw files to raw/, checks their SHA-256, writes data_rebuilt/
Files that cannot be downloaded can be placed in raw/ by hand; data/SOURCES.csv lists every source. EGAT values were read by hand from the annual reports."""
import os,re,hashlib,urllib.request,xlrd,numpy as np,pandas as pd
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));RAW=B+'/raw/';D=B+'/data/';N=B+'/data_rebuilt/';[os.makedirs(p,exist_ok=True) for p in (RAW,N)]
s=pd.read_csv(D+'SOURCES.csv').dropna(subset=['sha256']);s=s[s.raw_file.notna()]
for f,u,h in zip(s.raw_file,s.url,s.sha256):
    if not os.path.exists(RAW+f):
        try: open(RAW+f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=120).read())
        except Exception as e: os.path.exists(RAW+f) and os.remove(RAW+f);raise SystemExit(f'{f}: download failed ({e}). Place the file in raw/ and run again. Source: {u}')
    print(f,'same file as used in the paper' if hashlib.sha256(open(RAW+f,'rb').read()).hexdigest()==h else 'DIFFERENT VERSION: the provider has updated the file, results may change')
M='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
sh=lambda f:xlrd.open_workbook(RAW+f).sheet_by_index(0)
isy=lambda v:re.fullmatch(r'(19|20)\d\d(\.0)?',str(v).strip()) is not None
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return np.nan
def monthly(f):                                            # a year row followed by twelve month rows
    y=None;o={}
    for r in (sh(f).row_values(i) for i in range(sh(f).nrows)):
        a=str(r[0]).strip()
        if isy(a): y=int(float(a))
        elif y and a.upper() in M: o[pd.Timestamp(y,M.index(a.upper())+1,1)]=[num(v) for v in r[1:]]
    return pd.DataFrame(o).T
def wide(f):                                               # one row a year, one column a month
    x=sh(f);return pd.Series({pd.Timestamp(int(float(x.cell_value(i,0))),m+1,1):num(x.cell_value(i,m+1)) for i in range(x.nrows) if isy(x.cell_value(i,0)) for m in range(12)}).dropna()
def yearly(f,c):
    x=sh(f);o={}
    for i in range(x.nrows):
        if isy(x.cell_value(i,0)): o.setdefault(int(float(x.cell_value(i,0))),[num(x.cell_value(i,k)) for k in c])
    return pd.DataFrame(o,index=c).T
first=lambda d:d[~d.index.duplicated()].sort_index()
# EPPO 5.2-1: hydro, oil, EGAT lignite, EGAT gas, diesel, geothermal ... (EGAT oil is used; the column is informative only); 5.2-2: hydro, oil, coal, gas, diesel, imports, renewables, total
A=first(pd.concat([monthly('T05_02_01-1.xls'),monthly('T05_02_01.xls')]));K=['hydro','oil','coal','gas','diesel','imp','re','tot']
def recent(f):
    x=sh(f);y=None;o={}
    for i in range(5,min(44,x.nrows)):
        r=x.row_values(i);y=int(float(r[0])) if isy(r[0]) else y
        if str(r[1]).strip() in M: o[pd.Timestamp(y,M.index(str(r[1]).strip())+1,1)]=[num(v) for v in r[2:10]]
    return pd.DataFrame(o).T
G=first(pd.concat([monthly('T05_02_02-1.xls').iloc[:,:8],recent('T05_02_02.xls')])).set_axis(K,axis=1)
G['oil']=A[1];G['lig']=A[2];G['geo']=A[5];G['exp']=wide('T05_05_02.xls');g=G.groupby(G.index.year).sum()/1000
co=yearly('T09_01_03-2.xls',[1,2,3,4]);ng=yearly('T03_01_01-2.xls',[19,21]);sa=yearly('T05_03_04-2.xls',[9])
# hourly flows (Bunnak, 2025)
L=[]
for y,im,ex in ((2023,'EDL_IMP','EDL_EXP'),(2024,'laos_IMP','laos_EXP')):
    h=pd.read_csv(RAW+f'system_{y}.csv',encoding='utf-8-sig');h['t']=pd.to_datetime(h.datetime,dayfirst=True,format='mixed');h=h[h.t.dt.year==y].drop_duplicates('t').set_index('t').drop(columns='datetime').apply(pd.to_numeric,errors='coerce')
    L.append(pd.DataFrame({'dem':h.filter(like='_demand').sum(axis=1,min_count=5),'gen':h.filter(like='_generation').sum(axis=1,min_count=5),'hs':h.hongsa_IMP,'li':h[im],'lx':h[ex],'mi':h.malaysia_IMP.fillna(0),'mx':h.malaysia_EXP.fillna(0),'cx':h.cambodia_EXP.fillna(0)}))
h=pd.concat(L);h=h.groupby(h.index.floor('h')).mean();h['residual']=h.dem-(h.gen+h.hs+h.li-h.lx+h.mi-h.mx-h.cx);h.index.name='time';h.round(2).to_csv(N+'hourly_flows.csv')
n=h.groupby(h.index.to_period('M').to_timestamp()).mean();n=n.mul(n.index.days_in_month*24,axis=0)/1000
v=pd.DataFrame({'residual_gwh':n.residual,'dedicated_gwh':G.imp.reindex(n.index)-n.hs-n.li-n.mi});v.index.name='month';v.round(2).to_csv(N+'monthly_validation.csv')
# Hongsa output: overseas lignite x yield calibrated on the metered flows of 2023-2024; 2017-2019 by difference; 2015 assumed (units 1-2 from commercial operation at 80%)
E=pd.read_csv(D+'egat_annual_reports.csv').pivot(index='year',columns='variable',values='value');met=n.hs.groupby(n.index.year).sum()
Y=met.sum()/E.overseas_coal_mt[met.index].sum();k=(E.ipp_coal_mt/E.ipp_coal_gwh).dropna().mean();hon=E.overseas_coal_mt.fillna(E.all_ipp_coal_mt-k*E.ipp_coal_gwh)*Y;hon[2015]=(491*24*213+491*24*60)*.80/1000
print(f'Hongsa yield {Y:.1f} GWh per Mt')
a=pd.DataFrame(index=pd.Index(range(2011,2026),name='year'))
a['supply_twh']=g.tot;a['imports_twh']=g.imp;a['exports_twh']=g.exp;a['hongsa_twh']=(hon/1000).reindex(a.index).fillna(0);a['overseas_coal_mt']=E.overseas_coal_mt
for c in ('gas','coal','oil','hydro','re'): a[c+'_twh']=g[c]
a['re_twh']+=g.geo;a['lignite_share']=g.lig/g.coal;a['lng_share']=ng[19].fillna(0)/ng[21];a['co2_kt']=co[4];a['co2_gas_kt']=co[3];a['co2_coal_kt']=co[2];a['co2_oil_kt']=co[1];a['sales_gwh']=sa[9]
a['eppo_published']=pd.Series({2018:.462,2022:.407,2023:.401,2024:.399,2025:.383})
a['tgo_generation']=pd.Series({2018:.5290,2019:.5221,2020:.5143,2021:.5251,2022:.5101});a['tgo_use']=pd.Series({2018:.4872,2019:.4770,2020:.4758,2021:.4857,2022:.4682})
a.round(5).to_csv(N+'annual_inputs.csv')
for f in ('annual_inputs','hourly_flows','monthly_validation'):
    p,q=(pd.read_csv(q+f+'.csv',index_col=0) for q in (N,D));rel=((p-q).abs()/q.abs().where(q!=0)).max();print(f"{f}: {p.shape} and {q.shape}; same gaps: {bool((p.isna()==q.isna()).all().all())}; largest relative difference {rel.max():.1e} ({rel.idxmax()})")
