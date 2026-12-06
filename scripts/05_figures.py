import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':9})
s=pd.read_csv('data/clean/drone_flight_energy_summary.csv'); s=s[~s.outlier&(s.route=='R1')]
g=pd.read_csv('data/clean/drone_energy_by_setting.csv')
f,ax=plt.subplots(1,3,figsize=(9,2.8))
for p,c in zip([0,250,500,750],['C0','C1','C2','C3']):
    q=g[(g.payload==p)&(g.altitude==50)]; ax[0].plot(q.speed,q.wh_per_km,'o-',label=f'{p} g',color=c)
ax[0].set_xlabel('Cruise speed (m/s)');ax[0].set_ylabel('Energy (Wh/km)');ax[0].legend(title='Payload',fontsize=7);ax[0].set_title('(a) Speed',fontsize=9)
for p,c in zip([0,250,500,750],['C0','C1','C2','C3']):
    q=g[(g.payload==p)&(g.speed==8)]; ax[1].plot(q.altitude,q.wh_per_km,'o-',color=c)
ax[1].set_xlabel('Cruise altitude (m)');ax[1].set_title('(b) Altitude',fontsize=9)
ax[2].scatter(s.payload,s.energy_wh_per_km,s=8);ax[2].set_xlabel('Payload (g)');ax[2].set_title('(c) Payload',fontsize=9)
plt.tight_layout();plt.savefig('figures/fig_energy.pdf')
h=pd.read_csv('data/clean/demand_hourly_profile.csv');d=pd.read_csv('data/clean/drone_eligible_trip_distances.csv')
f,ax=plt.subplots(1,2,figsize=(8,2.7));ax[0].bar(h.hour,h.share*100,color='C0');ax[0].set_xlabel('Hour of day');ax[0].set_ylabel('Share of legs (%)');ax[0].set_title('(a) Hourly demand profile',fontsize=9)
ax[1].hist(d.actual_distance_km,bins=25,color='C1');ax[1].set_xlabel('Leg distance (km)');ax[1].set_ylabel('Legs');ax[1].set_title('(b) Drone-eligible legs (<=20 km)',fontsize=9)
plt.tight_layout();plt.savefig('figures/fig_demand.pdf')
r=pd.read_csv('data/simulation/requests_small.csv');nf=pd.read_csv('data/simulation/no_fly_zones.csv');hb=pd.read_csv('data/simulation/hubs.csv')
f,ax=plt.subplots(figsize=(4.2,4.2))
ax.scatter(r.dx_km,r.dy_km,s=5,c='gray',label='Deliveries');ax.scatter(hb.x_km,hb.y_km,marker='s',c='C3',s=40,label='Hubs')
for z in nf.itertuples(): ax.add_patch(plt.Circle((z.x_km,z.y_km),z.radius_km,color='red',alpha=.25))
ax.axvline(10,ls='--',c='k',lw=.7);ax.axhline(10,ls='--',c='k',lw=.7);ax.set_xlim(0,20);ax.set_ylim(0,20);ax.set_xlabel('x (km)');ax.set_ylabel('y (km)');ax.legend(fontsize=7,loc='lower center',ncol=2)
for t,(x,y) in zip(['C1','C2','C3','C4'],[(1,1),(11,1),(1,11),(11,11)]): ax.text(x,y,t,fontsize=8)
plt.tight_layout();plt.savefig('figures/fig_grid.pdf')
