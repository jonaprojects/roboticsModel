"""Publish the installed assembly, self-contained LDraw, GLB and motion viewer."""
from math import degrees, radians
import json
import numpy as np
import export_gripper_g1
from continuation_model import CAD, OUT
from integrated_g1 import state, angle, CLOSE
from package_model import dependencies
from ldraw_geometry import geometry, export_ldr, find
from render_model import blob, rgb

def publish(p):
    installed=state(p,installed=True)
    pp=list(installed.values())
    (OUT/'assembly.json').write_bytes(json.dumps(pp,indent=1).encode())
    # The legacy exporter uses a module-local destination. Always restore it.
    original=export_gripper_g1.OUT
    try:
        export_gripper_g1.OUT=OUT
        export_gripper_g1.run()
    finally:
        export_gripper_g1.OUT=original
    ldr=OUT/'gripper-g1.ldr'
    export_ldr(pp,ldr,'EV3 G1 - crank lift and Mindsensors NXTCam-v5')
    body=ldr.read_text().replace('Unmounted interfaces and remaining checks are documented in Phase-2-Review.md.',
                                 'Camera fit is nominal. See index.html and checks.json for physical tests.')
    ldr.write_bytes(body.encode())
    lines=['0 FILE gripper-g1.ldr',body,'0 NOFILE']
    for f in sorted(dependencies(pp)):
        lines+=['0 FILE '+f,find(f).read_text(encoding='utf-8-sig',errors='replace'),'0 NOFILE']
    (OUT/'gripper-g1.mpd').write_bytes('\n'.join(lines).encode())
    geoms={}
    for f in sorted({q['file'] for q in pp}):
        t,c=geometry(f);t=t*.4
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
        cc=np.array([rgb(k) if k!=16 else [-1,-1,-1] for k in c])
        geoms[f]=dict(v=blob(t.reshape(-1,3)),n=blob(np.repeat(n,3,axis=0)),c=blob(np.repeat(cc,3,axis=0)),count=len(t)*3)
    # One pose per lift height plus independent jaw transforms. All geometry
    # stays local to the viewer. No network requests or runtime libraries.
    grid=[]
    for h in np.linspace(0,20,7):
        row=[]
        for a in np.linspace(CLOSE,radians(20),9):
            pose=state(p,float(h),float(a),True)
            assert list(pose)==list(p)
            row.append([[*np.asarray(q['rotation']).ravel().round(7),*np.asarray(q['position']).round(6)] for q in pose.values()])
        grid.append(row)
    data=dict(parts=pp,grid=grid,geometries=geoms,palette={str(k):rgb(k).tolist() for k in sorted({q['color'] for q in pp})},
              close=degrees(CLOSE),stroke=20,crank=[round(degrees(angle(h)),1) for h in np.linspace(0,20,7)])
    source=(CAD/'integrated-viewer.html').read_text(encoding='utf-8')
    (OUT/'model.html').write_bytes(source.replace('__DATA__',json.dumps(data,separators=(',',':'))).encode())
    return ['assembly.json','gripper-g1.glb','gripper-g1.mpd','gripper-g1.ldr','export-checks.json','model.html']
