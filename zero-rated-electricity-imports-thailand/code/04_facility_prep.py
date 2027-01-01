"""Author only: builds the hourly hospital series and the solar profiles in data/private/. Args: 30-min hospital file, 702 kWp plant file. Neither file may be published."""
import os,sys,pandas as pd
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/data/private/'
h=pd.read_csv(sys.argv[1],parse_dates=['interval_end_local_time']).set_index('interval_end_local_time')
c=['pv_kWh','gross_load_kWh','grid_import_kWh','export_kWh']
x=h[c].where(h[c].notna().all(axis=1)); x.index=x.index-pd.Timedelta('30min')      # interval start
H=x.resample('h').agg(lambda s:s.sum(min_count=2)); H.columns=['pv','load','imp','exp']; H.index.name='time'
H.round(3).to_csv(D+'hospital_hourly.csv')
def prof(s): return s.groupby([s.index.month,s.index.hour]).mean().rename_axis(['month','hour'])
w=H.pv['2023-03':'2024-12']; a=prof(w)
v=pd.read_csv(sys.argv[2],usecols=['t','Pac'],parse_dates=['t']).set_index('t').Pac.clip(lower=0)
v=v['2023-01':'2024-12'].resample('5min').mean(); m=v.resample('h').mean().where(v.resample('h').count()>=10)
print('plant hours',m.notna().sum(),'of',len(m),m.groupby(m.index.to_period('M')).count().to_dict())
b=prof(m); p=pd.DataFrame({'hospital':a/a.max(),'plant':b/b.max()}).fillna(0); p.round(4).to_csv(D+'pv_profiles.csv')
print(p.groupby('hour').mean().round(3).T.to_string())
