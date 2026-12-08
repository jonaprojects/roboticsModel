"""Mechanical candidate audit. REVIEW is never converted to a build-ready PASS."""
import json,math,csv,hashlib
from collections import Counter
import numpy as np
from gripper_g1 import build,OUT,ROOT,CLOSE,JAW_BIAS,jaw_gap,STROKE
from ldraw_geometry import mesh,axis_present,metadata
from build_integrated import PITCH_R,AXLE_ORIGIN

# Shape-equivalent colors pooled. Counts from linked LEGO element surveys;
# the extra Medium Motor is the only extra motor explicitly authorized.
# design: (core, expansion, additional, element reference)
STOCK={
'2780':(60,170,0,'4121715'),'32062':(10,22,0,'4142865'),'32073':(6,8,0,'4211639'),'32278':(6,13,0,'4542578'),
'32316':(4,5,0,'4211651'),'32523':(18,2,0,'4142822 / 4153718 / 4509376 / 4153707 / 6007973'),
'32524':(4,16,0,'4495930'),'32525':(4,6,0,'4611705'),'32526':(6,6,0,'4585040 / 4211713'),
'4716':(2,0,0,'4211510 (verify actual worm variant)'), '3647':(4,0,0,'4514559; expansion not needed'),
'3648':(4,3,0,'4514558'),'3705':(4,5,0,'370526'),'3706':(4,1,0,'370626'),
'3707':(2,1,0,'370726'),'3708':(2,1,0,'370826'),'3713':(10,45,0,'4211622'),
'3737':(2,1,0,'373726'),'40490':(6,7,0,'4211866'),'41897':(2,2,0,'6035364'),
'4265c':(10,16,0,'4239601'),'44294':(5,2,0,'4211805'),'4519':(0,12,0,'4211815; core studded variant excluded'),
'45590':(4,0,0,'4198367'),'56908':(2,2,0,'4634091'),'59443':(6,4,0,'4513174'),'60483':(4,6,0,'6006140'),
'60485':(2,5,0,'4535768'),'62462':(4,2,0,'4526985'),'64781':(0,2,0,'4540906'),
'6536':(8,4,0,'4211775'),'6558':(30,33,0,'4514553'),'92911':(1,0,0,'4610380'),
'95646':(1,0,0,'6009996'),'95648':(2,0,0,'6008472'),'95652':(1,0,0,'6008924'),
'95658':(2,0,0,'6009430'),'99380':(1,0,0,'6008916'),'99455':(1,0,1,'6008577 + team extra motor'),
'99948':(1,0,0,'6023956')}

def raw(parts):
    for p in parts:
        if p.get('fixture'):continue
        p['position']=(PITCH_R.T@(np.array(p['position'])-AXLE_ORIGIN)+AXLE_ORIGIN).tolist()
        p['rotation']=(PITCH_R.T@p['rotation']).tolist()
    return {p['id']:p for p in parts}

def run():
    checks=[]
    def ck(n,ok,**detail):checks.append(dict(check=n,status='PASS' if bool(ok) else 'FAIL',**detail))
    pp,j=build();ids=[p['id'] for p in pp];counts=Counter(p['file'][:-4] for p in pp if not p.get('external'))
    ck('Unique instance IDs',len(ids)==len(set(ids)))
    ck('Four motors',counts.get('95658')==2 and counts.get('99455')==2)
    ck('Four specified inputs',sorted(p['port'] for p in pp if p.get('port','').startswith('S'))==['S1','S2','S3','S4'])
    ck('No color sensor / no original forks',not any(p['file']=='95650.dat' or p['id'].startswith('FORK-') for p in pp))
    ck('Proper rigid transforms',all(np.allclose(np.array(p['rotation']).T@p['rotation'],np.eye(3),atol=1e-8) and abs(np.linalg.det(p['rotation'])-1)<1e-8 for p in pp))
    inventory=[]
    for file,n in sorted(counts.items()):
        stock=STOCK.get(file)
        row=dict(design=file,required=n,core=stock[0] if stock else None,expansion=stock[1] if stock else None,authorized_extra=stock[2] if stock else None,element_reference=stock[3] if stock else None,
                 description=metadata(file+'.dat')['description'],status='PASS' if stock and n<=sum(stock[:3]) else 'REVIEW',shortfall=max(0,n-sum(stock[:3])) if stock else None)
        inventory.append(row)
    ck('Modeled inventory quantities within listed allowances',all(r['status']=='PASS' for r in inventory),shortfalls=[r for r in inventory if r['status']!='PASS'])
    with (OUT/'inventory-check.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=inventory[0].keys());w.writeheader();w.writerows(inventory)
    (OUT/'inventory-check.json').write_text(json.dumps(inventory,indent=2))
    rr=raw(build()[0])
    for n in ['LIFT-OUTPUT','LIFT-OUTER-AXLE','LIFT-SHAFT-JOINER','LIFT-24T','LIFT-OUTER-BEARING--76','LIFT-OUTER-BEARING--96']:
        ck('Lift output coaxial origin '+n,abs(rr[n]['position'][0]-94)<1e-6 and abs(rr[n]['position'][2]-84)<1e-6)
    for n in ['OUTPUT-BEARING--8','OUTPUT-BEARING-8','LIFT-OUTER-BEARING--76','LIFT-OUTER-BEARING--96']:
        ck('Lift output bearing bore '+n,axis_present(rr[n],[94,0,84],[0,1,0]))
    ck('Motor D flange Y pin',axis_present(rr['GRIP-MOTOR'],[160,8,72],[0,0,1]) and axis_present(rr['GRIP-MOTOR-PLATE'],[160,8,72],[0,0,1]) and axis_present(rr['GRIP-MOTOR-CARRIER'],[160,8,72],[0,0,1]))
    ck('Motor D second flange pin',axis_present(rr['GRIP-MOTOR'],[168,16,72],[0,0,1]) and axis_present(rr['GRIP-MOTOR-PLATE'],[168,16,72],[0,0,1]))
    for jj in j:
        ck('Registered source-hole alignment: '+jj['a']+' / '+jj['b']+str(jj['point']),axis_present(rr[jj['a']],jj['point'],jj['axis']) and axis_present(rr[jj['b']],jj['point'],jj['axis']),connection=jj)
    for s,side in [(1,'L'),(-1,'R')]:
        for z in [76,92]:ck(f'Mast bridge axes {side}/{z}',axis_present(rr['MAST-'+side],[104,0,z],[0,1,0]) and axis_present(rr[f'MAST-SIDE-BRIDGE-{side}-{z}'],[104,0,z],[0,1,0]))
        y=12*s+4
        for z in [40,48]:ck(f'Jaw pivot bearings {side}/{z}',axis_present(rr['JAW-BEARING-'+str(z)],[160,y,0],[0,0,1]))
    ck('24T jaw pitch-center distance',abs(np.linalg.norm(np.array(rr['JAW-GEAR-L']['position'])-rr['JAW-GEAR-R']['position'])-24)<1e-8)
    ck('Nominal rubber gap equals 10 mm cube estimate',abs(jaw_gap(CLOSE)-10)<1e-6,gap_mm=jaw_gap(CLOSE),jaw_bias_degrees=math.degrees(JAW_BIAS))
    ck('Gripper opens beyond target cube',jaw_gap(math.radians(20))>20,open_gap_mm=jaw_gap(math.radians(20)))
    ck('Guide stroke leaves 4 mm upper stop margin',STROKE==20 and 84+20<108,hard_stroke_mm=24,normal_stroke_mm=20)
    identities=[];floors=[];independence=[]
    samples=[(h,a) for h in np.linspace(0,20,7) for a in np.linspace(CLOSE,math.radians(20),9)]
    fixed_ids={p['id']:p for p in build()[0] if not p.get('moving') and not p.get('fixture')}
    for h,a in samples:
        state,_=build(h,a);identities.append([p['id'] for p in state]==ids)
        independence.extend(np.allclose(p['position'],fixed_ids[p['id']]['position']) for p in state if p['id'] in fixed_ids)
        if h in [0,20]:
            for p in state:
                if p.get('external'):continue
                z=float(mesh(p)[0][:,:,2].min())
                if z<-.05:floors.append(dict(height=h,angle=math.degrees(a),part=p['id'],minimum_z_mm=z))
    ck('Consistent geometry across 63 independent lift/jaw combinations',all(identities),combinations=63)
    ck('Fixed sensors, chassis and lift drive do not move with jaws/carriage',all(independence))
    ck('Floor clearance over 18 boundary configurations',not floors,intrusions=floors)
    check_parts=raw(build(20,CLOSE)[0]);delta=np.array(check_parts['GRIP-MOTOR']['position'])-rr['GRIP-MOTOR']['position']
    ck('Gripper motor travels 20 mm on straight guide axis',np.allclose(delta,[0,0,20]),local_delta_mm=delta.tolist())
    provisional=[dict(id=p['id'],reason=p['provisional']) for p in pp if p.get('provisional')]
    report=dict(revision='G1',status='ENGINEERING DRAFT - NOT CLEARED FOR PHYSICAL CONSTRUCTION',summary=dict(Counter(c['status'] for c in checks)),checks=checks,
                physical_lego_pieces=sum(counts.values()),cube={'size_mm':[10,10,10],'mass_g':None,'source':'User estimate: 1 cm cube'},
                unresolved_interfaces=provisional,source_sha256=hashlib.sha256((ROOT/'gripper_g1.py').read_bytes()).hexdigest(),
                verification_limits=['Matching hole axes do not prove insertion depth or stiffness.','Only registered joints are checked; unregistered brackets remain open.',
                'Rack/worm tooth contact and load holding require further design validation.','Cross-bore sliders are a candidate guide, not tested linear bearings.',
                'Inventory counts pool shape-equivalent colors and require checking the lab kit revisions; unmodeled bracket parts are not yet counted.',
                'No load capacity, camera dimensions, ultrasound detection of a 10 mm cube or RobotC compatibility is physically verified.'])
    (OUT/'verification.json').write_text(json.dumps(report,indent=2));print(report['summary'])
    for c in checks:
        if c['status']!='PASS':print(c['check'],c.get('shortfalls',c.get('intrusions','')))

if __name__=='__main__':run()
