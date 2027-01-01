"""Figures 1-7 from ../data and ../results into ../figures. Fig. 6 needs the results of the two sites, which are not public, and is skipped without them."""
import os,json,numpy as np,pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,matplotlib.font_manager
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/figures/';os.makedirs(F,exist_ok=True)
B,O,Q,Y,K,M='#257de0','#f47230','#00b894','#f2a600','#191919','#666666'
plt.rcParams.update({'font.family':['Arial']if any(q.name=='Arial' for q in matplotlib.font_manager.fontManager.ttflist) else ['Liberation Sans','DejaVu Sans'],'font.size':8.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999999','axes.labelcolor':K,'xtick.color':M,'ytick.color':M,'axes.grid':True,'axes.axisbelow':True,'grid.color':'#e8e8e8','grid.linewidth':.6,'legend.frameon':False,'pdf.fonttype':42,'axes.titlesize':9,'axes.titlelocation':'left'})
def save(f,n): f.savefig(F+n+'.png',dpi=400,bbox_inches='tight');f.savefig(F+n+'.pdf',bbox_inches='tight');plt.close(f)
a=pd.read_csv(R+'/data/annual_inputs.csv').set_index('year');A=pd.read_csv(R+'/results/accounting_rules.csv').set_index('year');L=pd.read_csv(R+'/results/lifecycle.csv');r=json.load(open(R+'/results/results.json'))
# Fig 1 imports and factor under rules
f,x=plt.subplots(1,2,figsize=(7.2,2.9),gridspec_kw=dict(wspace=.28,width_ratios=[1,1.25]))
hy=a.imports_twh-a.hongsa_twh
x[0].bar(a.index,a.hongsa_twh,color=O,width=.72,edgecolor='w',lw=1,label='Lignite (Hongsa)');x[0].bar(a.index,hy,bottom=a.hongsa_twh,color=B,width=.72,edgecolor='w',lw=1,label='Hydropower and other')
x[0].set_ylabel('Imports (TWh)');x[0].legend(loc='upper left',fontsize=8);x[0].set_title('(a) Electricity imports');x[0].grid(axis='x',visible=False);x[0].set_ylim(0,46)
for c,k,l,dy in((Q,'domestic','Domestic only',.007),(O,'consumption','Imports at source',.011),(B,'zero_rated','Imports at zero',-.03)):
    x[1].plot(A.index,A[k],color=c,lw=2);x[1].text(2025.25,A[k].iloc[-1],l,va='center',color=K,fontsize=8)
p=A.eppo_published.dropna();x[1].plot(p.index,p,'o',ms=5,mfc='w',mec=K,mew=1.1,label='Published by EPPO');x[1].legend(loc='lower left',fontsize=8)
x[1].set_ylabel('kg CO$_2$ per kWh');x[1].set_title('(b) Grid emission factor, by treatment of imports');x[1].set_ylim(.35,.6);x[1].set_xlim(2010.6,2025.2);x[1].set_xticks(range(2011,2026,2));save(f,'Fig1')
# Fig 2 TGO test
t=pd.read_csv(R+'/results/tgo_test.csv').set_index('year');f,x=plt.subplots(1,2,figsize=(7.2,2.7),sharey=True,gridspec_kw=dict(wspace=.1))
def panel(ax,pub,S,title):
    for (k,l,c,m) in S: ax.plot(t.index,t[k],color=c,lw=2,marker=m,ms=5,mec='w',mew=.8,label=l)
    ax.plot(t.index,t[pub],'o',ms=7,mfc='none',mec=K,mew=1.3,label='Published by TGO');ax.set_title(title);ax.set_xticks(t.index);ax.legend(fontsize=7.6,ncol=2,loc='lower left',columnspacing=1,handlelength=1.6);ax.set_ylim(.33,.6)
panel(x[0],'tgo_generation',[('domestic','Domestic only',Q,'s'),('zero_rated_gen','Imports at zero',B,'^')],'(a) Factor for generation')
panel(x[1],'tgo_use',[('domestic_per_domestic_sale','Domestic only',Q,'s'),('consumption_per_sale','Imports at source',O,'D'),('zero_rated_per_sale','Imports at zero',B,'^')],'(b) Factor for electricity use')
x[0].set_ylabel('kg CO$_2$ per kWh');save(f,'Fig2')
# Fig 3 reversal
J6=json.load(open(R+'/results/robustness.json'))['reversal'];T=pd.read_csv(R+'/results/reversal.csv').set_index('year');xs=a.hongsa_twh/a.supply_twh;yr=np.arange(2014,2026);g=lambda e:np.array([1e3*(A.zero_rated[y]-A.zero_rated[2014]+e*xs[y]) for y in yr])
f,x=plt.subplots(1,2,figsize=(7.2,2.9),gridspec_kw=dict(wspace=.28,width_ratios=[1.25,1]))
lo,hi=r['stack_intensity'][1:];x[0].axhline(0,color=M,lw=.8);x[0].fill_between(yr,g(lo),g(hi),color=O,alpha=.18,lw=0);x[0].plot(yr,g(r['hongsa_stack_t_per_MWh']),color=O,lw=2);x[0].plot(yr,g(0),color=B,lw=2)
x[0].text(2021.6,-28,'Imports at source',fontsize=8);x[0].text(2018.2,-128,'Imports at zero',fontsize=8)
x[0].annotate('2016: +13',(2016,12.6),(2016.9,27),fontsize=8,arrowprops=dict(arrowstyle='-',color=M,lw=.7));x[0].annotate('2016: −40',(2016,-39.6),(2014.1,-72),fontsize=8,arrowprops=dict(arrowstyle='-',color=M,lw=.7))
x[0].set_xlim(2013.7,2025.2);x[0].set_ylim(-165,45);x[0].set_xticks(range(2014,2026,2));x[0].set_ylabel('g CO$_2$ per kWh');x[0].set_title('(a) Change in the factor since 2014')
t=T.threshold.loc[2016:2020];x[1].axhspan(lo,hi,color=O,alpha=.2,lw=0);x[1].axhline(r['hongsa_stack_t_per_MWh'],color=O,lw=1.4);x[1].plot(t.index,t,'-o',color=B,lw=2,ms=5.5,mec='w',mew=.8)
x[1].text(2020.1,.87,'Hongsa, 95% interval',fontsize=8,ha='right');x[1].text(2018.9,1.64,'Threshold',fontsize=8,ha='right');x[1].axhline(J6['domestic_2014'],color=M,lw=1,ls=(0,(4,3)));x[1].text(2020.1,J6['domestic_2014']-.1,'Domestic average, 2014',fontsize=8,ha='right')
x[1].text(2016,t[2016]-.13,f'{t[2016]:.2f}',fontsize=8,ha='center');x[1].set_ylim(0,1.9);x[1].set_xlim(2015.6,2020.4);x[1].set_xticks(range(2016,2021));x[1].set_ylabel('t CO$_2$ per MWh');x[1].set_title('(b) Threshold for a reversed trend');save(f,'Fig3')
# Fig 4 life cycle
P=L.pivot(index='year',columns='metric');f,x=plt.subplots(1,2,figsize=(7.2,2.9),gridspec_kw=dict(wspace=.62,width_ratios=[1.25,1]))
for k,l,c in(('lc','Imports at source',O),('zero_lc','Imports at zero',B)):
    x[0].fill_between(P.index,P[('lo',k)],P[('hi',k)],color=c,alpha=.16,lw=0);x[0].plot(P.index,P[('median',k)],color=c,lw=2);x[0].text(2025.25,P[('median',k)].iloc[-1],l,va='center',fontsize=8)
x[0].set_xlim(2010.6,2025.2);x[0].set_ylim(.4,.7);x[0].set_ylabel('kg CO$_2$e per kWh');x[0].set_title('(a) Life-cycle factor of electricity supplied');x[0].set_xticks(range(2011,2026,2))
m=lambda k:P[('median',k)];st,lh,al=m('stack_hidden'),m('lao_hydro'),m('import_lc');up=(al-st-lh).clip(lower=0);b=0
for v,l,c in((st,'Hongsa, stack',O),(up,'Hongsa, mining',Y),(lh,'Lao hydropower',B)): x[1].bar(P.index,v,bottom=b,color=c,width=.72,edgecolor='w',lw=.8,label=l);b=b+v
x[1].errorbar(P.index,al,yerr=[al-P[('lo','import_lc')],P[('hi','import_lc')]-al],fmt='none',ecolor=K,lw=.8,capsize=2);x[1].set_ylim(0,24);x[1].set_ylabel('Mt CO$_2$e per year');x[1].set_title('(b) Emissions embodied in imports');x[1].legend(loc='upper left',fontsize=7.6);x[1].grid(axis='x',visible=False);save(f,'Fig4')
# Fig 5 hourly
h=pd.read_csv(R+'/results/hourly_profile.csv',index_col=0);f,x=plt.subplots(1,3,figsize=(7.2,2.5),gridspec_kw=dict(wspace=.42))
x[0].plot(h.index,h.laohyd/1e3,color=B,lw=2);x[0].plot(h.index,h.hs/1e3,color=O,lw=2);x[0].text(1,1.02,'Hongsa',fontsize=8);x[0].text(1,3.62,'Lao hydropower (inferred)',fontsize=8);x[0].set_ylim(0,3.95);x[0].set_ylabel('GW');x[0].set_title('(a) Mean imports')
x[1].plot(h.index,h['add'],color=O,lw=2);x[1].set_ylim(0,80);x[1].set_ylabel('g CO$_2$ per kWh supplied');x[1].set_title('(b) Omitted emissions')
mg=r['marginal']['hour_diff_hourFE'];n=['Thai plants','Lao hydro','Hongsa'];v=[mg[k][0]*100 for k in('gen','laohyd','hs')];e=[mg[k][1]*196 for k in('gen','laohyd','hs')]
x[2].bar(n,v,yerr=e,color=[Q,B,O],width=.6,error_kw=dict(lw=.9,capsize=2));[x[2].text(i,q+3,f'{q:.1f}',ha='center',fontsize=8) for i,q in enumerate(v)];x[2].set_ylim(0,95);x[2].set_ylabel('% of an hourly change in demand');x[2].set_title('(c) Response to demand');x[2].grid(axis='x',visible=False);x[2].tick_params(axis='x',labelsize=7.4)
for q in x[:2]: q.set_xlabel('Hour of day');q.set_xticks([0,6,12,18,23])
save(f,'Fig5')
# Fig 6 facility with rooftop solar: drawn only if the results of the two sites, which are not public, are present
if os.path.exists(R+'/results/facility.json'):
    S=pd.read_csv(R+'/results/facility_inventory.csv').set_index('year');U=pd.read_csv(R+'/results/factors_sold.csv').set_index('year');J=json.load(open(R+'/results/facility.json'))
    f,x=plt.subplots(1,3,figsize=(7.2,2.7),gridspec_kw=dict(wspace=.5,width_ratios=[1,1.15,1]))
    q=np.arange(2);x[0].bar(q-.19,S.reported_cut,.36,color=Q,label='Reduction reported for solar');x[0].bar(q+.19,S.uncounted,.36,color=O,label='Omitted from purchases')
    er=np.array([J['uncounted_range'][str(k)] for k in S.index]).T;x[0].errorbar(q+.19,S.uncounted,yerr=[S.uncounted-er[0],er[1]-S.uncounted],fmt='none',ecolor=K,lw=.9,capsize=2)
    for k,(u,v) in enumerate(zip(S.reported_cut,S.uncounted)): x[0].text(k-.19,u+25,f'{u:,.0f}',ha='center',fontsize=7.6);x[0].text(k+.19,er[1][k]+25,f'{v:,.0f}',ha='center',fontsize=7.6)
    x[0].set_xticks(q,S.index);x[0].set_ylim(0,2050);x[0].set_ylabel('t CO$_2$ per year');x[0].set_title('(a) Hospital, 2.51 MWp');x[0].legend(fontsize=7,loc='upper left',borderaxespad=0,handlelength=1.2);x[0].grid(axis='x',visible=False)
    u=U.breakeven_pv_share.loc[2015:]*100;W=pd.read_csv(R+'/results/omission_index.csv').set_index('year').loc[2015:]*100;x[1].fill_between(W.index,W.lo,W.hi,color=O,alpha=.18,lw=0);x[1].plot(u.index,u,color=O,lw=2);x[1].plot(S.index,S.pv_share*100,'o',ms=6,color=Q,mec='w',mew=.8)
    x[1].text(2019.2,15,'Break-even',fontsize=7.8,ha='center');x[1].text(2023.6,S.pv_share.mean()*100,'Hospital',fontsize=7.8,ha='right',va='center');x[1].set_ylim(0,25);x[1].set_xlim(2014.6,2025.7);x[1].set_xticks([2015,2018,2021,2024]);x[1].set_ylabel('Solar share of use (%)');x[1].set_title('(b) Break-even solar share')
    c=J['credit'];se=lambda k:J['marginal'][k]['hs'][1]*196*J['loss']*r['hongsa_stack_t_per_MWh']*10
    v=[J['F2024']['hidden']*1e3]+[c[k+'|day_diff']['hongsa_part']*1e3 for k in('hospital','plant')];x[2].bar(range(3),v,.6,color=[O,Q,Q]);x[2].errorbar([1,2],v[1:],yerr=[se('hospital|day_diff'),se('plant|day_diff')],fmt='none',ecolor=K,lw=.9,capsize=2)
    for k,z in enumerate(v): x[2].text(k,z+(1.5 if k==0 else 9),f'{z:.0f}',ha='center',fontsize=8)
    x[2].set_xticks(range(3),['Average\nsupply','Hospital,\nsolar\nhours','702 kWp,\nsolar\nhours'],fontsize=7.4);x[2].set_ylim(0,70);x[2].set_ylabel('g CO$_2$ per kWh');x[2].set_title('(c) Hongsa component');x[2].grid(axis='x',visible=False)
    save(f,'Fig6')
# Fig 7 swaps and price
i=r['intensity2025'];f,x=plt.subplots(1,2,figsize=(7.2,2.8),gridspec_kw=dict(wspace=.62,width_ratios=[1.15,1]))
s=pd.read_csv(R+'/results/swaps.csv').iloc[[2,1,0]];y=np.arange(3);x[0].barh(y+.19,s.reported_mt_per_twh,.35,color=B,label='In Thai accounts');x[0].barh(y-.19,s.actual_mt_per_twh,.35,color=O,label='In total')
for k,(p,q) in enumerate(zip(s.reported_mt_per_twh,s.actual_mt_per_twh)):
    for v,d in((p,.19),(q,-.19)): x[0].text(v+(.03 if v>0 else -.03),k+d,f'{v:+.2f}'.replace('-','−'),va='center',ha='left' if v>0 else 'right',fontsize=7.6)
x[0].set_yticks(y,['Lao hydro\nfor Thai gas','Hongsa\nfor Thai coal','Hongsa\nfor Thai gas']);x[0].axvline(0,color=M,lw=.8);x[0].set_xlim(-1.2,1.0);x[0].set_xlabel('Mt CO$_2$ per TWh replaced');x[0].set_title('(a) Effect of replacing Thai output');x[0].legend(fontsize=7.6,loc='upper left',bbox_to_anchor=(-.02,-.22),ncol=2);x[0].grid(axis='y',visible=False)
nm=['Thai gas','Thai coal','Hongsa','Lao hydro'];w=.25;yy=np.arange(4)
S=[('No border charge',[i['gas'],i['coal'],0,0],B),('Uniform charge',[i['gas'],i['coal'],i['blend'],i['blend']],Y),('Source-specific charge',[i['gas'],i['coal'],i['hongsa'],0],O)]
for j,(l,v,c) in enumerate(S): x[1].bar(yy+(j-1)*w,v,w*.92,color=c,label=l)
x[1].set_xticks(yy,nm,fontsize=7.8);x[1].set_ylim(0,1.45);x[1].set_ylabel('THB per kWh at 1,000 THB/t');x[1].set_title('(b) Carbon cost by source');x[1].legend(fontsize=7.6,loc='upper left');x[1].grid(axis='x',visible=False);save(f,'Fig7')
