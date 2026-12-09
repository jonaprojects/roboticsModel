"""Build portable 3D diagrams from the continuation guide's construction coordinates."""
import json

import numpy as np

from continuation_model import CAD, OUT
from ldraw_geometry import geometry
from render_model import blob, rgb

ASSETS = ['step-viewer.js', 'step-meshes.js']


def scenes(parts, chapters):
    result = {'layout': (list(parts), [], (20, -58), [])}
    anchors = {
        'carriage': ['MAST-L', 'MAST-R'],
        'jaws': [n for step in chapters['frame'] for n in step['ids']],
        'lift': ['MAST-L', 'LIFT-LINK', 'LIFT-CROSS', 'CARRIAGE-L', 'CARRIAGE-R'],
        'camera': ['MAST-L', 'MAST-R'],
    }
    for slug, steps in chapters.items():
        prior = []
        for i, step in enumerate(steps, 1):
            name = f'{slug}-{i}'
            fresh = step['ids']
            visible = step['context'] + fresh
            if visible:
                result[name] = (list(dict.fromkeys(visible)), fresh, step['view'], step['marks'])
            prior.extend(fresh)
            if fresh and slug not in ('sensors', 'combine') and i > 1:
                visible = list(dict.fromkeys(prior + anchors.get(slug, [])))
                result[name + '-so-far'] = (visible, fresh, (22, -62), [])
    return result


def write_viewer(parts, diagrams):
    meshes = {}
    for name in sorted({p['file'] for p in parts.values()}):
        triangles, codes = geometry(name)
        triangles = triangles * .4
        normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
        normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-12)
        colors = np.array([rgb(code) if code != 16 else [-1, -1, -1] for code in codes])
        vertices = triangles.reshape(-1, 3)
        meshes[name] = dict(
            v=blob(vertices), n=blob(np.repeat(normals, 3, axis=0)),
            c=blob(np.repeat(colors, 3, axis=0)), count=len(vertices),
            lo=vertices.min(0).tolist(), hi=vertices.max(0).tolist(),
        )
    data = dict(parts=parts, diagrams=diagrams, geometries=meshes,
                palette={str(p['color']): rgb(p['color']).tolist() for p in parts.values()})
    (OUT / 'step-meshes.js').write_bytes(
        ('window.continuationSteps = ' + json.dumps(data, separators=(',', ':')) + ';\n').encode())

    source = (CAD / 'gripper-template.html').read_text(encoding='utf-8')
    renderer = source[source.index('const gl='):source.index('let yaw=')]
    renderer = renderer.replace("statusEl.textContent='WebGL unavailable. Open the PNG views in the renders folder.';document.body.dataset.render='failed';", '')
    renderer = renderer.replace('uniform vec3 partColor;', 'uniform vec3 partColor; uniform vec4 tint;')
    renderer = renderer.replace('vColor=color.r<0.0?partColor:color;',
                                'vColor=mix(color.r<0.0?partColor:color,tint.rgb,tint.a);')
    renderer = renderer.replace("['vp','model','partColor']", "['vp','model','partColor','tint']")
    template = (CAD / 'continuation-step-viewer.js').read_text(encoding='utf-8')
    (OUT / 'step-viewer.js').write_bytes(template.replace('/* __RENDERER__ */', renderer).encode())
