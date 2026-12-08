"""Export the same G1 assembly to a portable binary glTF model (meters, Y up)."""
import json,struct
from pathlib import Path
import numpy as np
from gripper_g1 import OUT
from ldraw_geometry import geometry
from render_model import rgb

def run():
    pp=json.loads((OUT/'assembly.json').read_text());data=bytearray();views=[];access=[];meshes=[];nodes=[];cache={}
    def attribute(a,kind):
        a=np.ascontiguousarray(a,dtype='<f4');start=len(data);data.extend(a.tobytes())
        views.append(dict(buffer=0,byteOffset=start,byteLength=a.nbytes,target=34962))
        ac=dict(bufferView=len(views)-1,componentType=5126,count=len(a),type=kind)
        if kind=='VEC3':ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        access.append(ac);return len(access)-1
    q=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
    for p in pp:
        key=(p['file'],p['color'])
        if key not in cache:
            tri,c=geometry(p['file']);tri=tri*.0004
            n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-15)
            cols=np.array([rgb(p['color'] if k==16 else k) for k in c])
            attrs=dict(POSITION=attribute(tri.reshape(-1,3),'VEC3'),NORMAL=attribute(np.repeat(n,3,axis=0),'VEC3'),COLOR_0=attribute(np.repeat(cols,3,axis=0),'VEC3'))
            cache[key]=len(meshes);meshes.append(dict(name=p['file']+' color '+str(p['color']),primitives=[dict(attributes=attrs,mode=4,material=0)]))
        matrix=np.eye(4);matrix[:3,:3]=q@p['rotation'];matrix[:3,3]=q@p['position']*.001
        nodes.append(dict(name=p['id'],mesh=cache[key],matrix=matrix.T.reshape(-1).tolist(),extras={k:v for k,v in p.items() if k not in ['rotation','position']}))
    document=dict(asset=dict(version='2.0',generator='EV3 G1 LDraw assembly exporter',copyright='LDraw contributors, CC BY 2.0 / 4.0; source headers in MPD'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=access,materials=[dict(doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=.8))])
    js=json.dumps(document,separators=(',',':')).encode();js+=b' '*((-len(js))%4);data+=b'\x00'*((-len(data))%4)
    output=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\x00')+data
    path=OUT/'gripper-g1.glb';path.write_bytes(output)
    magic,version,size=struct.unpack_from('<4sII',output);assert magic==b'glTF' and version==2 and size==len(output)
    for v in views:assert v['byteOffset']+v['byteLength']<=len(data)
    assert [n['name'] for n in nodes]==[p['id'] for p in pp]
    (OUT/'export-checks.json').write_text(json.dumps(dict(status='PASS',nodes=len(nodes),geometry_variants=len(meshes),units='meters',up_axis='Y',bytes=size,all_buffer_ranges_valid=True,part_ids_match_assembly=True),indent=2))
    print('GLB verified:',len(nodes),'nodes;',size,'bytes')

if __name__=='__main__':run()
