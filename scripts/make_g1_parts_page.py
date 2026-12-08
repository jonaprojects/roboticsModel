"""Combine the released drive-base BOM with the remaining draft G1 modules."""
import csv
import html
import json
from collections import Counter
from pathlib import Path

DESIGN = Path(__file__).resolve().parents[1] / 'design'
BASE = DESIGN / 'drive_base'
DRAFT = DESIGN / 'gripper_g1'


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def load_assembly(directory):
    return json.loads((directory / 'assembly.json').read_text(encoding='utf-8'))


def count(parts):
    return Counter(p['file'].removesuffix('.dat') for p in parts)


def main():
    base_parts = load_assembly(BASE)
    draft = [p for p in load_assembly(DRAFT) if not (p.get('fixture') or p.get('external'))]
    names = {r['LDraw design']: r['Name'] for r in read_csv(BASE / 'parts.csv')}
    inventory = {r['design']: r for r in read_csv(DRAFT / 'inventory-check.csv')}
    inventory['99773'] = {'core': 4, 'expansion': 5, 'authorized_extra': 0}
    stock = {k: sum(int(r[col]) for col in ('core', 'expansion', 'authorized_extra'))
             for k, r in inventory.items()}
    descriptions = {k: r['description'] for k, r in inventory.items() if 'description' in r}
    descriptions.update(names)
    descriptions.update({'3648': '24-tooth spur gear (3648b)', '4265c': 'Half bush (32123)',
                         '4716': '2L single-start worm gear', '45590': 'Flexible rubber axle joiner'})
    groups = [
        ('Mast and chassis bridge', {'01 Chassis', '02 Mast'}),
        ('Guide rails and carriage', {'03 Guides', '04 Carriage'}),
        ('Lift transmission', {'05 Lift drive'}),
        ('Gripper frame and jaws', {'06 Gripper frame', '07 Jaws'}),
        ('EV3 sensors', {'08 Sensors'}),
    ]
    sections = []
    for title, module_groups in groups:
        module = [p for p in draft if p['group'] in module_groups and (
            p['group'] != '01 Chassis' or p['id'].startswith(('MAST-', 'UPPER-BRIDGE-'))
        )]
        sections.append((title, count(module)))
    now = count(base_parts)
    later = sum((bom for _, bom in sections), Counter())
    total = now + later
    assert now == Counter({r['LDraw design']: int(r['Quantity']) for r in read_csv(BASE / 'parts.csv')})
    assert set(total) <= set(stock) & set(descriptions)
    # The exact same part IDs can be shared across models only when their
    # corresponding old chassis instance is replaced by the standalone base.
    old_base = [p for p in draft if p['group'] == '01 Chassis'
                and not p['id'].startswith(('MAST-', 'UPPER-BRIDGE-'))]
    assert sum(later.values()) == len(draft) - len(old_base)
    assert len({p['id'] for p in draft}) == len(draft)
    gaps = {k: total[k] - stock[k] for k in total if total[k] > stock[k]}
    with (BASE / 'all-parts.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['LDraw design', 'Part', 'Drive base now', 'Later modules', 'Total',
                         'Reference allowance incl. authorized motor', 'Shortfall', *[title for title, _ in sections]])
        for k in sorted(total):
            writer.writerow([k, descriptions[k], now[k], later[k], total[k], stock[k],
                             gaps.get(k, 0), *[bom[k] for _, bom in sections]])

    def part_table(bom, thumbnails=False):
        rows = []
        for k in sorted(bom, key=lambda item: descriptions[item].casefold()):
            thumbnail = f'<img src="drawings/part-{k}.png" alt="">' if thumbnails else ''
            rows.append(f'<tr><td>{thumbnail}{html.escape(descriptions[k])}</td><td><code>{k}</code></td><td>{bom[k]}</td></tr>')
        return '<table><thead><tr><th>Part</th><th>Design ID</th><th>Qty</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>'

    combined = []
    for k in sorted(total, key=lambda item: descriptions[item].casefold()):
        note = f'{gaps[k]} short' if k in gaps else ('Fully allocated' if total[k] == stock[k] else '—')
        combined.append(f'<tr><td>{html.escape(descriptions[k])}</td><td><code>{k}</code></td>'
                        f'<td>{now[k] or "—"}</td><td>{later[k] or "—"}</td><td><b>{total[k]}</b></td>'
                        f'<td>{stock[k]}</td><td{" class=short" if k in gaps else ""}>{note}</td></tr>')
    chapters = ''.join(f'<h3>{title} <small>{sum(bom.values())} pieces</small></h3>{part_table(bom)}'
                       for title, bom in sections)
    gap_text = ', '.join(f'{n} × {descriptions[k]} ({k})' for k, n in sorted(gaps.items()))
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>EV3 G1 · Project parts list</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#edf3f8;color:#18354b;font:16px/1.6 system-ui,sans-serif}}main{{max-width:970px;margin:auto;padding:32px 20px}}header,section{{padding:24px;margin-bottom:18px;background:white;border:1px solid #d5e1ea;border-radius:12px}}h1,h2,h3{{line-height:1.2;margin-top:0}}h1{{font-size:clamp(30px,7vw,52px);margin-bottom:14px}}h3{{margin:32px 0 12px}}a{{color:#066b89}}nav{{display:flex;gap:12px;flex-wrap:wrap}}nav a{{background:#e9f4f9;padding:6px 12px;border-radius:6px}}small{{font-size:13px;color:#53697c;margin-left:8px}}table{{width:100%;border-collapse:collapse}}th,td{{padding:8px 10px;text-align:left;border-bottom:1px solid #e0e9ef}}th{{background:#eff6fa}}td img{{width:58px;height:42px;object-fit:contain;vertical-align:middle;margin-right:10px}}.warning{{background:#fff3da;border-left:4px solid #be7919;padding:12px 16px}}.short{{color:#9d391e;font-weight:700}}.scroll{{overflow:auto}}@media(max-width:560px){{main{{padding:10px}}header,section{{padding:14px}}th,td{{padding:6px}}}}@media print{{body{{background:white}}main{{padding:0}}header,section{{border:0;padding:0}}nav{{display:none}}thead{{display:table-header-group}}tr{{break-inside:avoid}}}}
</style></head><body><main><header><h1>EV3 G1 project parts</h1>
<p><b>{sum(now.values())} pieces for the drive base now</b> · <b>{sum(later.values())} modeled pieces for later</b> · <b>{sum(total.values())} modeled LEGO pieces altogether</b>.</p>
<p>Use the drive-base list for the build in progress. The later list keeps the mast bridge and the rest of the G1 draft while replacing the draft’s old rolling chassis with the current base.</p>
<nav><a href="#now">Build now</a><a href="#later">Set aside for later</a><a href="#combined">Combined totals</a><a href="index.html">Build instructions</a><a href="all-parts.csv" download>Download CSV</a></nav>
</header>
<section id="now"><h2>Build now · Drive base</h2><p>These are the pieces in the 24-step drive-base guide. Gather two compatible EV3 motor leads as well. The brick model shows the flat battery lid, so check your battery configuration before mounting the brick.</p>{part_table(now, True)}</section>
<section id="later"><h2>Set aside · Later modules</h2><p>These are the currently placed parts. The chassis bridge still needs to be fitted to the current base. Lift-drive supports and sensor mounts are still being completed, so their final hardware counts may change.</p>{chapters}
<h3>Hardware outside the modeled LEGO count</h3><ul><li>One NXTCam5 camera. The CAD uses a size allowance while its mount is being designed.</li><li>Eight compatible EV3 connection leads across the whole robot. Use two now for the drive base and set aside six for the two medium motors and four sensors. The core-set reference lists seven leads, so confirm where the eighth comes from.</li><li>One EV3-compatible battery setup for the brick. Confirm battery fit against the guide before mounting.</li><li>One estimated 1 cm test cube for the gripper. It is a test object.</li></ul></section>
<section id="combined"><h2>Combined totals · Check against the kits</h2>
<p class="warning"><b>Current combined shortfall:</b> {html.escape(gap_text)}. The base uses two 8L axles for the caster. The draft later modules call for three more. The two reference kit inventories list three altogether, leaving one for later after the base is built.</p>
<p>Reference allowance means one 45544 Core Set, one 45560 Expansion Set and the planned extra medium motor. Confirm your actual stock, especially fully allocated parts and alternate kit revisions. The quantities below count shared part types once per physical piece.</p>
<div class="scroll"><table><thead><tr><th>Part</th><th>ID</th><th>Now</th><th>Later</th><th>Total</th><th>Allowance</th><th>Stock note</th></tr></thead><tbody>{''.join(combined)}</tbody></table></div></section></main></body></html>'''
    (BASE / 'all-parts.html').write_text(page, encoding='utf-8')
    print(f'Now {sum(now.values())}, later {sum(later.values())}, total {sum(total.values())}; stock shortfalls {gaps}')


if __name__ == '__main__':
    main()
