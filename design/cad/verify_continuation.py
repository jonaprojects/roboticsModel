"""Check the companion against the released base, kit ledger and LDraw meshes."""
from collections import Counter
import numpy as np
from check_clearances import section, inside
from ldraw_geometry import axis_present, mesh, world_holes
from integrated_g1 import angle, state, ORIGIN, FRONT, UP, Y, TILT, CLOSE, degrees

def verify(p, base, stock, chapters):
    checks = []
    def test(label, ok):
        if not ok:
            raise ValueError(label)
        checks.append(label)
    new = [n for steps in chapters.values() for s in steps for n in s['ids']]
    test('Every additional instance is allocated to exactly one step', Counter(new)==Counter(p.keys()-base))
    counts = Counter(v['file'][:-4] for v in p.values() if not v.get('external'))
    test('Released base plus all trays fit the reference kit and extra motor',
         all(n<=int(stock[k]['Reference allowance incl. authorized motor']) for k,n in counts.items()))
    def bore(label, ids, point, axis):
        test(label, all(axis_present(p[n], point, axis) for n in ids))
    for side,sgn in [('L',1),('R',-1)]:
        for x,other in [(-48,f'TOWER-{side}--48'),(-40,f'BRIDGE-PACKER-{side}')]:
            bore(f'{side} three-layer docking at {x}',[f'BRICK-RAIL-{side}',other,f'UPPER-BRIDGE-{side}'],[x,0,76],[0,1,0])
        bore(f'{side} reused pin seats in extension and packing beam',[f'BRIDGE-PACKER-{side}',f'UPPER-BRIDGE-{side}'],[-24,0,76],[0,1,0])
        for z in [76,92]:
            for old,x in [(56,64),(104,88)]:
                bore(f'{side} tie at {x}/{z}',[f'MAST-BRIDGE-TIE-{side}-{old}',f'MAST-SIDE-BRIDGE-{side}-{z}'],[x,0,z],[0,1,0])
            bore(f'{side} mast shafts at {z}',[f'MAST-{side}',f'MAST-SIDE-BRIDGE-{side}-{z}'],[104,0,z],[0,1,0])
            y=sgn*mesh(p[f'MAST-BRIDGE-AXLE-{side}-{z}'])[0][:,:,1]
            test(f'{side} 9L inner tip within 0.3 mm of inner bush face at {z}',abs(y.min()-28)<.3 and y.max()>80)
        for z in [48,112]:
            bore(f'{side} fixed guide block and packer {z}',[f'GUIDE-ANCHOR-{side}-{z}',f'ANCHOR-PACKER-{side}-{z}',f'MAST-{side}'],[104,0,52 if z==48 else 124],[0,1,0])
            bore(f'{side} packer top pin {z}',[f'ANCHOR-PACKER-{side}-{z}',f'MAST-{side}'],[104,0,68 if z==48 else 108],[0,1,0])
        for z in [44,60]:
            bore(f'{side} gripper to carriage {z}',[f'CARRIAGE-{side}',f'GRIP-BRIDGE-L-{side}'],[104,0,z],[0,1,0])
        for z in [68,84]:
            bore(f'{side} slider pin {z}',[f'CARRIAGE-{side}',f'SLIDER-{side}-{z-4}'],[104,0,z],[0,1,0])
        bore(f'{side} gripper frame 4L shaft',[f'GRIP-CROSSBLOCK-{side}','GRIP-MOTOR-CARRIER','JAW-BEARING-48'],[160,sgn*24,0],[0,0,1])
    test('All part rotations are proper',all(abs(np.linalg.det(q['rotation'])-1)<1e-6 and np.allclose(np.array(q['rotation']).T@q['rotation'],np.eye(3)) for q in p.values()))
    test('Four motors and four sensor sockets', {q.get('port'):n for n,q in p.items() if 'port' in q}==
         dict(A='LIFT-MOTOR',B='DRIVE-L',C='DRIVE-R',D='GRIP-MOTOR',S1='CAMERA',S2='GYRO',S3='TOUCH',S4='ULTRASONIC'))
    test('One external NXTCam-v5', [k for k,v in p.items() if v.get('external')]==['CAMERA'])
    for side,sgn in [('L',1),('R',-1)]:
        for z in [64,80]:
            block=p[f'SLIDER-{side}-{z}']
            test(f'{side} round sliding bore {z}',any(abs(a[2])>.99 and name=='peghole.dat' and np.allclose(v[:2],[96,sgn*24]) for v,a,name in world_holes(block)))
        for z in [140,156]:
            refs=[f'CAM-POST-{side}',f'MAST-{side}']+(['SONAR-BRACKET'] if side=='R' else [])
            bore(f'{side} camera post and mast at {z}',refs,[104,0,z],Y)
        for z in [180,196]:
            bore(f'{side} camera elbow {z}',[f'CAM-POST-{side}',f'CAM-ELBOW-{side}'],[104,0,z],Y)
        for x in [120,136]:
            bore(f'{side} camera arm {x}',[f'CAM-ELBOW-{side}',f'CAM-ARM-{side}'],[x,0,196],Y)
        bore(f'{side} angle shaft',[f'CAM-ARM-{side}',f'CAM-HINGE-{side}','CAM-ANGLE-KEY','CAM-BRACE'],ORIGIN,Y)
        bore(f'{side} forward camera plate pin',[f'CAM-HINGE-{side}','CAM-PLATE'],ORIGIN+sgn*24*Y+8*UP,FRONT)
        basept=ORIGIN+sgn*16*Y+8*UP
        bore(f'{side} camera mounting axle',['CAM-PLATE'],basept,FRONT)
        for n in [f'CAM-STUD-{side}',f'CAM-CLIP-{side}-0',f'CAM-CLIP-{side}-28']:
            test(f'{n} coaxial with modeled camera ear',np.linalg.norm(np.cross(p[n]['position']-basept,FRONT))<1e-5)
        # Project onto the camera frame; world-axis boxes of the tilted parts
        # can overlap even when their mating faces only touch.
        local_stud=(mesh(p[f'CAM-STUD-{side}'])[0].reshape(-1,3)-basept)@TILT
        test(f'{side} stud fits estimated camera bore and crosses both collars',
             np.max(np.hypot(local_stud[:,1],local_stud[:,2]))<2.53 and
             local_stud[:,0].min()<-3.5 and local_stud[:,0].max()>32)
        local=(mesh(p['CAMERA'])[0].reshape(-1,3)-p['CAMERA']['position'])@TILT
        test(f'{side} open nominal 5.1 mm camera bore',np.min(np.hypot(local[:,1]-sgn*16,local[:,2]))>2.54)
    test('Camera back sits on plate with no depth overlap',
         abs(np.max((mesh(p['CAM-PLATE'])[0].reshape(-1,3)-p['CAMERA']['position'])@FRONT))<.01)
    test('Left and right camera arms carry a single keyed axle',
         np.allclose(np.array(p['CAM-SHAFT']['rotation'])[:,0],Y))
    for x in [160,176]:bore(f'Camera drop bracket {x}',['CAM-DROP','CAM-ARM-L'],[x,0,196],Y)
    bore('Camera diagonal lower joint',['CAM-DROP','CAM-BRACE'],[176,0,164],Y)
    bore('Camera diagonal keyed joint',['CAM-ANGLE-KEY','CAM-BRACE'],ORIGIN-8*UP,Y)
    test('Camera shaft matches the keyed angle',np.allclose(np.array(p['CAM-SHAFT']['rotation'])[:,2],-FRONT))
    for z in [132,148]:bore(f'Motor A mast plate at {z}',['MAST-L','LIFT-BRACKET'],[104,0,z],Y)
    for x in [80,88,96]:bore(f'Motor A and bracket {x}',['LIFT-MOTOR','LIFT-BRACKET'],[x,0,148],Y)
    bore('Lift cross pin captures both sides and link',['CARRIAGE-L','CARRIAGE-R','LIFT-LINK'],[104,0,76],Y)
    test('No transmission shaft at the guide crossing',min(mesh(p['LIFT-OUTPUT'])[0][:,:,2].flat)>max(mesh(p['GUIDE-L'])[0][:,:,2].flat))
    for y in [-8,16]:
        bore(f'Jaw pivot through three bearing layers at {y}',['JAW-BEARING-40','JAW-BEARING-48','GRIP-MOTOR-CARRIER'],[160,y,0],[0,0,1])
    for y in [-16,0]:
        bore(f'Jaw bearing joining pin at {y}',['JAW-BEARING-40','JAW-BEARING-48'],[160,y,0],[0,0,1])
    for x,y,refs in [(160,0,['GRIP-MOTOR-CARRIER']),(160,8,['GRIP-MOTOR','GRIP-MOTOR-CARRIER']),(168,16,['GRIP-MOTOR'])]:
        bore(f'Motor D plate pin {x}/{y}',['GRIP-MOTOR-PLATE',*refs],[x,y,0],[0,0,1])
    for x,mid in [(120,'CAM-PACKER'),(136,'GRIP-TIE-R-128')]:
        bore(f'Switch lever stack {x}',['SWITCH-CAM',mid,'GRIP-BRIDGE-BEAM-R-56'],[x,0,52],[0,1,0])
    for x,z,part in [(104,140,'MAST-R'),(104,156,'MAST-R'),(120,156,'ULTRASONIC'),(136,156,'ULTRASONIC')]:
        bore(f'Sonar mount at {x}/{z}',['SONAR-BRACKET',part],[x,0,z],[0,1,0])
    for y in [-16,16]:
        bore(f'Gyro mount at EV3 underside socket {y}',['EV3','GYRO-PLATE'],[-144,y,40],[0,0,1])
    for y in [-8,8]:
        bore(f'Gyro tab and plate {y}',['GYRO','GYRO-PLATE'],[-144,y,32],[0,0,1])
    for z in [44,60]:
        bore(f'Touch post to mast at {z}',['TOUCH-POST','MAST-R'],[104,0,z],[0,1,0])
    for z in [20,28]:
        bore(f'Touch tab, spacer and post at {z}',['TOUCH-POST','TOUCH-PACKER','TOUCH'],[104,0,z],[0,1,0])
    for x in [112,128]:
        bore(f'Moving switch pad pin at {x}',['TRIP-PAD','SWITCH-CAM'],[x,0,52],[0,1,0])
    def surface(n):return mesh(p[n])[0]
    def limits(n):return np.stack([surface(n).min((0,1)),surface(n).max((0,1))])
    def gap(a,b):
        aa,bb=limits(a),limits(b)
        return float(np.max(np.maximum(aa[0]-bb[1],bb[0]-aa[1])))
    for s in ['L','R']:
        test(f'{s} lower shaft ends above jaw gears',gap(f'GRIP-CROSSBLOCK-AXLE-{s}',f'JAW-GEAR-{s}')>.1)
        test(f'{s} lower half bush above jaw gears',gap(f'GRIP-CROSSBLOCK-HALF-{s}-34',f'JAW-GEAR-{s}')>.1)
    test('Motor D plate clears passive collar',gap('GRIP-MOTOR-PLATE','JAW-PASSIVE-UPPER-BUSH')>.1)
    for side,sgn in [('L',1),('R',-1)]:
        for z in [76,92]:
            # Check the transverse separation; vertical translation cannot reduce this gap.
            collar=sgn*surface(f'MAST-BRIDGE-BUSH-{side}-{z}-24')[:,:,1]
            slider=sgn*surface(f'SLIDER-{side}-64')[:,:,1]
            test(f'{side} inner mast collar clears slider throughout stroke at {z}',collar.min()>=slider.max()-.001)
    # Separate red button travel from hard contact with the housing.
    touch,colors=mesh(p['TOUCH']); pad=surface('TRIP-PAD')
    lower=pad[:,:,2].min()
    test('Lower switch pad clears fixed sensor housing at nominal low pose',lower>touch[colors!=4][:,:,2].max()+.2)
    red=touch[colors==4].reshape(-1,3)
    test('Red button sits in the stop pad travel envelope',red[:,2].max()>lower and
         red[:,2].max()<lower+20 and all(min(red[:,i].max(),pad[:,:,i].max())>max(red[:,i].min(),pad[:,:,i].min()) for i in [0,1]))
    # Follow actual crank and link transforms. The bearing holes and both
    # endpoints must coincide at every sample, including intermediate angles.
    angles=[]
    for height in np.linspace(0,20,41):
        q=state(p,float(height))
        a=angle(height);angles.append(degrees(a))
        top=[88+16*np.cos(a),0,148+16*np.sin(a)]
        foot=[104,0,76+height]
        assert np.isclose(np.linalg.norm(np.subtract(top,foot)),64)
        for n,pt in [('LIFT-CRANK',top),('LIFT-LINK',top),('LIFT-LINK',foot),
                     ('LIFT-KEY',[88,0,148]),('LIFT-CRANK',[88,0,148])]:
            assert axis_present(q[n],pt,Y),(n,pt,height)
        for side in ['L','R']:
            assert axis_present(q['CARRIAGE-'+side],foot,Y)
    test('Crank and link close across 41 monotonic stroke positions',min(np.diff(angles))>0)
    # Sample moving solids against fixed structure with the crank connected.
    # Check the rod against its crank separately. Exclude intentional keyed,
    # press-fit and bearing contacts, plus the compliant touch button.
    rotating={'LIFT-OUTPUT','LIFT-CRANK','LIFT-KEY','LIFT-KEY-PIN','LIFT-PIVOT','LIFT-LINK','LIFT-BUSH','LIFT-SPACER'}
    def cached(q):
        t=mesh(q)[0]
        return t,t.min((0,1)),t.max((0,1))
    fixed={n:cached(q) for n,q in p.items() if not q.get('moving') and n not in rotating}
    sweep=[]
    for height in [0,5,10,15,20]:
        hits=[];pose=state(p,height)
        moving={n:cached(v) for n,v in pose.items() if v.get('moving') or n in rotating}
        for a,(t,la,ha) in moving.items():
            targets=fixed if a!='LIFT-LINK' else {**fixed,**{n:v for n,v in moving.items() if n not in ('LIFT-LINK','LIFT-CROSS','LIFT-PIVOT')}}
            for b,(u,lb,hb) in targets.items():
                if (a.startswith('SLIDER-') and b in ['GUIDE-L','GUIDE-R']) or (a=='TRIP-PAD' and b=='TOUCH'):continue
                if a=='LIFT-OUTPUT' and b in ['LIFT-BRACKET','LIFT-MOTOR']:continue
                lo,hi=np.maximum(la,lb),np.minimum(ha,hb)
                if min(hi-lo)<.2:continue
                grid=np.stack(np.meshgrid(*(np.arange(lo[i]+.16,hi[i],.32) for i in [0,2])),axis=-1).reshape(-1,2)
                for fraction in [.23,.51,.8]:
                    y=lo[1]+(hi[1]-lo[1])*fraction
                    sa,sb=section(t,y),section(u,y)
                    if len(sa) and len(sb) and len(grid) and np.count_nonzero(inside(grid,sa)&inside(grid,sb))>=4:
                        hits.append([a,b]);break
        test(f'Sampled crank, carriage and fixed frame at {height} mm, contacts {hits}',not hits)
        sweep.append(dict(lift_mm=height,crank_deg=round(degrees(angle(height)),3),flags=hits))
    for h in (0,20):
        for jaw in [CLOSE,0,np.deg2rad(20)]:
            q=state(p,h,jaw,True)
            test(f'Floor clearance {h} mm, jaw {degrees(jaw):.1f} deg',all(mesh(v)[0][:,:,2].min()>-.06 for v in q.values()))
    return dict(scope='Kit and nominal CAD only. Five section samples at closed jaws, not exhaustive. Mating interfaces, motor internals, flexible button travel and actual camera fit need physical checks.',
                supported_motion_samples=sweep, passed_checks=checks, crank_travel_deg=round(angles[-1]-angles[0],3),
                camera_assumptions_mm=dict(horizontal_pitch=32,vertical_pitch=8,thickness=12,bore_diameter=5.1),
                outside_lego_count=['Mindsensors NXTCam-v5','8 EV3 leads','battery setup','test cube'])
