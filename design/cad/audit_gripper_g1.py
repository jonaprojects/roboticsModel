import sys,json,numpy as np,hashlib
from itertools import combinations
from pathlib import Path
sys.path.insert(0,'design/cad')
from gripper_g1 import build,OUT,CLOSE,STROKE
import math
from build_integrated import PITCH_R,AXLE_ORIGIN
from ldraw_geometry import mesh
from check_clearances import section,inside
chosen={'64179.dat','32316.dat','32523.dat','32525.dat','32526.dat','60483.dat','6536.dat','95648.dat','99385c01.dat','99386.dat','95650.dat','32278.dat','32524.dat','40490.dat','95646.dat','99535c01.dat','95658.dat','62462.dat','92911.dat','99948.dat','56908.dat','41897.dat','3647.dat','3648.dat','3649.dat','64781.dat','4716.dat','99455.dat','99380.dat','45590.dat'}
issues=[]
sections={}
for pose in [0,1,2]:
 pp,_=build([0,10,20][pose],[CLOSE,0,math.radians(20)][pose]);pivot=AXLE_ORIGIN;cache={}
 for p in pp:
  if p.get('fixture') or p.get('external') or p['file'] not in chosen:continue
  p['position']=(PITCH_R.T@(np.array(p['position'])-pivot)+AXLE_ORIGIN).tolist();p['rotation']=(PITCH_R.T@np.array(p['rotation'])).tolist()
  t,c=mesh(p);cache[p['id']]=(t,t.reshape(-1,3).min(0),t.reshape(-1,3).max(0),p)
 for (name,(a,al,ah,p)),(other,(b,bl,bh,q)) in combinations(cache.items(),2):
  # Audit every selected structure pair, including inherited chassis.
  lo=np.maximum(al,bl);hi=np.minimum(ah,bh)
  if not np.all(hi-lo>.18):continue
  maxarea=0;besty=0
  for y in np.linspace(lo[1]+.1,hi[1]-.1,3):
   ka=(pose,name,round(y,6));kb=(pose,other,round(y,6))
   if ka not in sections:sections[ka]=section(a,y)
   if kb not in sections:sections[kb]=section(b,y)
   sa=sections[ka];sb=sections[kb]
   if not len(sa) or not len(sb):continue
   xs=np.arange(lo[0]+.2,hi[0],.4);zs=np.arange(lo[2]+.2,hi[2],.4)
   pts=np.stack(np.meshgrid(xs,zs),axis=-1).reshape(-1,2)
   area=(inside(pts,sa)&inside(pts,sb)).sum()*.16
   if area>maxarea:maxarea=area;besty=y
  if maxarea>.32:issues.append(dict(pose=pose,a=name,b=other,area=round(maxarea,2),y=round(besty,2)))
(OUT/'structural-sections.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(Path('design/cad/gripper_g1.py').read_bytes()).hexdigest(),grid_mm=.4,poses=3,issues=issues),indent=2))
for x in issues:print(x)
print('FLAGS',len(issues))
