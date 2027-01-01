"""Runs the analysis scripts in order. The input files are not part of this repository; README.md describes them."""
import os,sys,subprocess,importlib.util
B=os.path.dirname(os.path.abspath(__file__))
miss=[m for m in ('numpy','pandas','statsmodels','matplotlib') if importlib.util.find_spec(m) is None]
if miss: sys.exit('Missing packages: '+', '.join(miss)+'. Run "pip install -r requirements.txt" first.')
need=('annual_inputs.csv','hourly_flows.csv','monthly_validation.csv','egat_annual_reports.csv','temperature_hourly.csv','site_aggregates.json')
miss=[f for f in need if not os.path.exists(os.path.join(B,'data',f))]
if miss: sys.exit('Missing input files in data/: '+', '.join(miss)+'. They are not distributed; see README.md.')
for f in ('01_analysis','02_economics','05_facility','06_robustness','03_figures'):
    print('==',f,flush=True);q=subprocess.run([sys.executable,os.path.join(B,'code',f+'.py')],stdout=subprocess.DEVNULL)
    if q.returncode: sys.exit(f'{f} stopped with an error')
print('Finished: see results/ and figures/')
