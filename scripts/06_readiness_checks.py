"""Indicative checks: drone vs road time on eligible legs, handover share, peak concurrency per controller."""
import pandas as pd, numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':9})
l=pd.read_csv('data/clean/delhivery_legs_clean.csv'); e=l[l.actual_distance_km<=20].copy()
out={}
for v in (8,12):
    dt=e.actual_distance_km*1000/v/60
    out[f'drone_faster_share_{v}ms']=float((dt<e.actual_time_min).mean()); out[f'median_drone_min_{v}ms']=float(dt.median())
out['median_road_actual_min']=float(e.actual_time_min.median()); out['median_road_planned_min']=float(e.osrm_time_min.median())
m=json.load(open('data/clean/energy_model_coefficients.json'))
e['wh']=(m['intercept']+m['speed_ms']*8+m['payload_kg']*0.5+m['altitude_m']*80)*e.actual_distance_km
out['median_energy_wh_eligible']=float(e.wh.median())
f,ax=plt.subplots(figsize=(4.6,2.8))
ax.hist(e.actual_time_min.clip(upper=150),bins=40,alpha=.6,label='Road, actual');ax.hist((e.actual_distance_km*1000/8/60),bins=40,alpha=.6,label='Drone at 8 m/s')
ax.set_xlabel('Minutes per leg');ax.set_ylabel('Legs');ax.legend(fontsize=7);plt.tight_layout();plt.savefig('figures/fig_time.pdf')
sec=lambda x,y:(np.where(x>=10,1,0)+np.where(y>=10,2,0))
for n in ['small','medium','large']:
    r=pd.read_csv(f'data/simulation/requests_{n}.csv')
    cross=(sec(r.ox_km,r.oy_km)!=sec(r.dx_km,r.dy_km)); out[f'{n}_handover_share']=float(cross.mean())
    # concurrency: flight time at 8 m/s, per controller of origin, by minute
    r['dur']=r.direct_km*1000/8
    peak=0
    for t in range(0,86400+3600,60):
        act=((r.release_time_s<=t)&(r.release_time_s+r.dur>t)); peak=max(peak,int(act.sum()))
    out[f'{n}_peak_concurrent']=peak
    out[f'{n}_busiest_hour_requests']=int(r.hour.value_counts().max())
json.dump(out,open('data/simulation/readiness_checks.json','w'),indent=2); print(json.dumps(out,indent=1))
