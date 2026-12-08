"""Freeze the G1 rolling chassis as a separately buildable assembly."""
import numpy as np
from build_lift import RAXLE, RSHAFT
from build_integrated import AXLE_ORIGIN, PITCH_R
from gripper_g1 import build
from ldraw_geometry import part


def chassis():
    """Return nominal placements before the robot settles onto its caster."""
    inherited, _ = build()
    parts = {}
    for p in inherited:
        n = p['id']
        if p['group'] != '01 Chassis' or n.startswith((
            'UPPER-BRIDGE', 'MAST-', 'CASTER-AXLE', 'CASTER-INNER-STOP',
            'CASTER-CENTER-STOP', 'BASE-PIN-L--88', 'BASE-PIN-R--88',
        )):
            continue
        p['position'] = (PITCH_R.T @ (p['position'] - AXLE_ORIGIN) + AXLE_ORIGIN).round(6).tolist()
        p['rotation'] = (PITCH_R.T @ p['rotation']).round(6).tolist()
        if n.startswith(('BASE-PIN-', 'BRICK-PIN-')) and '-R-' in n:
            p['rotation'] = (RAXLE @ np.diag([-1, -1, 1])).tolist()
        if n.endswith('--32') and n.startswith('BASE-PIN-'):
            continue
        parts[n] = p

    def add(n, f, c, pos, rot):
        parts[n] = part(n, f, c, pos, rot, 'Drive base')

    for side, s in [('L', 1), ('R', -1)]:
        # Thin triangle center hole spans the controller-to-rail gap.
        for x in [-128, -64]:
            add(f'BRICK-SHIM-{side}-{x}', '99773', 71, [x, s*38, 76], np.eye(3))
        add(f'TOP-PIN-{side}--48', '2780', 0, [-48, s*48, 76], RAXLE)
        add(f'FRONT-CORNER-AXLE-{side}', '32073', 71, [-40,s*52,28], RAXLE)
        add(f'FRONT-CORNER-SPACER-{side}', '3713', 71, [-40,s*52,28], RSHAFT)
        for y in [36,68]:
            add(f'FRONT-CORNER-STOP-{side}-{y}', '3713', 71, [-40,s*y,28], RSHAFT)
    for x in [-88, -72]:
        add(f'CASTER-CENTER-{x}', '3707', 0, [x, 0, 28], RAXLE)
        for side, s in [('L', 1), ('R', -1)]:
            for y, f in [(8, '3713'), (14, '4265c'), (20, '3713'), (32, '59443'), (68, '3713')]:
                add(f'CASTER-{x}-{side}-{y}', f, {'59443':4,'4265c':14}.get(f,71), [x, s*y, 28], RSHAFT)
            add(f'CASTER-{x}-{side}-OUTER', '32073', 71, [x, s*52, 28], RAXLE)
            if x == -72:
                add(f'CASTER-{x}-{side}-52', '3713', 71, [x, s*52, 28], RSHAFT)
    return parts


def installed(parts):
    return [dict(p, position=(PITCH_R @ (p['position'] - AXLE_ORIGIN) + AXLE_ORIGIN).tolist(),
                 rotation=(PITCH_R @ p['rotation']).tolist()) for p in parts]
