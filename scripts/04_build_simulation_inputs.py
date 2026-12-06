"""Build simulation-ready inputs: requests, hubs, lanes, controller sectors, no-fly zones."""
import pandas as pd, numpy as np, json
C='data/clean/'; S='data/simulation/'; rng=np.random.default_rng(2026)
model=json.load(open(C+'energy_model_coefficients.json'))
prof=pd.read_csv(C+'demand_hourly_profile.csv').set_index('hour').share.reindex(range(24),fill_value=0)
prof=prof/prof.sum()
dist=pd.read_csv(C+'drone_eligible_trip_distances.csv').actual_distance_km.values
SCALE=0.5   # urban footprint: 9-20 km inter-hub legs rescaled to ~4.5-10 km
AREA=20.0   # 20 x 20 km city grid
hubs=pd.DataFrame({'hub_id':['H1','H2','H3','H4'],'x_km':[5,15,5,15],'y_km':[5,5,15,15]}); hubs.to_csv(S+'hubs.csv',index=False)
sect=pd.DataFrame({'controller_id':['C1','C2','C3','C4'],'x_min':[0,10,0,10],'x_max':[10,20,10,20],'y_min':[0,0,10,10],'y_max':[10,10,20,20],'capacity_drones':[60]*4}); sect.to_csv(S+'controller_sectors.csv',index=False)
lanes=[]
for i,alt in enumerate([40,60,80,100,120]):
    for dirn in ['EW','WE','NS','SN']:
        lanes.append(dict(lane_id=f'L{i+1}{dirn}',altitude_m=alt,direction=dirn,min_separation_m=50,vertical_separation_m=20))
pd.DataFrame(lanes).to_csv(S+'lane_layers.csv',index=False)
ap=pd.read_csv(C+'india_airports_nofly_zones.csv')
nf=pd.DataFrame({'zone_id':['NF1','NF2','NF3'],'x_km':[10,4,16],'y_km':[10,15,6],'radius_km':[1.5,1.0,1.0],'type':['airport-proxy','hospital-proxy','school-proxy']})
nf.to_csv(S+'no_fly_zones.csv',index=False)
def inside(x,y):
    return any((x-r.x_km)**2+(y-r.y_km)**2<r.radius_km**2 for r in nf.itertuples())
def make(n,name,peak=1.0):
    rows=[]
    while len(rows)<n:
        h=hubs.sample(1,random_state=int(rng.integers(1e9))).iloc[0]
        d=rng.choice(dist)*SCALE; th=rng.uniform(0,2*np.pi)
        x=h.x_km+d*np.cos(th); y=h.y_km+d*np.sin(th)
        if not(0<=x<=AREA and 0<=y<=AREA) or inside(x,y): continue
        hr=rng.choice(24,p=prof.values); t=hr*3600+rng.uniform(0,3600)
        pl=float(rng.choice([0.25,0.5,0.75])); dd=np.hypot(x-h.x_km,y-h.y_km)
        e=model['intercept']+model['speed_ms']*8+model['payload_kg']*pl+model['altitude_m']*80
        rows.append(dict(request_id=f'{name}-{len(rows)+1:05d}',origin_hub=h.hub_id,ox_km=h.x_km,oy_km=h.y_km,dx_km=round(x,3),dy_km=round(y,3),
            direct_km=round(dd,3),release_time_s=round(t,1),hour=hr,payload_kg=pl,deadline_min=round(dd/ (8*3.6/1)*60+rng.uniform(15,30),1),
            est_energy_wh=round(e*dd,1)))
    df=pd.DataFrame(rows).sort_values('release_time_s'); df.to_csv(S+f'requests_{name}.csv',index=False); return df
out={}
for n,name in [(200,'small'),(1000,'medium'),(3000,'large')]:
    df=make(n,name); out[name]=dict(n=n,mean_direct_km=float(df.direct_km.mean()),peak_hour=int(df.hour.value_counts().idxmax()))
cfg=dict(grid_km=AREA,cruise_speed_ms=8,min_horizontal_separation_m=50,vertical_separation_m=20,altitude_layers_m=[40,60,80,100,120],
 controllers=4,handover_buffer_m=300,energy_model=model,distance_scale_to_urban=SCALE,seed=2026,
 caveats=['Energy model fitted on 0-0.75 kg payload, 25-100 m altitude, ~0.5 km flights; larger distances are extrapolation','Hub, controller and no-fly positions are synthetic, not geocoded','Delhivery data has no coordinates; only distance, time-of-day and delay patterns are used'])
json.dump(cfg,open(S+'simulation_config.json','w'),indent=2)
# validation
for name in ['small','medium','large']:
    d=pd.read_csv(S+f'requests_{name}.csv'); assert d.isna().sum().sum()==0 and d.dx_km.between(0,20).all() and d.dy_km.between(0,20).all()
    assert not any(inside(r.dx_km,r.dy_km) for r in d.itertuples())
json.dump(out,open(S+'scenario_summary.json','w'),indent=2); print(out); print(pd.read_csv(S+'requests_small.csv').head(3).T)
