"""Nominal (unpitched) placements for removable continuation bench assemblies.

Keep both published revisions intact. Only this companion uses these adjustments.
"""
import csv
import json
from collections import Counter
from pathlib import Path
import numpy as np
from build_lift import RAXLE, RBEAM, RSHAFT
from build_integrated import AXLE_ORIGIN, PITCH_R
from ldraw_geometry import part

CAD = Path(__file__).resolve().parent
DESIGN = CAD.parent
OUT = DESIGN / 'continuation'


def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def placements(folder):
    parts = json.loads((DESIGN / folder / 'assembly.json').read_text())
    for p in parts:
        if not p.get('fixture'):
            p['position'] = (PITCH_R.T @ (p['position'] - AXLE_ORIGIN) + AXLE_ORIGIN).round(8).tolist()
            p['rotation'] = (PITCH_R.T @ p['rotation']).round(8).tolist()
    return {p['id']: p for p in parts}


def model():
    base = placements('drive_base')
    draft = placements('gripper_g1')
    later = {k:p for k,p in draft.items() if not p.get('external') and
             (p['group'] != '01 Chassis' or k.startswith(('UPPER-BRIDGE-', 'MAST-')))}
    stock = {r['LDraw design']:r for r in records(DESIGN / 'drive_base/all-parts.csv')}
    def tally(pp):
        return Counter(p['file'][:-4] for p in pp.values())
    for column, pp in [('Drive base now', base), ('Later modules', later)]:
        assert tally(pp) == Counter({k:int(r[column]) for k,r in stock.items()})
    assert len(base)==83 and len(later)==200 and not base.keys() & later.keys()
    p = {**base, **later}
    def add(k, design, xyz, rot, group):
        assert k not in p
        p[k] = part(k, design, {'2780':0,'6558':1}.get(design,71), xyz, rot, group,
                    moving=group in {"04 Carriage","06 Gripper frame","07 Jaws"})
    for side,s in [('L',1),('R',-1)]:
        # Relocate the existing 2L top pin. The longer pin now also holds the extension.
        p[f'TOP-PIN-{side}--48']['position'] = [-24,s*56,76]
        add(f'BRIDGE-PACKER-{side}','32523',[-32,s*52,76],RBEAM,'01 Chassis')
        for x in [-48,-40]:
            p[f'UPPER-BRIDGE-PIN-{side}-{x}']['rotation'] = (RAXLE @ np.diag([-s,-s,1])).tolist()
        for z in [76,92]:
            shaft = p[f'MAST-BRIDGE-AXLE-{side}-{z}']
            shaft.update(file='60485.dat',position=[104,64*s,z])
            p[f'MAST-BRIDGE-BUSH-{side}-{z}-24']['position'][1] = 32*s
            del p[f'MAST-BRIDGE-BUSH-{side}-{z}-56']
            p[f'MAST-BRIDGE-TUBE-{side}-{z}']['position'][1] = 52*s
        p[f'MAST-{side}']['position'][1] = 40*s
        for z in [48,112]:
            add(f'ANCHOR-PACKER-{side}-{z}','32523',[104,32*s,z+12],np.eye(3),'03 Guides')
            add(f'ANCHOR-PACKER-PIN-{side}-{z}','2780',[104,36*s,z+20],RAXLE,'03 Guides')
            p[f'GUIDE-ANCHOR-PIN-{side}-{z}'].update(file='6558.dat',color=1,
                position=[104,32*s,z+4],rotation=(RAXLE @ np.diag([s,s,1])).tolist())
        # Raise the upper anchor one pitch. Its packer hangs down to avoid the
        # ultrasonic bracket. A kit 12L guide keeps full lower-block engagement.
        p[f'GUIDE-{side}'].update(file='3708.dat',position=[96,24*s,88])
        for n,z in [(f'GUIDE-ANCHOR-{side}-112',124),(f'GUIDE-ANCHOR-PIN-{side}-112',124),
                    (f'ANCHOR-PACKER-{side}-112',116),(f'ANCHOR-PACKER-PIN-{side}-112',108)]:
            p[n]['position'][2] = z
        p[f'GRIP-L-AXLE-{side}-112']['position'][1] = 28*s
        del p[f'GRIP-L-RETAINER-{side}-112-2']
        for x,new_x in [(56,64),(104,88)]:
            for suffix in [f'TIE-{side}-{x}',f'TIE-PIN-{side}-{x}-76',f'TIE-PIN-{side}-{x}-92']:
                p['MAST-BRIDGE-'+suffix]['position'][0] = new_x
    # The crossed output shaft, rack and one-sided rack support are superseded.
    for n in list(p):
        if p[n]['group']=='05 Lift drive' or n.startswith(('RACK-', 'CARRIAGE-CROSS-', 'SPINE-', 'CROSS-SPACER-')):
            del p[n]
    add('SONAR-BRACKET','32526',[136,-48,156],[[0,0,-1],[0,-1,0],[-1,0,0]],'08 Sensors')
    p['ULTRASONIC']['position'] = [128,-56,156]
    for x,z in [(104,140),(104,156),(120,156),(136,156)]:
        y = -44 if x==104 else -52
        add(f'SONAR-PIN-{x}-{z}','2780',[x,y,z],RAXLE,'08 Sensors')
    # The gyro uses round pin sockets in the flat-lid EV3 underside.
    vertical_pin = [[0,1,0],[0,0,1],[1,0,0]]
    p['GYRO']['position'] = [-144,0,28]
    add('GYRO-PLATE','32524',[-144,0,36],p['JAW-BEARING-48']['rotation'],'08 Sensors')
    for y,z in [(-16,40),(16,40),(-8,32),(8,32)]:
        add(f'GYRO-PIN-{y}-{z}','2780',[-144,y,z],vertical_pin,'08 Sensors')
    p['TOUCH'].update(position=[104,-64,20],rotation=(np.diag([-1,-1,1]) @ p['TOUCH']['rotation']).tolist())
    add('TOUCH-POST','32524',[104,-48,44],np.eye(3),'08 Sensors')
    add('TOUCH-PACKER','60483',[104,-56,20],np.eye(3),'08 Sensors')
    add('TOUCH-AXLE','32073',[104,-56,20],RAXLE,'08 Sensors')
    for y in [-72,-40]:
        add(f'TOUCH-BUSH-{y}','3713',[104,y,20],RSHAFT,'08 Sensors')
    for z in [44,60]:
        add(f'TOUCH-POST-PIN-{z}','2780',[104,-44,z],RAXLE,'08 Sensors')
    add('TOUCH-TAB-PIN','6558',[104,-56,28],RAXLE,'08 Sensors')
    add('TRIP-PAD','32523',[120,-56,52],RBEAM,'04 Carriage')
    for x in [112,128]:
        add(f'TRIP-PAD-PIN-{x}','2780',[x,-52,52],RAXLE,'04 Carriage')
    p['GRIP-MOTOR-LONG-PIN']['rotation'] = (np.array(vertical_pin) @ np.diag([-1,-1,1])).tolist()
    # Keep the passive pivot collar and gear teeth clear of the motor plate
    # and the retainers below the outer shafts.
    p['GRIP-MOTOR-PLATE'].update(position=[192,16,68],rotation=[[0,0,-1],[-1,0,0],[0,1,0]])
    p['JAW-BEARING-40']['file'] = '32316.dat'
    for y in [-16,0]:
        add(f'JAW-BEARING-LINK-{y}','2780',[160,y,40],[[0,1,0],[0,0,1],[1,0,0]],'06 Gripper frame')
    from verify_gripper_g1 import STOCK
    core,expansion,extra,_ = STOCK['3705']
    stock['3705'] = {'Part':'4L cross axle','Drive base now':'0','Later modules':'0',
                     'Reference allowance incl. authorized motor':str(core+expansion+extra)}
    for side in ['L','R']:
        p[f'GRIP-CROSSBLOCK-AXLE-{side}'].update(file='3705.dat')
        p[f'GRIP-CROSSBLOCK-AXLE-{side}']['position'][2] = 52
        p[f'GRIP-CROSSBLOCK-HALF-{side}-34']['position'][2] = 38
    del p['GRIP-TIE-PIN-R-128-56']  # the cam's 3L pin now owns this hole
    add('CAM-PACKER','60483',[112,-40,52],RBEAM,'04 Carriage')
    for x in [112,128]:
        p[f'SWITCH-CAM-PIN-{x}']['rotation'] = RAXLE.tolist()
    for n,port in [('DRIVE-L','B'),('DRIVE-R','C')]:
        p[n]['port'] = port
    p['GYRO']['provisional'] = 'Flat-lid socket depth, cable and battery access require a bench check'
    p['TOUCH']['provisional'] = 'Bracket geometry modeled; real trip, release and available overtravel unverified'
    p['ULTRASONIC']['provisional'] = 'Bracket geometry modeled; confirm view, cable and actual target return'
    from integrated_g1 import fit
    fit(p,stock)
    # Use the same half-bush color as the released drive base.
    half_bush_color, = {p[n]['color'] for n in base if p[n]['file']=='4265c.dat'}
    for q in p.values():
        if q['file']=='4265c.dat':
            q['color']=half_bush_color
    assert {q['file'][:-4] for q in p.values() if not q.get('external')} <= set(stock)
    return p, set(base), stock
