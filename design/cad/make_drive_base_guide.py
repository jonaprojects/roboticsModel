"""Render the rolling chassis instructions and export the exact same parts to LDraw."""
import argparse
import csv
import html
import json
from collections import Counter
from pathlib import Path
import zipfile

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

from drive_base import chassis, installed
from drive_base_steps import make_steps
from ldraw_geometry import export_ldr, find, mesh, metadata, axis_present
from package_model import dependencies
from render_model import rgb
from verify_gripper_g1 import STOCK
from check_clearances import section, inside

OUT = Path(__file__).resolve().parents[1] / 'drive_base'
LABELS = {'99773':'Thin 3 × 5 triangle','32278':'15-hole beam','40490':'9-hole beam',
          '32526':'Bent 3 × 5 beam','2780':'Black 2L friction pin','6558':'Blue 3L friction pin',
          '32073':'5L cross axle','3707':'8L cross axle','60485':'9L cross axle',
          '3713':'Full bush','4265c':'Half bush','59443':'Red 2L axle joiner',
          '95658':'EV3 large motor','95646':'EV3 brick','92911':'Caster socket',
          '99948':'Steel caster ball','56908':'Wheel rim','41897':'56 mm tire'}


def draw(parts, fresh, path, view=(25,-62), marks=(), direction=None):
    elev, azim = np.radians(view)
    eye = np.array([np.cos(elev)*np.cos(azim), np.cos(elev)*np.sin(azim), np.sin(elev)])
    right = np.array([-np.sin(azim), np.cos(azim), 0])
    up = np.cross(eye, right)
    projection = np.stack([right, up], axis=1)
    faces, colors = [], []
    for p in parts:
        t, c = mesh(p)
        normal = np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0])
        shade = .62 + .38*np.abs(normal @ np.array([.36,-.48,.8]))/np.maximum(np.linalg.norm(normal,axis=1),1e-8)
        palette = {k: rgb(k) for k in set(c)}
        color = np.array([palette[k] for k in c])
        if fresh:
            tint = np.array([.20,.66,.95]) if p['id'] in fresh else np.array([.92,.94,.96])
            weight = .48 if p['id'] in fresh else .72
            color = color*(1-weight) + tint*weight
        colors.extend(color*shade[:,None])
        faces.extend(t)
    faces = np.asarray(faces)
    order = np.argsort(faces.mean(axis=1) @ eye)
    xy = faces @ projection
    fig, ax = plt.subplots(figsize=(9,3.6), dpi=135)
    fig.patch.set_facecolor('#f7fafc')
    ax.set_facecolor('#f7fafc')
    ax.add_collection(PolyCollection(xy[order],facecolors=np.asarray(colors)[order],linewidths=.18,
                                    edgecolors=np.asarray(colors)[order],antialiased=True))
    anchors = [xy.reshape(-1,2)]
    for x,y,z,label in marks:
        point = np.array([x,y,z]) @ projection
        offset = np.array([0.,12.])
        if direction is not None:
            offset = -(np.asarray(direction) @ projection)*17
            if np.linalg.norm(offset)<6:offset = np.array([6.,12.])
        start = point + offset
        anchors.append(start[None,:])
        ax.plot(*point,'o',ms=5,mec='#173a57',mfc='white',mew=1.15,zorder=5)
        ax.annotate(label, xy=point, xytext=start, ha='center',va='center',fontsize=9,
                    bbox=dict(boxstyle='round,pad=.21',fc='white',ec='#117eaa'),
                    arrowprops=dict(arrowstyle='-|>' if direction is not None else '-',color='#117eaa',lw=1.3),
                    zorder=6)
    anchors = np.concatenate(anchors)
    lo, hi = anchors.min(0), anchors.max(0)
    margin = max(3., float((hi-lo).max())*.08)
    ax.set(xlim=(lo[0]-margin,hi[0]+margin), ylim=(lo[1]-margin,hi[1]+margin), aspect='equal')
    ax.axis('off')
    fig.tight_layout(pad=.3)
    fig.savefig(path,facecolor=fig.get_facecolor())
    plt.close(fig)


def verify(p, steps):
    names = [n for s in steps for n in s['ids']]
    assert Counter(names) == Counter(p.keys()), (set(names)-p.keys(),p.keys()-set(names))
    checks = []

    def check(label, ok, **extra):
        checks.append(dict(check=label, status='PASS' if ok else 'FAIL', **extra))

    def bore(n,x,z):
        return axis_present(p[n],[x,0,z],[0,1,0])

    for side,s in [('L',1),('R',-1)]:
        for x in [-128,-64]:
            check(f'{side} brick and shim at x={x}', all(bore(n,x,76) for n in
                  ['EV3',f'BRICK-RAIL-{side}',f'BRICK-SHIM-{side}-{x}']))
        for x in [-8,8]:
            check(f'{side} motor flange at x={x}',bore('DRIVE-'+side,x,28) and bore('RAIL-'+side,x,28))
        for x in [-88,-48]:
            check(f'{side} upright interfaces x={x}',
                  all(bore(n,x,z) for n,z in [(f'TOWER-{side}-{x}',28),(f'TOWER-{side}-{x}',44),
                  (f'TOWER-{side}-{x}',76),(f'CORNER-{side}-{x}',28),(f'CORNER-{side}-{x}',44),
                  (f'RAIL-{side}',28),(f'BRICK-RAIL-{side}',76)]))
        for x in [-88,-72]:
            check(f'{side} caster mounting x={x}', all(bore(n,x,28) for n in
                  ['CASTER-SOCKET','RAIL-'+side,f'CORNER-{side}--88']))
        check(f'{side} brace axle holes align',bore('RAIL-'+side,-40,28) and bore(f'CORNER-{side}--48',-40,28))
        for x in [-88,-72]:
            spans = []
            for n in [f'CASTER-CENTER-{x}',f'CASTER-{x}-{side}-32',f'CASTER-{x}-{side}-OUTER']:
                y = mesh(p[n])[0][:,:,1]*s
                spans.append([float(y.min()),float(y.max())])
            check(f'{side} caster shaft {x} joiner insertion',np.allclose(
                np.array(spans)[[0,1,1,2],[1,0,1,0]], [31.8,24,40,32.2], atol=.05))

    # Check the rotating tire envelope against chassis solids. Include nominal
    # mesh support contact, which drives the final exported stance.
    fixed = {n:mesh(q)[0].reshape(-1,3) for n,q in p.items()}
    placed = {q['id']:q for q in installed(p.values())}
    for n in ['TIRE-L','TIRE-R','CASTER-BALL']:
        bottom = float(mesh(placed[n])[0][:,:,2].min())
        check(n+' floor contact',abs(bottom)<.06,minimum_z_mm=bottom)
    for side,s in [('L',1),('R',-1)]:
        hits = []
        for n,v in fixed.items():
            if n.startswith(('TIRE','HUB','WHEEL-BUSH','DRIVE-AXLE')):continue
            lo,hi = v.min(0),v.max(0)
            ymin,ymax = sorted([lo[1]*s,hi[1]*s])
            if min(ymax,78)-max(ymin,50)<=.05:continue
            x=np.clip(64,lo[0],hi[0]);z=np.clip(28,lo[2],hi[2])
            if np.hypot(x-64,z-28)<27.95:hits.append(n)
        check(side+' tire swept-cylinder clearance',not hits,candidates=hits)

    # Sample common overlapping boxes in all three orientations. Pins, axles,
    # the tire/rim and the ball/socket have intentional engagement surfaces.
    from itertools import combinations
    exclude = {'2780','6558','3707','32073','60485','99948','41897'}
    solids = {n: (mesh(q)[0],fixed[n].min(0),fixed[n].max(0)) for n,q in p.items()
              if q['file'][:-4] not in exclude}
    flags = []
    for (a,(ta,la,ha)),(b,(tb,lb,hb)) in combinations(solids.items(),2):
        lo,hi=np.maximum(la,lb),np.minimum(ha,hb)
        if np.any(hi-lo<.15):continue
        for d in range(3):
            axes = [i for i in range(3) if i!=d]
            order=[axes[0],d,axes[1]]
            grid=[np.arange(lo[k]+.15,hi[k],.30) for k in axes]
            if not all(len(g) for g in grid):continue
            pts=np.stack(np.meshgrid(*grid),axis=-1).reshape(-1,2)
            for mid in np.linspace(lo[d]+.07,hi[d]-.07,5):
                sa,sb=section(ta[:,:,order],mid),section(tb[:,:,order],mid)
                if len(sa) and len(sb) and np.count_nonzero(inside(pts,sa)&inside(pts,sb))>=4:
                    flags.append([a,b,d,round(float(mid),2)])
                    break
            if flags and flags[-1][:2]==[a,b]:break
    check('Sampled structural clearance (0.30 mm grid)',not flags,flags=flags)
    check('Each part appears in one instruction step',len(names)==len(p))
    counts=Counter(q['file'][:-4] for q in p.values())
    allowance={**STOCK,'99773':(4,5,0,'6009019')}
    shortages={k:n for k,n in counts.items() if n>sum(allowance[k][:3])}
    check('Standalone base within reference kit quantities',not shortages,shortages=shortages)
    (OUT/'verification.json').write_text(json.dumps(checks,indent=2))
    print([(c['check'],c.get('flags',c.get('candidates'))) for c in checks if c['status']=='FAIL'],flush=True)
    return checks


def run(reuse_drawings=False):
    OUT.mkdir(exist_ok=True)
    (OUT/'drawings').mkdir(exist_ok=True)
    p = chassis()
    steps = make_steps()
    checks = verify(p,steps)
    if any(c['status']=='FAIL' for c in checks):
        raise SystemExit('Resolve the drive base verification flags before producing the guide.')
    prior = []
    sections = []
    esc = html.escape
    parts_by_type = {}
    for q in p.values():
        parts_by_type.setdefault(q['file'][:-4],q)
    for k,q in parts_by_type.items():
        if not reuse_drawings:
            draw([q],set(),OUT/'drawings'/f'part-{k}.png')
    for i,s in enumerate(steps,1):
        new=set(s['ids'])
        all_ids=prior+s['ids']
        focus=[p[n] for n in all_ids if n in set(s['focus'])|new]
        detail=f'drawings/step-{i:02d}.png'
        assembled=f'drawings/assembled-{i:02d}.png'
        if not reuse_drawings:
            draw(focus,new,OUT/detail,s['view'] or (25,-62),s['marks'],s['direction'])
            draw([p[n] for n in all_ids],new,OUT/assembled,s['view'] or (25,-62))
        counts=Counter(p[n]['file'][:-4] for n in s['ids'])
        cards=''.join(f'<div><img src="drawings/part-{k}.png" alt=""><span><b>{n} ×</b> {esc(LABELS[k])}<small>{k}</small></span></div>' for k,n in counts.items())
        legend='Blue shading marks new parts. Circled numbers locate holes or spacer order.'
        if s['direction'] is not None and s['marks']:legend+=' Arrows indicate insertion direction.'
        sections.append(f'<article id="step-{i}"><h2><span>{i:02d}</span> {esc(s["title"])}</h2><div class="parts">{cards}</div><p>{esc(s["instruction"])}</p><img class="diagram" src="{detail}" alt="Annotated placement drawing for step {i}"><p class="caption">{legend}</p><details><summary>See the assembly so far</summary><img class="diagram" src="{assembled}" alt="Completed assembly through step {i}"></details></article>')
        prior=all_ids
    ordered=[]
    for i,s in enumerate(steps,1):
        ordered.extend(dict(p[n],group=f'{i:02d} {s["title"]}') for n in s['ids'])
    placed=installed(ordered)
    export_ldr(placed,OUT/'drive-base.ldr','G1 drive base - illustrated construction edition')
    main=(OUT/'drive-base.ldr').read_text().replace('Unmounted interfaces and remaining checks are documented in Phase-2-Review.md.','See index.html and verification.json for CAD and bench checks.')
    (OUT/'drive-base.ldr').write_text(main)
    mpd=['0 FILE drive-base.ldr',main,'0 NOFILE']
    for f in sorted(dependencies(ordered)):
        mpd+=['0 FILE '+f,find(f).read_text(encoding='utf-8-sig',errors='replace'),'0 NOFILE']
    (OUT/'drive-base.mpd').write_text('\n'.join(mpd),encoding='utf-8')
    (OUT/'assembly.json').write_text(json.dumps(placed,indent=2))
    (OUT/'steps.json').write_text(json.dumps(steps,indent=2))
    with (OUT/'parts.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['LDraw design','Quantity','Name'])
        for k,n in sorted(Counter(q['file'][:-4] for q in p.values()).items()):w.writerow([k,n,LABELS[k]])
    if not reuse_drawings:
        draw(placed,set(),OUT/'drawings'/'finished.png',(25,-62))
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EV3 G1 drive base · Building instructions</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#eaf1f7;color:#18354b;font:16px/1.6 system-ui,sans-serif}}main{{max-width:940px;margin:auto;padding:25px}}.hero,article{{padding:24px;margin-bottom:18px;background:white;border-radius:14px;border:1px solid #d5e1ea}}h1{{font-size:clamp(30px,6vw,52px);line-height:1.08;margin:12px 0}}h2{{line-height:1.2;margin-top:0}}h2 span{{display:inline-block;min-width:2.2em;color:#08769a}}a{{color:#056c92}}.eyebrow,.caption,small{{color:#526778}}.eyebrow{{font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.08em}}.diagram{{width:100%;display:block;border-radius:6px}}.parts{{display:flex;flex-wrap:wrap;gap:8px}}.parts div{{width:165px;display:flex;align-items:center;background:#f2f7fa;border-radius:8px;padding:6px;font-size:13px}}.parts img{{width:56px;height:45px;object-fit:contain}}small{{display:block}}.caption{{margin:4px 0 12px;font-size:13px}}summary{{cursor:pointer;color:#08769a}}.toc{{columns:2;padding-left:24px}}@media(max-width:560px){{main{{padding:10px}}article,.hero{{padding:15px}}.toc{{columns:1}}}}@media print{{body{{background:white}}main{{max-width:none;padding:0}}article{{break-inside:avoid;border-radius:0;margin:0 0 10mm}}.hero{{break-after:page}}details{{display:none}}}}
</style><body><main><header class="hero"><div class="eyebrow">G1 · Drive base construction</div><h1>Build the EV3 drive base</h1><p>{len(p)} pieces · {len(steps)} illustrated steps · 2 EV3 motor cables</p>
<img class="diagram" src="drawings/finished.png" alt="Completed G1 rolling chassis with two wheels, EV3 brick, and rear caster">
<p>The caster is at the rear. Imagine sitting on the robot and looking toward the wheel end to find left and right. <b>Inside</b> means toward the robot’s centre. Count rail holes from the rear end of the beam shown in that step.</p><p><b>Pins and axles:</b> pins have a round body. Axles have a cross-shaped section. A bush is a collar that slides onto an axle. A full bush is twice as thick as a half bush. Match the part shape and ID if its colour differs.</p>
<p>{('<a href="interactive.html">Interactive 3D instructions</a> · ' if (OUT/'interactive.html').is_file() else '')}<a href="parts.csv">Drive-base parts checklist</a> · {('<a href="all-parts.html">All G1 project parts</a> · ' if (OUT/'all-parts.html').is_file() else '')}<a href="drive-base.mpd">3D model (LDraw)</a> · <a href="verification.json">CAD checks</a> · <a href="drawing-attribution.txt">Geometry credits</a></p>
<p>Print this page for offline building. Expand the picture under any step to see the assembly so far.</p>
<ol class="toc">{''.join(f'<li><a href="#step-{i}">{esc(s["title"])}</a></li>' for i,s in enumerate(steps,1))}</ol></header>{''.join(sections)}
<article><h2>Connect and test</h2><ol><li>With the EV3 off, connect the left large motor to port B and the right large motor to port C. Keep both leads clear of the wheels and caster.</li><li>Turn both wheels by hand. Place the robot on a flat surface and check that both tires and the caster contact it.</li><li>Raise the drive wheels off the table, then command each motor separately at low power. From above, both wheels must push the robot toward the wheel end when commanded forward. Reverse that motor’s direction in software if needed.</li><li>Set it down and try a short straight drive, then a turn. Recheck the bushes and all pins for movement.</li></ol><p>The CAD base is frozen for these instructions. Complete the bench checks before adding the lift. The model depicts the EV3 with the standard flat battery lid. Check the fit and access of your battery before seating the four brick pins. The separate mast bridge and loaded stability require their own validation.</p></article></main></body></html>'''
    (OUT/'index.html').write_text(page,encoding='utf-8')
    walked=sorted(dependencies(ordered))
    (OUT/'drawing-attribution.txt').write_text('Geometry from the LDraw Parts Library. Source licenses and author headers are embedded in the MPD.\nhttps://library.ldraw.org/\n\n'+'\n'.join(f'{f} | {metadata(f)["author"]} | {metadata(f)["license"]}' for f in walked),encoding='utf-8')
    import re
    for target in re.findall(r'(?:href|src)="([^"#]+)"',page):assert (OUT/target).is_file(),target
    archive=OUT.parent/'EV3-G1-Drive-Base-Guide.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.rglob('*')):
            if f.is_file() and (f.parent == OUT/'drawings' or
                                f.parent == OUT and not f.name.startswith('viewer-')):
                z.write(f,f.relative_to(OUT))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    print(f'{len(p)} pieces, {len(steps)} steps, {len(checks)} checks passed',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse-drawings', action='store_true', help='Reuse existing drawings after text-only guide edits.')
    run(parser.parse_args().reuse_drawings)
