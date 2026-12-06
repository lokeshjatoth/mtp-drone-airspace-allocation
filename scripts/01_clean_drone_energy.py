"""Clean CMU DJI Matrice 100 package-delivery drone flight data -> per-flight energy table + energy model."""
import pandas as pd, numpy as np, json
R='data/raw/'; C='data/clean/'
log={}
par=pd.read_csv(R+'m100_parameters.csv'); fl=pd.read_csv(R+'m100_flights.csv',low_memory=False)
log['raw_param_rows']=len(par); log['raw_sample_rows']=len(fl); log['raw_flights']=int(fl.flight.nunique())
par['altitude']=pd.to_numeric(par['altitude'],errors='coerce')
log['param_altitude_non_numeric']=int(par.altitude.isna().sum())
fl['altitude']=pd.to_numeric(fl['altitude'],errors='coerce')
fl=fl.drop_duplicates().sort_values(['flight','time'])
fl['time']=pd.to_numeric(fl['time'],errors='coerce')
fl=fl.dropna(subset=['time','battery_voltage','battery_current','position_x','position_y'])
def hav(lat1,lon1,lat2,lon2):
    r=6371000;p=np.pi/180
    a=np.sin((lat2-lat1)*p/2)**2+np.cos(lat1*p)*np.cos(lat2*p)*np.sin((lon2-lon1)*p/2)**2
    return 2*r*np.arcsin(np.sqrt(a))
rows=[]
for k,g in fl.groupby('flight'):
    t=g.time.values; P=(g.battery_voltage*g.battery_current).values
    dt=np.diff(t)
    if len(t)<20 or t[-1]-t[0]<20: continue
    E=np.sum((P[1:]+P[:-1])/2*dt)/3600
    d=hav(g.position_y.values[:-1],g.position_x.values[:-1],g.position_y.values[1:],g.position_x.values[1:])
    rows.append(dict(flight=k,duration_s=t[-1]-t[0],samples=len(g),energy_wh=E,mean_power_w=P.mean(),
        path_km=d.sum()/1000,max_alt_gain_m=g.position_z.max()-g.position_z.min(),mean_wind_ms=g.wind_speed.mean(),
        min_voltage=g.battery_voltage.min(),max_gap_s=dt.max()))
s=pd.DataFrame(rows)
s=s.merge(par[['flight','speed','payload','altitude','date','local_time','route']],on='flight',how='left')
s['payload_kg']=s.payload/1000
s['energy_wh_per_km']=s.energy_wh/s.path_km
log['flights_summarised']=len(s)
bad=(s.energy_wh<=0)|(s.path_km<0.05)|(s.max_gap_s>10)
log['dropped_incomplete_or_bad']=int(bad.sum()); s=s[~bad]
# IQR outliers on energy per km within same (speed,payload,altitude) setting
def flag(x):
    q1,q3=x.quantile([.25,.75]);i=q3-q1
    return (x<q1-3*i)|(x>q3+3*i)
s['outlier']=s.groupby(['speed','payload','altitude']).energy_wh_per_km.transform(lambda x: flag(x) if len(x)>=4 else pd.Series(False,index=x.index)).astype(bool)
log['outliers_flagged']=int(s.outlier.sum()); log['flights_final']=int((~s.outlier).sum())
s.round(4).to_csv(C+'drone_flight_energy_summary.csv',index=False)
m=s[(~s.outlier)&(s.route=='R1')]
X=np.column_stack([np.ones(len(m)),m.speed,m.payload_kg,m.altitude])
y=m.energy_wh_per_km.values
b,res,_,_=np.linalg.lstsq(X,y,rcond=None)
r2=1-((y-X@b)**2).sum()/((y-y.mean())**2).sum()
model=dict(target='energy_wh_per_km',intercept=b[0],speed_ms=b[1],payload_kg=b[2],altitude_m=b[3],r2=r2,n=len(m),note='Linear fit on route R1 flights; descriptive, for simulation input only')
json.dump({k:(float(v) if isinstance(v,(np.floating,float)) else v) for k,v in model.items()},open(C+'energy_model_coefficients.json','w'),indent=2)
# cruise grouping table
gt=m.groupby(['speed','payload','altitude']).agg(flights=('flight','count'),wh_per_km=('energy_wh_per_km','mean'),duration_s=('duration_s','mean'),path_km=('path_km','mean')).round(3).reset_index()
gt.to_csv(C+'drone_energy_by_setting.csv',index=False)
# VTOL params cleaned
v=pd.read_csv(R+'vtol_parameters.csv'); log['vtol_param_rows']=len(v)
v=v.drop_duplicates(); v.to_csv(C+'vtol_parameters_clean.csv',index=False)
log['model']=model; log['sample_rows_after_clean']=len(fl)
json.dump(log,open(C+'drone_cleaning_log.json','w'),indent=2,default=float)
print(json.dumps(log,indent=1,default=float)); print(gt.head(8)); print(s.describe().T[['mean','min','max']])
