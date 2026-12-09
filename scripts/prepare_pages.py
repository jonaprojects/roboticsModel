"""Build and validate a static Pages artifact using only Python's standard library."""
import argparse,shutil
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='_site')
args=parser.parse_args()
out=(ROOT/args.output).resolve()
if out==ROOT or ROOT not in out.parents:raise SystemExit('Output must be a subdirectory of the repository')
out.mkdir(parents=True,exist_ok=True)
files = [
    'index.html',
    'design/EV3-G1-Drive-Base-Guide.zip',
    'design/EV3-G1-Continuation-Guide.zip',
]
continuation = 'design/continuation/'
files += [continuation + name for name in (
    'index.html', 'mast.html', 'carriage.html', 'frame.html', 'jaws.html',
    'lift.html', 'sensors.html', 'combine.html', 'guide.css', 'parts.csv', 'parts.html',
    'checks.json', 'credits.txt', 'camera.html', 'model.html', 'step-meshes.js', 'step-viewer.js', 'gripper-g1.mpd',
    'gripper-g1.glb', 'assembly.json', 'steps.json', 'export-checks.json',
)]
if (ROOT / continuation / 'browser-checks.json').is_file():
    files.append(continuation + 'browser-checks.json')
files += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / continuation / 'drawings').glob('*.png'))
base = 'design/drive_base/'
files += [base + name for name in [
    'index.html', 'interactive.html', 'all-parts.html', 'all-parts.csv',
    'parts.csv', 'drive-base.mpd', 'verification.json', 'drawing-attribution.txt',
]]
files += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / base / 'drawings').glob('*.png'))
gripper = 'design/gripper_g1/'
legacy_viewer = gripper + 'Gripper-G1.html'
files.append(legacy_viewer)
old_g1 = {'design/EV3-Gripper-G1-Engineering-Draft.zip'} | {gripper + name for name in [
    'Gripper-G1.html', 'REVIEW.html', 'ATTRIBUTION.html',
    'gripper-g1.mpd', 'gripper-g1.glb', 'parts.csv', 'inventory-check.csv',
    'verification.json',
]}
# Older previews can leave files behind in _site. Publish only the current
# allowlist and refuse to build over an unrelated folder with other files.
allowed = set(files) | {'.nojekyll'}
previous_b01 = old_g1 | {
    'design/EV3-Forklift-B0.1-First-Build.zip',
    'design/saved/EV3-I0.3-preserved.zip',
    'design/saved/I0.3-manifest.json',
} | {'design/build_candidate/' + name for name in [
    'BUILD-GUIDE.html', 'BUILD-GUIDE.md', 'EV3-Build-Candidate.html',
    'build-candidate.mpd', 'parts.csv', 'placements.csv', 'verification.json',
    'browser-checks.json', 'ATTRIBUTION.md', 'renders/viewer-lowered.png',
]}
stale = {p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()} - allowed
if stale - previous_b01:
    raise SystemExit('Unexpected files in Pages output. Choose an empty output directory: ' + repr(sorted(stale - previous_b01)))
for name in sorted(stale):
    (out / name).unlink()
for name in files:
    dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True)
    if name == legacy_viewer:
        dest.write_text('<!doctype html><meta charset="utf-8"><title>G1 robot</title>'
                        '<meta http-equiv="refresh" content="0;url=../continuation/model.html">'
                        '<a href="../continuation/model.html">Open the integrated G1 model</a>', encoding='utf-8')
    else:
        shutil.copy2(ROOT/name,dest)
# Add cross-guide links only where both guides are present. The independent
# base ZIP stays portable and its released documents remain byte-identical.
for name, marker, message in [
    ('index.html', '</article></main>', 'Finished the drive and caster checks?'),
    ('all-parts.html', '</header>', 'Building from a finished base? This list describes the older draft.'),
]:
    path = out / base / name
    content = path.read_text(encoding='utf-8')
    assert marker in content, (name, marker)
    link = f'<p>{message} <a href="../continuation/index.html">Open the continuation guides and revised kit inventory</a>.</p>'
    path.write_text(content.replace(marker, link + marker, 1), encoding='utf-8')
(out/'.nojekyll').touch()
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name in ('href','src','data-original-src') and value:self.refs.append(value)
bad=[]
for name in files:
    if not name.endswith('.html'):continue
    p=out/name;page=Links();page.feed(p.read_text(encoding='utf-8'))
    for ref in page.refs:
        url=urlsplit(ref)
        if url.scheme or url.netloc or not url.path:continue
        target=(p.parent/unquote(url.path)).resolve()
        if (url.path.startswith('/') or out not in target.parents or
                target.relative_to(out).as_posix() not in allowed or not target.is_file()):
            bad.append((name, ref))
if bad:raise SystemExit('Broken or non-portable links: '+repr(bad))
print(f'Pages artifact ready: {len(files)+1} files; all HTML links resolve; project-subpath compatible.')
