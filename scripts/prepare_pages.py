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
    'design/EV3-Gripper-G1-Engineering-Draft.zip',
]
base = 'design/drive_base/'
files += [base + name for name in [
    'index.html', 'interactive.html', 'all-parts.html', 'all-parts.csv',
    'parts.csv', 'drive-base.mpd', 'verification.json', 'drawing-attribution.txt',
]]
files += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / base / 'drawings').glob('*.png'))
gripper = 'design/gripper_g1/'
files += [gripper + name for name in [
    'Gripper-G1.html', 'REVIEW.html', 'ATTRIBUTION.html',
    'gripper-g1.mpd', 'gripper-g1.glb', 'parts.csv', 'inventory-check.csv',
    'verification.json',
]]
# Older previews can leave files behind in _site. Publish only the current
# allowlist and refuse to build over an unrelated folder with other files.
allowed = set(files) | {'.nojekyll'}
previous_b01 = {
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
    dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
(out/'.nojekyll').touch()
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name in ('href','src') and value:self.refs.append(value)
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
