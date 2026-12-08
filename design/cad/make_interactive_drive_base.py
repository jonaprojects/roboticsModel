"""Generate a self-contained interactive edition of the drive-base guide."""
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path

import numpy as np

from ldraw_geometry import geometry, mesh
from make_drive_base_guide import LABELS, OUT
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from render_model import blob, rgb

ROOT = Path(__file__).resolve().parent
THUMB_WIDTH = 132
THUMB_HEIGHT = 80


def scaled_thumbnail(part):
    """Orient the main profile horizontally and draw every part at the same scale."""
    local = dict(part, position=[0, 0, 0], rotation=np.eye(3).tolist())
    triangles, codes = mesh(local)
    vertices = triangles.reshape(-1, 3)
    lo, hi = vertices.min(0), vertices.max(0)
    size = hi - lo
    design = part['file'].removesuffix('.dat')
    horizontal, vertical = np.argsort(-size, kind='stable')[:2]
    if design in {'32278', '40490', '32526', '99773'}:
        horizontal, vertical = (2, 0) if size[2] >= size[0] else (0, 2)
    depth = next(iter({0, 1, 2} - {horizontal, vertical}))
    if max(size[[horizontal, vertical]] - [THUMB_WIDTH-4, THUMB_HEIGHT-4]) > 0:
        raise ValueError(f'Thumbnail frame too small for {design}')
    centre = (lo + hi) / 2
    xy = (triangles - centre)[:, :, [horizontal, vertical]]
    order = np.argsort(triangles.mean(axis=1)[:, depth])
    normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    light = np.array([.45, .65, .75])
    shade = .62 + .38*np.abs(normals @ light)/np.maximum(np.linalg.norm(normals, axis=1), 1e-8)
    colors = np.array([rgb(k) for k in codes])*shade[:, None]
    fig = plt.figure(figsize=(THUMB_WIDTH/50, THUMB_HEIGHT/50), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.add_collection(PolyCollection(xy[order], facecolors=colors[order], linewidths=0))
    ax.set(xlim=(-THUMB_WIDTH/2, THUMB_WIDTH/2), ylim=(-THUMB_HEIGHT/2, THUMB_HEIGHT/2),
           aspect='equal')
    ax.axis('off')
    output = BytesIO()
    fig.savefig(output, format='png', transparent=True)
    plt.close(fig)
    dimensions = [round(float(v), 1) for v in sorted(size, reverse=True)]
    return {'image': 'data:image/png;base64,' + b64encode(output.getvalue()).decode('ascii'),
            'dimensions': dimensions}


def main():
    steps = json.loads((OUT / 'steps.json').read_text(encoding='utf-8'))
    parts = json.loads((OUT / 'assembly.json').read_text(encoding='utf-8'))
    # The illustrated callouts use the construction frame from chassis().
    from drive_base import chassis
    raw = chassis()
    assert set(raw) == {p['id'] for p in parts}
    part_steps = {name: i for i, step in enumerate(steps, 1) for name in step['ids']}
    geometries = {}
    for filename in sorted({p['file'] for p in parts}):
        triangles, codes = geometry(filename)
        triangles = triangles * .4
        normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
        normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-12)
        colors = np.array([rgb(k) if k != 16 else [-1, -1, -1] for k in codes])
        bounds = triangles.reshape(-1, 3)
        geometries[filename] = dict(
            v=blob(bounds), n=blob(np.repeat(normals, 3, axis=0)),
            c=blob(np.repeat(colors, 3, axis=0)), count=len(bounds),
            lo=bounds.min(0).tolist(), hi=bounds.max(0).tolist(),
        )
    for p in parts:
        p.update(raw[p['id']], step=part_steps[p['id']])
    thumbnails = {}
    for p in parts:
        design = p['file'].removesuffix('.dat')
        if design not in thumbnails:
            thumbnails[design] = scaled_thumbnail(p)
    data = dict(steps=steps, parts=parts, geometries=geometries, labels=LABELS, thumbnails=thumbnails,
                palette={str(p['color']): rgb(p['color']).tolist() for p in parts})
    renderer = (ROOT / 'gripper-template.html').read_text(encoding='utf-8')
    setup = renderer[renderer.index('const canvas='):renderer.index('let yaw=')]
    setup = setup.replace('Open the PNG views in the renders folder.', 'Open the illustrated guide below.')
    setup = setup.replace('uniform vec3 partColor;', 'uniform vec3 partColor; uniform float highlight;')
    setup = setup.replace('vColor=color.r<0.0?partColor:color;',
                          'vColor=mix(color.r<0.0?partColor:color,vec3(.12,.52,.85),highlight);')
    setup = setup.replace("['vp','model','partColor']", "['vp','model','partColor','highlight']")
    template = (ROOT / 'interactive-drive-base.html').read_text(encoding='utf-8')
    result = template.replace('__RENDERER__', setup).replace('__THUMB_WIDTH__', str(THUMB_WIDTH)).replace(
        '__THUMB_HEIGHT__', str(THUMB_HEIGHT)).replace(
        '__ASSEMBLY_DATA__', json.dumps(data, ensure_ascii=True, separators=(',', ':')))
    (OUT / 'interactive.html').write_text(result, encoding='utf-8')
    print(f'Generated interactive guide for {len(parts)} parts across {len(steps)} steps.')


if __name__ == '__main__':
    main()
