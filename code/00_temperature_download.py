"""Downloads the temperature series used as instrument (data/temperature_hourly.csv) and compares it with the file used in the paper (not in this repository).
Product: ERA5 reanalysis, hourly 2 m temperature (model "era5" of the Open-Meteo Historical Weather API), 1 Jan 2023 - 31 Dec 2024, Asia/Bangkok time.
Points requested: 13.76 N 100.50 E (Bangkok) and 15.70 N 100.13 E (central region); ERA5 grid cells used: 13.75 N 100.50 E and 15.75 N 100.25 E. The series is their mean.
  python code/00_temperature_download.py api   (default; the free API has a daily request limit)
  python code/00_temperature_download.py s3    (same ERA5 values from the public bucket s3://openmeteo; needs pip install omfiles s3fs)
The result is written to data/temperature_hourly_download.csv, so data/temperature_hourly.csv is never overwritten."""
import io,os,sys,urllib.request,numpy as np,pandas as pd
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/data/';mode=sys.argv[1] if len(sys.argv)>1 else 'api'
REQ=((13.76,100.50),(15.70,100.13));CELL=((13.75,100.50),(15.75,100.25));Y0,Y1='2023-01-01','2024-12-31'
URL='https://archive-api.open-meteo.com/v1/archive?latitude={}&longitude={}&start_date='+Y0+'&end_date='+Y1+'&hourly=temperature_2m&models=era5&timezone=Asia%2FBangkok&format=csv'
idx=pd.date_range(Y0,Y1+' 23:00',freq='h')
if mode=='api':
    S=[]
    for p in REQ:
        print(URL.format(*p));d=pd.read_csv(io.BytesIO(urllib.request.urlopen(URL.format(*p),timeout=120).read()),skiprows=3);S.append(pd.Series(d.iloc[:,1].values,index=pd.to_datetime(d.iloc[:,0])).reindex(idx))
else:
    import s3fs;from omfiles import OmFileReader
    fs=s3fs.S3FileSystem(anon=True);H=504;u=((idx-pd.Timedelta(hours=7))-pd.Timestamp('1970-01-01'))//pd.Timedelta(hours=1);P=[[],[]]   # files hold 504 h, UTC
    for c in range(u[0]//H,u[-1]//H+1):
        r=OmFileReader.from_fsspec(fs,f'openmeteo/data/copernicus_era5/temperature_2m/chunk_{c}.om')
        for k,(la,lo) in enumerate(CELL): P[k].append(pd.Series(np.asarray(r[int((la+90)*4),int((lo+180)*4),0:H]).ravel(),index=np.arange(c*H,(c+1)*H)))
    S=[pd.Series(pd.concat(p).reindex(u).values,index=idx).round(1) for p in P]
t=((S[0]+S[1])/2).rename('temp_c');t.index.name='time';t.round(3).to_csv(D+'temperature_hourly_download.csv')
o=pd.read_csv(D+'temperature_hourly.csv',parse_dates=['time']).set_index('time').temp_c;j=pd.concat([t,o],axis=1,keys=['new','used']).dropna()
print(f'{len(j)} of {len(o)} hours compared; largest difference {(j.new-j.used).abs().max():.3f} degC; correlation {j.corr().iloc[0,1]:.6f}')
