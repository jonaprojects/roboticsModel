"""Package G1 model, exports and its explicit engineering-draft verification."""
import json,hashlib,zipfile,re
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from gripper_g1 import ROOT,OUT
from package_model import dependencies
from ldraw_geometry import find

def run():
    workspace=ROOT.parent.parent
    report=json.loads((OUT/'verification.json').read_text())
    assert report['summary'].get('FAIL',0)==0
    assert not report['structural_sections']['external_clash_flags']
    parts=json.loads((OUT/'assembly.json').read_text())
    readme='''# EV3 G1 gripper redesign — engineering draft

Open Gripper-G1.html in a browser for the self-contained 3D model. Drag to orbit, scroll to zoom, and Shift-drag to pan. Lift (A) and jaws (D) have independent sliders. Use the module selector to inspect individual subsystems. The interface starts in Hebrew, with English control labels available.

Read REVIEW.html before construction. G1 is a mechanical design draft, not a completed build-ready robot. Stationary lift-drive bearing/motor brackets and actual sensor/camera mounts remain open. The section checks found no external structural clash flags in the sampled poses, but the intended worm contact is still under review. Power-off holding, sliding friction, cube gripping and loaded stability require physical tests.

The model uses 257 physical LEGO pieces plus a camera allowance envelope and a 10 mm cube. Cube mass is unknown. parts.csv counts placed parts; inventory-check.csv compares them with the stated reference-kit allowances. The extra medium motor is included. Unmodeled bracket completion parts are not counted, so this is not a final shopping list.

gripper-g1.mpd contains embedded LDraw source geometry. gripper-g1.glb is a binary glTF rest-pose export in meters with Y up. assembly.json, configuration.json and connections.json provide machine-readable design data. The viewer animates straight guide translation and synchronized jaws; it does not simulate contact forces or gravity.

Verification: verification.json, structural-sections.json, browser-checks.json and export-checks.json describe the actual scope. The larger reference brief's RobotC, mission simulator and pin-by-pin printed manual are not part of this mechanical-model handoff. Original B0.1 assets are preserved separately in the project workspace.

Source geometry authors and licenses are in ATTRIBUTION.html and the MPD headers. This is an unofficial custom assembly.

Regeneration from the extracted package root requires Python with numpy and matplotlib:
1. python design/cad/gripper_g1.py
2. python design/cad/verify_gripper_g1.py
3. python design/cad/audit_gripper_g1.py
4. python design/cad/export_gripper_g1.py
5. Run design/gripper_g1/verify_viewer.ps1 using PowerShell/Chrome on Windows.
6. python design/cad/review_gripper_g1.py
'''
    (OUT/'README.txt').write_text(readme,encoding='utf-8')
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.refs=[]
        def handle_starttag(self,tag,attrs):
            self.refs.extend(v for k,v in attrs if k in ['href','src'] and v)
    missing=[]
    for file in ['Gripper-G1.html','REVIEW.html','ATTRIBUTION.html']:
        parser=Links();parser.feed((OUT/file).read_text(encoding='utf-8'))
        for ref in parser.refs:
            u=urlsplit(ref)
            if u.scheme or u.netloc or not u.path:continue
            if not (OUT/unquote(u.path)).is_file():missing.append((file,ref))
    assert not missing,missing
    mpd=(OUT/'gripper-g1.mpd').read_text(encoding='utf-8');embedded=set();refs=set()
    for line in mpd.splitlines():
        if line.startswith('0 FILE '):embedded.add(line[7:].lower().replace('\\','/'))
        t=line.split()
        if t and t[0]=='1':refs.add(' '.join(t[14:]).lower().replace('\\','/'))
    assert not refs-embedded,refs-embedded
    files=[p for p in OUT.iterdir() if p.is_file() and p.suffix in ['.html','.json','.csv','.mpd','.ldr','.glb','.ps1'] and p.name not in ['checks-guide-section.html','package-checks.json','package-manifest.json']]
    files += [OUT/'README.txt']+list((OUT/'renders').glob('viewer-*.png'))
    sources=['gripper_g1.py','gripper-template.html','verify_gripper_g1.py','audit_gripper_g1.py','export_gripper_g1.py','review_gripper_g1.py','package_gripper_g1.py','ldraw_geometry.py','build_lift.py','build_integrated.py','render_model.py','package_model.py','check_clearances.py','custom_chassis.py']
    files += [ROOT/f for f in sources]+[find(f) for f in dependencies(parts)]
    files=sorted(set(files))
    manifest={p.relative_to(workspace).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (OUT/'package-manifest.json').write_text(json.dumps(manifest,indent=2))
    files.append(OUT/'package-manifest.json')
    archive=ROOT.parent/'EV3-Gripper-G1-Engineering-Draft.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('README.txt',readme)
        for p in files:z.write(p,p.relative_to(workspace).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in manifest.items())
    checks=dict(status='PASS',archive=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),verified_files=len(files),local_links_missing=missing,unresolved_mpd_references=list(refs-embedded),all_manifest_hashes_verified=True)
    (OUT/'package-checks.json').write_text(json.dumps(checks,indent=2));print(checks)

if __name__=='__main__':run()
