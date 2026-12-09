"""Render the integrated G1 CSV as a self-contained, printable parts catalog."""
from base64 import b64decode, b64encode
from collections import Counter, defaultdict
import csv
from html import escape
from io import BytesIO

from PIL import Image

from continuation_model import OUT
from make_interactive_drive_base import THUMB_WIDTH, THUMB_HEIGHT, scaled_thumbnail

COLOR_NAMES = {0: 'Black', 1: 'Blue', 4: 'Red', 7: 'Light gray', 14: 'Yellow',
               15: 'White', 71: 'Light bluish gray', 72: 'Dark bluish gray'}


def image_for(part, name):
    thumb = scaled_thumbnail(part)
    with Image.open(BytesIO(b64decode(thumb['image'].split(',', 1)[1]))) as image:
        scale_x, scale_y = image.width / THUMB_WIDTH, image.height / THUMB_HEIGHT
        cropped = image.crop(image.getbbox())
        width, height = cropped.width / scale_x, cropped.height / scale_y
        output = BytesIO()
        cropped.save(output, format='PNG')
    encoded = b64encode(output.getvalue()).decode('ascii')
    dimensions = ' × '.join(f'{v:g}' for v in thumb['dimensions'])
    return (f'<img alt="{escape(name, quote=True)}" src="data:image/png;base64,{encoded}" '
            f'style="width:{width:.3f}mm;height:{height:.3f}mm">'), dimensions


def make_inventory():
    import json
    with (OUT / 'parts.csv').open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        trays = columns[columns.index('Already in base') + 1:columns.index('All trays')]
        rows = list(reader)
    parts = json.loads((OUT / 'assembly.json').read_text(encoding='utf-8'))
    by_design = defaultdict(dict)
    color_counts = Counter()
    for p in parts:
        design = p['file'].removesuffix('.dat')
        by_design[design][p['color']] = p
        color_counts[design, p['color']] += 1
    modeled = Counter(p['file'].removesuffix('.dat') for p in parts if not p.get('external') and not p.get('fixture'))
    required = Counter({r['Design']: int(r['Robot total']) for r in rows if int(r['Robot total'])})
    assert required == modeled
    cards = []
    for row in rows:
        design, name = row['Design'], row['Part']
        total = int(row['Robot total'])
        base, later = int(row['Already in base']), int(row['All trays'])
        assert total == base + later and later == sum(int(row[k]) for k in trays)
        assert int(row['Kit left']) == int(row['Kit + approved extra']) - total
        if not total:
            continue
        profiles = []
        for color, part in sorted(by_design[design].items()):
            label = COLOR_NAMES.get(color, f'LDraw color {color}')
            image, dimensions = image_for(part, f'{label} {name}')
            profiles.append(f'<div class="variant">{image}<small>{color_counts[design, color]} × {label}</small></div>')
        allocation = ''.join(f'<li>{escape(tray)} · {row[tray]}</li>' for tray in trays if int(row[tray]))
        cards.append(f'''<article class="part">
<div class="metadata"><h2>{escape(name)}</h2><p><code>{escape(design)}</code> · {dimensions} mm</p>
<p><strong>{total} total</strong> · {base} in base · {later} for later · {row['Kit left']} left in reference kits</p>
{'<details><summary>Later trays</summary><ul>' + allocation + '</ul></details>' if allocation else ''}</div>
<div class="profile">{''.join(profiles)}</div></article>''')

    camera = next(p for p in parts if p['id'] == 'CAMERA')
    photo, camera_size = image_for(camera, 'Modeled Mindsensors NXTCam-v5')
    base_count = sum(int(r['Already in base']) for r in rows)
    total_count = sum(required.values())
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G1 parts catalog</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#edf3f8;color:#18354b;font:15px/1.5 system-ui,sans-serif}}
main{{max-width:1020px;margin:auto;padding:24px}}a{{color:#076e92}}nav{{display:flex;flex-wrap:wrap;gap:14px}}
h1{{font-size:clamp(28px,5vw,44px);margin:12px 0}}h2{{margin:0;font-size:17px}}p{{margin:4px 0 9px}}
header,.part,.hardware{{background:white;padding:14px 18px;border:1px solid #d7e4ec;border-radius:10px;margin-bottom:10px}}
.part{{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:space-between}}
.metadata{{flex:1 1 250px}}.profile{{overflow:auto;max-width:100%;padding:4px;line-height:0}}.profile img{{display:block;max-width:none}}
.variant{{margin:4px 0 10px}}.variant small{{display:block;line-height:1.4;margin-top:5px}}
.ruler{{width:50mm;height:4mm;border:1px solid #18354b;border-top:0;margin:8px 0}}
summary{{color:#076e92;cursor:pointer}}details ul{{margin:3px 0}}code{{font-size:13px}}
@media(max-width:550px){{main{{padding:12px}}}}
@media print{{@page{{margin:12mm}}body{{background:white;font-size:11px}}main{{padding:0}}nav,details{{display:none}}.part{{break-inside:avoid;display:block;padding:6px;margin:0 0 4px}}header,.hardware{{break-inside:avoid}}.profile{{overflow:visible}}.profile img{{margin:2mm 0}}}}
</style></head><body><main>
<header><nav><a href="index.html">Build guides</a><a href="parts.csv" download>Download CSV</a><a href="credits.txt">Geometry credits</a></nav>
<h1>G1 parts catalog</h1>
<p><strong>{base_count} in the drive base · {total_count-base_count} for later · {total_count} LEGO pieces total</strong></p>
<p>Each picture is an orthographic CAD view at the same scale. Dimensions list the longest, middle, and shortest extents in millimeters.</p>
<p>Color quantities match the CAD model. The kit inventory totals pool interchangeable colors of the same design.</p>
<p>For a physical size check, print at 100% or Actual Size. The bar below should measure 50 mm. On-screen size depends on your display and zoom.</p>
<div class="ruler" aria-hidden="true"></div><span>50 mm</span></header>
{''.join(cards)}
<section class="hardware"><h2>Camera and other hardware</h2><p>Bring one NXTCam-v5, an EV3 battery setup, eight EV3 leads and a test cube separately. The pictured camera is a CAD approximation. Its modeled dimensions are {camera_size} mm.</p><div class="profile">{photo}</div></section>
</main></body></html>'''
    (OUT / 'parts.html').write_bytes(page.encode('utf-8'))
    print(f'Parts catalog includes {len(cards)} LEGO designs and the modeled camera.')


if __name__ == '__main__':
    make_inventory()
