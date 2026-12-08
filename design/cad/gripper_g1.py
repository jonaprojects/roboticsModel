"""G1: separate gripper redesign. Real geometry; unresolved interfaces explicit."""
import json,math,csv,base64,zipfile
from collections import Counter
from pathlib import Path
import numpy as np
from ldraw_geometry import part,mesh,geometry,find,metadata,axis_present,export_ldr
from build_lift import RAXLE,RSHAFT,RBEAM,ry,rz
from build_integrated import PITCH_R,AXLE_ORIGIN,project_box
from package_model import dependencies
from render_model import blob,rgb

ROOT=Path(__file__).resolve().parent;OUT=ROOT.parent/'gripper_g1';OUT.mkdir(exist_ok=True)
I=np.eye(3);ZAX=np.array([[0,1,0],[0,0,1],[1,0,0]])
JAW=np.array([[0,0,1],[1,0,0],[0,1,0]])
MOTOR=np.array([[0,0,1],[-1,0,0],[0,-1,0]])
CROSS=np.array([[0,0,1],[1,0,0],[0,1,0]])
CUBE=10.;STROKE=20.;HARD_STROKE=24.;JAW_BIAS=math.radians(3.75)
def jaw_gap(a):return 24+math.cos(JAW_BIAS)*(40*math.sin(a)-7.2*math.cos(a))
lo,hi=-.4,0
for _ in range(60):
    a=(lo+hi)/2
    if jaw_gap(a)>CUBE:hi=a
    else:lo=a
CLOSE=(lo+hi)/2

def build(height=0,angle=CLOSE):
    pp=[];joints=[]
    def add(n,f,pos,r=I,c=71,g='01 Chassis',moving=False,**kw):
        p=part(n,f,c,pos,r,g,moving=moving,**kw);pp.append(p);return p
    def joint(a,b,pt,axis=(0,1,0),kind='pin axis'):
        joints.append(dict(a=a,b=b,point=list(pt),axis=list(axis),kind=kind))
    for side,s in [('L',1),('R',-1)]:
        add('RAIL-'+side,'32278',[-40,44*s,28],RBEAM)
        add('BRICK-RAIL-'+side,'32278',[-96,44*s,76],RBEAM)
        add('DRIVE-'+side,'95658',[64,28*s,28],MOTOR,c=15)
        for x in [-8,8]:
            add(f'DRIVE-PIN-{side}-{x}','2780',[x,40*s,28],RAXLE,c=0)
            joint('DRIVE-'+side,'RAIL-'+side,[x,0,28])
        for x in [-88,-48]:
            add(f'TOWER-{side}-{x}','40490',[x,52*s,60])
            add(f'CORNER-{side}-{x}','32526',[x+32,60*s,28],np.array([[0,0,-1],[0,1,0],[1,0,0]]))
            for xx in [x,x+16]:add(f'BASE-PIN-{side}-{x}-{xx}','6558',[xx,52*s,28],RAXLE,c=1)
            add(f'CORNER-PIN-{side}-{x}','2780',[x,56*s,44],RAXLE,c=0)
            if x!=-48:add(f'TOP-PIN-{side}-{x}','2780',[x,48*s,76],RAXLE,c=0)
            joint(f'TOWER-{side}-{x}','BRICK-RAIL-'+side,[x,0,76])
        for x in [-128,-64]:add(f'BRICK-PIN-{side}-{x}','6558',[x,40*s,76],RAXLE,c=1)
        for file,n,y,c in [('60485','DRIVE-AXLE',52,71),('56908','HUB',64,71),('41897','TIRE',64,0),('3713','WHEEL-BUSH',82,71)]:add(n+'-'+side,file,[64,y*s,28],RAXLE if file=='60485' else RSHAFT,c=c)
        add('UPPER-BRIDGE-'+side,'32278',[0,60*s,76],RBEAM)
        for x in [-48,-40]:add(f'UPPER-BRIDGE-PIN-{side}-{x}','6558',[x,52*s,76],RAXLE,c=1)
        for z in [76,92]:
            add(f'MAST-SIDE-BRIDGE-{side}-{z}','32525',[64,68*s,z],RBEAM)
            add(f'MAST-BRIDGE-AXLE-{side}-{z}','3707' if z==76 else '60485',[104,48*s,z],RAXLE)
            add(f'MAST-BRIDGE-TUBE-{side}-{z}','62462',[104,44*s,z],RAXLE)
            add(f'MAST-BRIDGE-HALF-{side}-{z}','4265c',[104,62*s,z],RSHAFT)
            for y in [24,56,76]:add(f'MAST-BRIDGE-BUSH-{side}-{z}-{y}','3713',[104,y*s,z],RSHAFT)
        for x in [40,56]:add(f'MAST-BRIDGE-REAR-PIN-{side}-{x}','2780',[x,64*s,76],RAXLE,c=0)
        for x in [56,104]:
            add(f'MAST-BRIDGE-TIE-{side}-{x}','32523',[x,76*s,84])
            for z in [76,92]:add(f'MAST-BRIDGE-TIE-PIN-{side}-{x}-{z}','2780',[x,72*s,z],RAXLE,c=0)
    add('EV3','95646',[-96,0,76],MOTOR,c=15)
    add('CASTER-SOCKET','92911',[-80,0,12],c=72);add('CASTER-BALL','99948',[-80,0,12])
    for x in [-88,-72]:
        add(f'CASTER-AXLE-{x}','3708',[x,0,28],RAXLE,c=0)
        for s in [-1,1]:
            add(f'CASTER-INNER-STOP-{x}-{s}','4265c',[x,38*s,28],RSHAFT,c=14)
            add(f'CASTER-CENTER-STOP-{x}-{s}','3713',[x,8*s,28],RSHAFT)
    # Mast: two guide axles, four cross-bore sliding blocks, and real bearing pins.
    for side,s in [('L',1),('R',-1)]:
        add('MAST-'+side,'32278',[96,32*s,96],g='02 Mast')
        add('GUIDE-'+side,'3737',[88,24*s,80],ZAX,c=0,g='03 Guides')
        for z in [48,112]:
            add(f'GUIDE-ANCHOR-{side}-{z}','6536',[88,24*s,z],ZAX,g='03 Guides')
            add(f'GUIDE-ANCHOR-PIN-{side}-{z}','2780',[96,28*s,z],RAXLE,c=0,g='03 Guides')
            joint(f'GUIDE-ANCHOR-{side}-{z}','MAST-'+side,[96,0,z])
        for z in [42]:add(f'GUIDE-RETAINER-{side}-{z}','4265c',[88,24*s,z],c=14,g='03 Guides')
        add('LOWER-STOP-'+side,'3713',[88,24*s,56],g='03 Guides')
        add('CARRIAGE-'+side,'40490',[96,16*s,72+height],g='04 Carriage',moving=True)
        for z in [64,80]:
            add(f'SLIDER-{side}-{z}','6536',[88,24*s,z+height],ZAX,g='04 Carriage',moving=True)
            add(f'SLIDER-PIN-{side}-{z}','2780',[96,20*s,z+height],RAXLE,c=0,g='04 Carriage',moving=True)
            joint(f'SLIDER-{side}-{z}','CARRIAGE-'+side,[96,0,z+height])
    for z in [72,88]:
        add('CARRIAGE-CROSS-'+str(z),'4519',[96,-16,z+height],RAXLE,g='04 Carriage',moving=True,provisional='Inner shaft retention requires physical review')
        add('SPINE-BLOCK-'+str(z),'6536',[96,-8,z+height],CROSS,g='04 Carriage',moving=True)
        add('SPINE-PIN-'+str(z),'6558',[104,-8,z+8+height],c=1,g='04 Carriage',moving=True)
        add(f'CROSS-SPACER-{z}--24','3713',[96,-24,z+height],RSHAFT,g='04 Carriage',moving=True)
    spineR=np.array([[0,1,0],[-1,0,0],[0,0,1]])
    add('RACK-SPINE','32278',[124,0,80+height],spineR,g='04 Carriage',moving=True)
    for z in [80,96]:
        add('SPINE-CROSSBAR-'+str(z),'32524',[116,0,z+height],ZAX,g='04 Carriage',moving=True)
        add('SPINE-CENTRAL-PIN-'+str(z),'2780',[120,0,z+height],c=0,g='04 Carriage',moving=True)
    add('RACK','64781',[100,0,80+height],ZAX,c=0,g='05 Lift drive',moving=True)
    for z in [32,128]:
        add('RACK-CROSSBAR-'+str(z),'32524',[116,0,z+height],ZAX,g='04 Carriage',moving=True)
        add('RACK-SPINE-PIN-'+str(z),'2780',[120,0,z+height],c=0,g='04 Carriage',moving=True)
        add('RACK-PIN-'+str(z),'6558',[108,0,z+height],c=1,g='05 Lift drive',moving=True)
        joint('RACK','RACK-CROSSBAR-'+str(z),[100,0,z+height],(1,0,0))
    add('PINION','3647',[96,0,80],RSHAFT,g='05 Lift drive')
    add('LIFT-OUTPUT','3708',[96,-4,80],RAXLE,c=0,g='05 Lift drive')
    add('LIFT-24T','3648',[96,-84,80],RSHAFT,g='05 Lift drive')
    add('LIFT-SHAFT-JOINER','59443',[96,-52,80],RSHAFT,g='05 Lift drive')
    add('LIFT-OUTER-AXLE','44294',[96,-80,80],RAXLE,g='05 Lift drive')
    for y in [-96,-76]:add('LIFT-OUTER-BEARING-'+str(y),'32316',[96,y,80],g='05 Lift drive',provisional='Outboard bearing frame attachment pending')
    for y in [-104,-68,-16,16]:add('LIFT-COLLAR-'+str(y),'3713',[96,y,80],RSHAFT,g='05 Lift drive')
    for y in [-90]:add('LIFT-COLLAR-'+str(y),'4265c',[96,y,80],RSHAFT,g='05 Lift drive')
    for y in [-8,8]:add('OUTPUT-BEARING-'+str(y),'32316',[96,y,80],g='05 Lift drive',provisional='Bearing plate anchors to mast cross ties require closure')
    add('WORM','4716',[80,-84,80],g='05 Lift drive')
    add('WORM-AXLE','3707',[80,-84,88],ZAX,c=0,g='05 Lift drive')
    for z in [64,104]:add('WORM-SUPPORT-'+str(z),'60483',[80,-84,z],JAW,g='05 Lift drive',provisional='Fixed support brace to mast pending')
    add('LIFT-MOTOR','99455',[80,-84,112],g='05 Lift drive',port='A',provisional='Front flange bracket pending')
    # Carriage motor and jaw frame travel together. All jaw geometry uses one transform.
    for z in [40,48]:add('JAW-BEARING-'+str(z),'32524',[160,0,z+height],np.array([[1,0,0],[0,0,1],[0,-1,0]]),g='06 Gripper frame',moving=True)
    for side,s in [('L',1),('R',-1)]:
        add('GRIP-BRIDGE-L-'+side,'32526',[128,8*s,48+height],np.array([[0,0,-1],[0,1,0],[1,0,0]]),g='06 Gripper frame',moving=True)
        for z in [48,64]:add(f'GRIP-CARRIAGE-PIN-{side}-{z}','2780',[96,12*s,z+height],RAXLE,c=0,g='06 Gripper frame',moving=True)
        for z in [48,56]:add(f'GRIP-BRIDGE-BEAM-{side}-{z}','40490',[144,32*s,z+height],RBEAM,g='06 Gripper frame',moving=True)
        for x in [112,128]:
            add(f'GRIP-L-AXLE-{side}-{x}','3706',[x,24*s,48+height],RAXLE,c=0,g='06 Gripper frame',moving=True)
            for y in [16,24]+([40] if x==112 else []):add(f'GRIP-L-SPACER-{side}-{x}-{y}','3713',[x,y*s,48+height],RSHAFT,g='06 Gripper frame',moving=True)
            for y in [2,46]:add(f'GRIP-L-RETAINER-{side}-{x}-{y}','4265c',[x,y*s,48+height],RSHAFT,g='06 Gripper frame',moving=True)
        for x in [128,160]:
            add(f'GRIP-TIE-{side}-{x}','32523',[x,40*s,56+height],g='06 Gripper frame',moving=True)
            for z in [48,56]:
                if x==128 and z==48:continue
                add(f'GRIP-TIE-PIN-{side}-{x}-{z}','2780',[x,36*s,z+height],RAXLE,c=0,g='06 Gripper frame',moving=True)
        add('GRIP-CROSSBLOCK-'+side,'6536',[160,24*s,56+height],np.array([[0,-1,0],[0,0,-1],[1,0,0]]),g='06 Gripper frame',moving=True)
        add('GRIP-CROSSBLOCK-PIN-'+side,'2780',[152,28*s,56+height],RAXLE,c=0,g='06 Gripper frame',moving=True)
        add('GRIP-CROSSBLOCK-AXLE-'+side,'32073',[160,24*s,52+height],ZAX,g='06 Gripper frame',moving=True)
        for z in [34,70]:add(f'GRIP-CROSSBLOCK-HALF-{side}-{z}','4265c',[160,24*s,z+height],g='06 Gripper frame',moving=True)
    add('GRIP-MOTOR-CARRIER','32524',[160,0,64+height],np.array([[1,0,0],[0,0,1],[0,-1,0]]),g='06 Gripper frame',moving=True)
    add('GRIP-MOTOR-PLATE','32526',[160,-16,72+height],np.array([[1,0,0],[0,0,1],[0,-1,0]]),g='06 Gripper frame',moving=True)
    add('GRIP-MOTOR-LONG-PIN','6558',[160,8,72+height],ZAX,c=1,g='06 Gripper frame',moving=True)
    add('GRIP-MOTOR-SECOND-PIN','2780',[168,16,76+height],ZAX,c=0,g='06 Gripper frame',moving=True)
    add('GRIP-MOTOR-PLATE-PIN','2780',[160,0,68+height],ZAX,c=0,g='06 Gripper frame',moving=True)
    for s,side in [(1,'L'),(-1,'R')]:
        pivot=np.array([160.,12*s+4,3.]);a=s*angle+JAW_BIAS
        rot=rz(a);group='07 Jaws'
        # For G1 geometry, phase is displayed explicitly; tooth clock compatibility is checked separately.
        add('JAW-GEAR-'+side,'3648',pivot+[0,0,29+height],rot,g=group,moving=True,jaw=side,pivot=pivot.tolist())
        add('JAW-AXLE-'+side,'3737' if side=='L' else '60485',pivot+[0,0,(42 if side=='L' else 38)+height],rot@ZAX,g=group,moving=True,jaw=side,pivot=pivot.tolist())
        add('JAW-LOWER-RETAINER-'+side,'4265c',pivot+[0,0,5+height],g=group,moving=True)
        if side=='R':add('JAW-PASSIVE-UPPER-BUSH','3713',pivot+[0,0,69+height],g=group,moving=True)
        add('JAW-KEY-'+side,'60483',pivot+rot@np.array([0,0,19+height]),rot@JAW,g=group,moving=True,jaw=side,pivot=pivot.tolist())
        add('JAW-'+side,'32316',pivot+rot@np.array([16,0,11+height]),rot@JAW,g=group,moving=True,jaw=side,pivot=pivot.tolist())
        add('JAW-KEY-PIN-'+side,'2780',pivot+rot@np.array([8,0,15+height]),ZAX,c=0,g=group,moving=True,jaw=side,pivot=pivot.tolist())
        add('RUBBER-'+side,'45590',pivot+rot@np.array([16,0,3+height]),rot,c=0,g=group,moving=True,jaw=side,pivot=pivot.tolist())
        for t in [16,24]:add(f'RUBBER-AXLE-{side}-{t}','32062',pivot+rot@np.array([t,0,7+height]),ZAX,c=4,g=group,moving=True,jaw=side,pivot=pivot.tolist())
    add('GRIP-MOTOR','99455',[160,16,76+height],g='06 Gripper frame',moving=True,port='D')
    # Specified fixed sensors, with actual sensor shapes; exact brackets flagged where unresolved.
    add('GYRO','99380',[-112,0,100],ZAX,g='08 Sensors',port='S2',provisional='Yaw-axis orientation modeled; rigid bracket closure pending')
    sensorR=np.array([[0,1,0],[0,0,-1],[-1,0,0]]) # native -Z points +Y; ultrasonic revised below
    front=np.array([[0,0,-1],[1,0,0],[0,-1,0]])
    add('ULTRASONIC','95652',[128,0,176],front,g='08 Sensors',port='S4',provisional='Front bracket and tiny-cube echo require validation')
    add('TOUCH','95648',[136,-56,13],np.array([[0,1,0],[1,0,0],[0,0,-1]]),g='08 Sensors',port='S3',provisional='Fixed bracket and real trip point pending')
    add('SWITCH-CAM','32316',[120,-48,48+height],RBEAM,c=4,g='04 Carriage',moving=True)
    for x in [112,128]:add(f'SWITCH-CAM-PIN-{x}','6558',[x,-40,48+height],RAXLE@np.diag([-1,-1,1]),c=1,g='04 Carriage',moving=True)
    add('CAMERA','g1-camera',[80,0,204],c=14,g='08 Sensors',external=True,port='S1',provisional='NXTCam5 envelope only: 50x50x30 mm is an allowance, not manufacturer measurement')
    add('CUBE','g1-cube',[180,4+20*math.sin(JAW_BIAS)*math.cos(CLOSE),5],g='09 Target',external=True,fixture=True)
    # Body stance from existing tire/caster geometry; prismatic axis tilted 1.195 degrees.
    for p in pp:
        if p.get('fixture'):continue
        if p['group']!='01 Chassis':
            p['position'][2]+=4
            if p['group'].startswith(('06','07')):p['position'][2]-=8
        if p['group']!='01 Chassis' and p['id'].startswith(('MAST','GUIDE','LOWER-STOP','CARRIAGE','SLIDER','SPINE-BLOCK','SPINE-PIN','CROSS-SPACER','GRIP-BRIDGE','GRIP-CARRIAGE','GRIP-L-','GRIP-TIE','SWITCH')):p['position'][0]+=8
        if p['id'].startswith(('PINION','LIFT-OUTPUT','LIFT-24T','OUTPUT-BEARING','WORM','LIFT-MOTOR','LIFT-OUTER','LIFT-SHAFT','LIFT-COLLAR')):p['position'][0]-=2
        phase=-height*2*math.pi/(8*3.2)
        if p['id'] in ['PINION','LIFT-OUTPUT','LIFT-24T','LIFT-OUTER-AXLE','LIFT-SHAFT-JOINER'] or p['id'].startswith('LIFT-COLLAR'):p['rotation']=(ry(phase)@p['rotation']).tolist()
        if p['id'] in ['WORM','WORM-AXLE']:p['rotation']=(rz(-24*phase)@p['rotation']).tolist()
        p['position']=(PITCH_R@(np.array(p['position'])-AXLE_ORIGIN)+AXLE_ORIGIN).tolist()
        p['rotation']=(PITCH_R@p['rotation']).tolist()
    for j in joints:
        if j['a'].startswith(('GUIDE','SLIDER')):j['point'][0]+=8
        if j['a'].startswith(('GUIDE','SLIDER','RACK')):j['point'][2]+=4
    return pp,joints

def run():
    project_box('g1-camera',[50,50,30]);project_box('g1-cube',[10,10,10])
    pp,joints=build();(OUT/'assembly.json').write_text(json.dumps(pp,indent=2));(OUT/'connections.json').write_text(json.dumps(joints,indent=2))
    export_ldr(pp,OUT/'gripper-g1.ldr','G1 GRIPPER REDESIGN - engineering candidate, unresolved joints in REVIEW.html')
    text=(OUT/'gripper-g1.ldr').read_text().replace('Unmounted interfaces and remaining checks are documented in Phase-2-Review.md.','Unresolved interfaces and validation limits are documented in REVIEW.html.')
    (OUT/'gripper-g1.ldr').write_text(text)
    lines=['0 FILE gripper-g1.ldr',text,'0 NOFILE']
    for f in sorted(dependencies(pp)):lines+=['0 FILE '+f,find(f).read_text(encoding='utf-8-sig',errors='replace'),'0 NOFILE']
    (OUT/'gripper-g1.mpd').write_text('\n'.join(lines),encoding='utf-8')
    counts=Counter(p['file'] for p in pp if not p.get('external'))
    with (OUT/'parts.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['LDraw design','Quantity','Description'])
        for k,n in sorted(counts.items()):w.writerow([k,n,metadata(k)['description']])
    geoms={}
    for f in sorted({p['file'] for p in pp}):
        t,c=geometry(f);t=t*.4;ns=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-12)
        cc=np.array([rgb(k) if k!=16 else [-1,-1,-1] for k in c])
        geoms[f]=dict(v=blob(t.reshape(-1,3)),n=blob(np.repeat(ns,3,axis=0)),c=blob(np.repeat(cc,3,axis=0)),count=len(t)*3)
    # 7 independent lift positions x 9 independent jaw angles, one assembly definition.
    poses=[]
    for h in np.linspace(0,STROKE,7):
        poses.append([[np.r_[np.array(p['rotation']).reshape(-1),p['position']].round(6).tolist() for p in build(h,a)[0]] for a in np.linspace(CLOSE,math.radians(20),9)])
    data=dict(parts=pp,geometries=geoms,grid=poses,palette={str(k):rgb(k).tolist() for k in [0,1,4,14,15,71,72]},close=math.degrees(CLOSE),stroke=STROKE)
    template=(ROOT/'gripper-template.html').read_text(encoding='utf-8')
    (OUT/'Gripper-G1.html').write_text(template.replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf-8')
    (OUT/'configuration.json').write_text(json.dumps(dict(cube=dict(width_mm=10,depth_mm=10,height_mm=10,mass_g=None,measurement_status='User estimate'),lift=dict(normal_travel_mm=20,hard_travel_mm=24,transmission='single-start 4716 worm / 24T / 8T rack pinion',reduction=24,power_off_holding='UNVERIFIED - no no-drop claim'),gripper=dict(closed_angle_deg=math.degrees(CLOSE),open_angle_deg=20),ports={'A':'lift','B':'left drive','C':'right drive','D':'gripper','S1':'NXTCam5','S2':'gyro','S3':'touch','S4':'ultrasonic'}),indent=2))
    print('G1 generated:',len(pp),'instances;',sum(counts.values()),'LEGO pieces;',len(joints),'registered connection axes')

if __name__=='__main__':run()
