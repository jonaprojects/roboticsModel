"""Integrated G1 crank and camera. All dimensions and placements here are in mm."""
from math import sin, cos, atan2, degrees, sqrt
import numpy as np
from build_lift import RAXLE, RBEAM, RSHAFT, ry, rz
from build_integrated import PITCH_R, AXLE_ORIGIN
from ldraw_geometry import part
from gripper_g1 import CLOSE
from package_model import STOCK as CORE

I=np.eye(3)
# Braced camera frame, three pitches back and four down from the pivot.
FRONT=np.array([.8,0,-.6])
UP=np.array([.6,0,.8])
Y=np.array([0.,1.,0.])
TILT=np.column_stack((FRONT,Y,UP))
ORIGIN=np.array([200.,0.,196.])
CAMERA='mindsensors-nxtcam-v5'
def angle(height):
    """Forward branch of the 16 mm crank, 64 mm link and offset slider."""
    lo,hi=-1.,1.25
    for _ in range(60):
        a=(lo+hi)/2
        z=148+16*sin(a)-sqrt(64**2-(16-16*cos(a))**2)
        if z < 76+height:lo=a
        else:hi=a
    return (lo+hi)/2

def crank(p,h):
    a=angle(h)
    r=ry(-a)
    end=np.array([88+16*cos(a),0,148+16*sin(a)])
    foot=np.array([104,0,76+h])
    def pose(n,pos,rot):
        p[n]=dict(p[n],position=list(pos),rotation=rot.tolist())
    for n,y,rot in [('LIFT-CRANK',8,RBEAM),('LIFT-KEY',16,RBEAM),
                    ('LIFT-OUTPUT',20,RAXLE),('LIFT-BUSH',0,RSHAFT),('LIFT-SPACER',24,RSHAFT),
                    ('LIFT-KEY-PIN',12,RAXLE),('LIFT-PIVOT',4,RAXLE)]:
        d={'LIFT-CRANK':8,'LIFT-KEY-PIN':8,'LIFT-PIVOT':16}.get(n,0)
        pose(n,[88+d*cos(a),y,148+d*sin(a)],r@rot)
    pose('LIFT-LINK',(end+foot)/2,ry(atan2(end[0]-foot[0],end[2]-foot[2])))

def state(p,h=0,jaw=CLOSE,installed=False):
    current={}
    for n,q in p.items():
        a=np.array(q['position']); r=np.array(q['rotation'])
        if q.get('moving'): a=a+[0,0,h]
        if 'jaw' in q:
            turn=rz((jaw-CLOSE)*(1 if q['jaw']=='L' else -1))
            pivot=np.array(q['pivot'])
            a=pivot+turn@(a-pivot);r=turn@r
        current[n]=dict(q,position=a.tolist(),rotation=r.tolist())
    crank(current,h)
    if installed:
        for q in current.values():
            q['position']=(PITCH_R@(q['position']-AXLE_ORIGIN)+AXLE_ORIGIN).tolist()
            q['rotation']=(PITCH_R@q['rotation']).tolist()
    return current

def fit(p,stock):
    stock['3673']={'Part':'Gray 2L smooth pivot pin','Drive base now':'0','Later modules':'0',
                   'Reference allowance incl. authorized motor':str(CORE['3673.dat'][1])}
    def add(n,f,pos,r=I,col=71,group='05 Lift drive',**kw):
        assert n not in p,n
        p[n]=part(n,f,{'2780':0,'6558':1,'3673':7}.get(f,col),pos,r,group,**kw)
    # Sliding holes must be round. The moving block's keyed bore grips the
    # little side axle with a bush on the inboard end. Fixed blocks stay keyed.
    for side,s in [('L',1),('R',-1)]:
        # Use a round 2L tube as the uninterrupted gap on the fully capped
        # forward gripper shafts. Save four full bushes for the link.
        p[f'GRIP-L-SPACER-{side}-128-16'].update(file='62462.dat',position=[136,20*s,44])
        del p[f'GRIP-L-SPACER-{side}-128-24']
        for z in [64,80]:
            p[f'SLIDER-{side}-{z}'].update(position=[104,24*s,z+4],rotation=[[0,-1,0],[1,0,0],[0,0,1]])
            p[f'SLIDER-PIN-{side}-{z}'].update(file='4519.dat',color=71,position=[104,16*s,z+4])
            add(f'SLIDE-LOCK-{side}-{z}','3713',[104,8*s,z+4],RSHAFT,group='04 Carriage',moving=True)
    # 7L cross pin, two outer collars, two spacers and the link in the middle.
    add('LIFT-CROSS','44294',[104,0,76],RAXLE,moving=True)
    for y in [-24,-8,8,24]:
        add(f'LIFT-CROSS-BUSH-{y}','3713',[104,y,76],RSHAFT,moving=True)
    add('LIFT-LINK','40490',[0,0,0])
    add('LIFT-BRACKET','32526',[72,32,148],[[0,0,1],[0,1,0],[-1,0,0]])
    for z in [132,148]:add(f'LIFT-BRACKET-PIN-{z}','2780',[104,36,z],RAXLE)
    add('LIFT-MOTOR','99455',[88,36,148],RSHAFT,15,port='A')
    for x in [80,96]:add(f'LIFT-MOTOR-PIN-{x}','2780',[x,36,148],RAXLE)
    for n,f in [('CRANK','32523'),('KEY','60483'),('OUTPUT','3706'),('BUSH','3713'),
                ('SPACER','3713'),('KEY-PIN','2780'),('PIVOT','3673')]:
        add('LIFT-'+n,f,[0,0,0])
    crank(p,0)
    def cam(n,f,pos,r=I):
        add('CAM-'+n,f,pos,r,group='09 Camera mount')
    for side,s in [('L',1),('R',-1)]:
        cam('POST-'+side,'40490',[104,48*s,172])
        if side=='L':
            for z in [140,156]:cam(f'POST-PIN-{z}','2780',[104,44,z],RAXLE)
        else:
            for k in ['SONAR-BRACKET','ULTRASONIC','SONAR-PIN-120-156','SONAR-PIN-136-156']:
                p[k]['position'][1]-=8
            for z in [140,156]:
                p[f'SONAR-PIN-104-{z}'].update(file='6558.dat',color=1,position=[104,-48,z],rotation=RAXLE.tolist())
        cam('ELBOW-'+side,'32526',[136,40*s,196],[[0,0,-1],[0,-1,0],[-1,0,0]])
        for z in [180,196]:cam(f'ELBOW-PIN-{side}-{z}','2780',[104,44*s,z],RAXLE)
        cam('ARM-'+side,'32525',[160,32*s,196],RBEAM)
        for x in [120,136]:cam(f'ARM-PIN-{side}-{x}','2780',[x,36*s,196],RAXLE)
        # Native X is the keyed bore. Native Z is the round through-hole.
        cam('HINGE-'+side,'6536',ORIGIN+24*s*Y,np.column_stack((Y,UP,FRONT)))
        cam('PLATE-PIN-'+side,'2780',ORIGIN+24*s*Y+8*UP+4*FRONT,TILT)
        cam('STUD-'+side,'32073',ORIGIN+16*s*Y+8*UP+16*FRONT,TILT)
        for d in [0,28]:
            cam(f'CLIP-{side}-{d}','3713',ORIGIN+16*s*Y+8*UP+d*FRONT,np.column_stack((Y,UP,FRONT)))
    cam('SHAFT','3708',ORIGIN+8*Y,TILT@RAXLE)
    cam('ANGLE-KEY','60483',ORIGIN+40*Y,TILT@np.diag([-1,1,-1]))
    cam('BRACE','32524',ORIGIN+48*Y-24*UP,TILT)
    cam('DROP','32526',[176,40,164],[[-1,0,0],[0,-1,0],[0,0,1]])
    for x in [160,176]:cam(f'DROP-PIN-{x}','2780',[x,36,196],RAXLE)
    cam('LOW-PIN','2780',[176,44,164],RAXLE)
    cam('KEY-PIN','2780',ORIGIN+44*Y-8*UP,RAXLE)
    for y in [-38,54]:cam(f'CAP-{y}','4265c',ORIGIN+y*Y,TILT@RSHAFT)
    cam('PLATE','32524',ORIGIN+8*FRONT+8*UP,np.column_stack((UP,FRONT,Y)))
    add('CAMERA',CAMERA,ORIGIN+12*FRONT+8*UP,TILT,0,'09 Camera mount',
        port='S1',external=True,provisional='Mindsensors NXTCam-v5 reference shape. Confirm hole pitch and thickness before fitting.')
    return p
