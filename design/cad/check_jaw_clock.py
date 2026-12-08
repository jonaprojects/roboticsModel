import sys,math,numpy as np,json
sys.path.insert(0,'design/cad')
from gripper_g1 import build,CLOSE,OUT
from build_integrated import PITCH_R,AXLE_ORIGIN
from build_lift import rz
from ldraw_geometry import mesh
from check_clearances import section,inside
pp,_=build();raw={p['id']:p for p in pp}
for p in raw.values():
 if p.get('fixture'):continue
 p['position']=(PITCH_R.T@(np.array(p['position'])-AXLE_ORIGIN)+AXLE_ORIGIN).tolist();p['rotation']=(PITCH_R.T@p['rotation']).tolist()
def overlap(a,b,axis,where,spacing=.1):
 aa=mesh(a)[0];bb=mesh(b)[0]
 if axis==2:aa=aa[:,:,[0,2,1]];bb=bb[:,:,[0,2,1]]
 sa=section(aa,where);sb=section(bb,where);lo=np.maximum(sa.reshape(-1,2).min(0),sb.reshape(-1,2).min(0));hi=np.minimum(sa.reshape(-1,2).max(0),sb.reshape(-1,2).max(0));pts=np.stack(np.meshgrid(np.arange(lo[0]+spacing/2,hi[0],spacing),np.arange(lo[1]+spacing/2,hi[1],spacing)),axis=-1).reshape(-1,2)
 if not len(pts):return 0
 return int((inside(pts,sa)&inside(pts,sb)).sum())
for d in np.arange(0,8,.5):
 worst=0
 for alpha in np.linspace(CLOSE,math.radians(20),9):
  a=dict(raw['JAW-GEAR-L']);b=dict(raw['JAW-GEAR-R']);a['rotation']=rz(alpha+math.radians(d)).tolist();b['rotation']=rz(-alpha+math.radians(d)).tolist();worst=max(worst,overlap(a,b,2,32))
 print('jaw clock',d,worst,flush=True)
