"""Render and validate the companion without changing either released CAD package."""
import csv
import hashlib
import json
import zipfile
from PIL import Image, ImageChops
from collections import Counter
from html import escape as h
from continuation_model import model, CAD, DESIGN, OUT
from publish_integrated_g1 import publish
from nxtcam_v5 import make_camera
from continuation_steps import GUIDES, sequence
from make_continuation_3d import ASSETS, scenes, write_viewer
from make_continuation_inventory import COLOR_NAMES, make_inventory
from verify_continuation import verify
from ldraw_geometry import metadata
from make_drive_base_guide import draw
from package_model import dependencies

PORTS=[('A','Medium motor','Lift','Support the carriage. Use only the short crank arc.'),('B','Large motor','Left wheel','Keep its existing base lead.'),('C','Large motor','Right wheel','Keep its existing base lead.'),('D','Medium motor','Jaws','Allow a loose loop for the moving carriage.'),('S1','Mindsensors NXTCam-v5','Object view','Use S1 with the PC USB cable unplugged.'),('S2','Gyro','Heading','Keep still during startup.'),('S3','Touch','Lower limit','Check pressed and released before hard contact.'),('S4','Ultrasonic','Forward range','Test a broad target before trying the cube.')]
NAMES={'60483':'2-hole liftarm (cross + round bore)','6536':'Perpendicular cross block','62462':'2L round tube','32525':'11-hole beam','32316':'5-hole beam','32524':'7-hole beam','32523':'3-hole beam','32062':'2L notched axle','3647':'8-tooth gear','3648':'24-tooth gear','64781':'13L toothed rack','99455':'EV3 medium motor','95648':'Touch sensor','95652':'Ultrasonic sensor','99380':'Gyro sensor','3706':'6L cross axle','3708':'12L cross axle','3737':'10L cross axle','44294':'7L cross axle','4519':'3L cross axle'}
def write(name,s):
    (OUT/name).write_bytes(s.encode('utf-8'))
def table(headers, rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{h(str(s))}</th>' for s in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{h(str(v))}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
VIEWER_SCRIPTS='<script defer src="step-meshes.js"></script><script defer src="step-viewer.js"></script>'
def page(title,body):
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+h(title)+' · EV3 G1</title><link rel="stylesheet" href="guide.css">'+VIEWER_SCRIPTS+'</head><body><main>'+body+'</main></body></html>'
def link(url,title):return f'<a href="{url}">{h(title)}</a>'
def fig(file,alt,caption,highlight=False):
    colors=f' data-original-src="drawings/{file}-original.png"' if highlight else ''
    return f'<figure data-diagram="{file}"><img src="drawings/{file}.png" alt="{h(alt)}"{colors}><figcaption>{h(caption)}</figcaption></figure>'
def main():
    make_camera()
    p,base,stock=model(); chapters=sequence(p)
    checks=verify(p,base,stock,chapters)
    OUT.mkdir(exist_ok=True); drawings=OUT/'drawings';drawings.mkdir(exist_ok=True)
    names={k:NAMES.get(k,r['Part']) for k,r in stock.items()}
    def bom(ids):return Counter(p[k]['file'][:-4] for k in ids if not p[k].get('external'))
    def order(c):return sorted(c,key=lambda k:names[k].casefold())
    trays={g:bom(n for step in steps for n in step['ids']) for g,steps in chapters.items()}
    now=bom(base); total=bom(p); available={k:int(r['Reference allowance incl. authorized motor']) for k,r in stock.items()}
    def pick(ids):
        variants=Counter((p[n]['file'][:-4],p[n]['color']) for n in ids if not p[n].get('external'))
        return '<ul class="tray">'+''.join(
            f'<li><img alt="" src="drawings/{part_picture[k,color]}"><b>{count} ×</b> {h(names[k])} <code>{k}</code>'
            f' <small>{h(COLOR_NAMES.get(color,f"LDraw color {color}"))}</small></li>'
            for (k,color),count in sorted(variants.items(),key=lambda entry:(names[entry[0][0]].casefold(),entry[0][1])))+'</ul>'
    write('placements.json',json.dumps(list(p.values()),indent=1))
    write('steps.json',json.dumps(chapters,indent=1))
    diagrams=scenes(p,chapters)
    write_viewer(p,diagrams)
    for file,(ids,fresh,view,marks) in diagrams.items():
        draw([p[n] for n in ids],set(fresh),drawings/(file+'.png'),view,marks)
    write('guide.css',(CAD/'continuation.css').read_text(encoding='utf-8'))
    left={k:available[k]-now[k] for k in stock}
    files=['index.html','guide.css','placements.json','steps.json','parts.csv','checks.json','credits.txt',*ASSETS]
    files.extend(f'drawings/{name}.png' for name in diagrams)
    for file,(ids,fresh,view,marks) in diagrams.items():
        if fresh:
            name=f'{file}-original.png'
            draw([p[n] for n in ids],set(),drawings/name,view,marks)
            files.append(f'drawings/{name}')
    files.extend(publish(p))
    needed={(p[n]['file'][:-4],p[n]['color']) for steps in chapters.values()
            for step in steps for n in step['ids'] if not p[n].get('external')}
    variants={}
    for part in p.values():
        key=(part['file'][:-4],part['color'])
        if key in needed:
            variants.setdefault(key,part)
    part_picture={}
    for (k,color),part in sorted(variants.items()):
        filename=f'part-{k}-{color}.png' if f'part-{k}.png' in part_picture.values() else f'part-{k}.png'
        part_picture[k,color]=filename
        path=drawings/filename
        draw([part],set(),path,(28,-54))
        with Image.open(path) as im:
            im=im.convert('RGB')
            box=ImageChops.difference(im,Image.new('RGB',im.size,im.getpixel((0,0)))).getbbox()
            im=im.crop(box); im.thumbnail((180,108),Image.Resampling.LANCZOS); im.save(path)
        files.append('drawings/'+path.name)
    for idx,(slug,title,summary) in enumerate(GUIDES,1):
        steps=chapters[slug]; toc=[]; articles=[]
        tray=trays[slug]
        stock_table=table(['Part','Design','Pick','Left after this tray'],[(names[k],k,tray[k],left[k]-tray[k]) for k in order(tray)])
        for i,s in enumerate(steps,1):
            c=bom(s['ids'])
            external='<p><b>Also bring one Mindsensors NXTCam-v5 and one EV3 lead.</b> The camera is counted separately from LEGO.</p>' if 'CAMERA' in s['ids'] else ''
            for k,n in c.items():
                left[k]-=n
                assert left[k]>=0,(slug,i,k)
            toc.append('<li>'+link(f'#step-{i}',s['title'])+'</li>')
            file=f'{slug}-{i}'
            if file in diagrams:
                image=fig(file,s['title'],('Blue highlights this step’s pieces. Pale parts show where they fit.' if s['ids'] else 'Use the numbered holes as reference.'),highlight=bool(s['ids']))
            elif slug=='combine': image=fig('layout','Assembled G1 robot','The crank, guide rods, moving jaw motor and camera mount are in their installed positions.')
            else:image=''
            cumulative=''
            over=f'{file}-so-far'
            if over in diagrams:
                cumulative='<details><summary>See the module so far</summary>'+fig(over,title,'Blue highlights the pieces added in this step.',highlight=True)+'</details>'
            actions=''.join('<li>'+h(x)+'</li>' for x in s['actions'])
            articles.append(f'<article id="step-{i}"><div class="kicker">{h(s["status"])}</div><h2><span class="stepnum">{i:02}</span>{h(s["title"])}</h2>'+
                            ('<h3>Pick from this tray</h3>'+pick(s['ids']) if c else '<p><b>No new LEGO pieces.</b></p>')+external+image+f'<ol>{actions}</ol><p class="{("hold" if s["status"]=="Final assembly" else "check")}"><b>Check before continuing.</b> {h(s["check"])}</p>'+cumulative+'</article>')
        prev=GUIDES[idx-2] if idx>1 else None; nxt=GUIDES[idx] if idx<len(GUIDES) else None
        nav=link('index.html','All guides')+' · '+link('model.html','3D robot')
        extras={
            'lift':'<p class="hold"><b>Keep A unplugged during assembly.</b> <a href="model.html?module=05%20Lift%20drive">See the moving linkage</a>. The crank replaces the old rack and worm drive. It can back-drive, so hold the carriage or put a block under it.</p>',
            'sensors':'<p>Bring three EV3 sensor leads. The two long pins on the right mast were fitted in the camera guide.</p>',
            'camera':'<p class="hold"><a href="model.html?module=Mindsensors%20NXTCam-v5">Inspect the camera in 3D</a> · <a href="model.html?module=09%20Camera%20mount">See its assembled mount</a></p><p><b>Check your camera first.</b> The <a href="https://mindsensors.com/pdfs/NXTCam5-User-Guide.pdf">Mindsensors guide</a> shows the board and connection. The 32 mm horizontal pitch, 8 mm vertical pitch, 5.1 mm bores and 12 mm housing depth in this model are estimates. Compare the lower mounting holes with a 7-hole beam. Leave the axles out if the fit differs.</p><p>Use the camera to acquire the cube ahead of the jaws. The bracket aims down about 37° and may lose sight of the cube at close range. Check the actual view at driving and pickup distances.</p>',
            'jaws':'<p>Bring motor lead D and your measured test cube. Keep the motor off during assembly.</p>',
            'combine':'<p class="hold"><b>Start unloaded.</b> Hold the frame while joining it to the mast. Keep separate support under the carriage when power is off.</p>'}.get(slug,'')
        body='<nav>'+nav+' · '+link('parts.html','Parts catalog')+'</nav>'+f'<header><div class="kicker">EV3 G1 / Guide {idx:02} of {len(GUIDES):02}</div><h1>{h(title)}</h1><p>{h(summary)}</p>{extras}<p>The wheel end is the front. Find left and right by looking from the caster toward the wheels. Count the first hole as 1.</p>'+f'<details><summary>Gather this tray · {sum(tray.values())} pieces</summary><p>Remaining stock assumes you have reserved the preceding trays.</p>{stock_table}</details><ol class="toc">{"".join(toc)}</ol></header>'+''.join(articles)
        if slug=='combine':
            ports=table(['Port','Device','Job','Check'],PORTS)
            body+=(CAD/'continuation_wiring.html').read_text(encoding='utf-8').replace('__PORTS__',ports)
        body+='<footer>'+ (link(prev[0]+'.html','← '+prev[1]) if prev else nav)+' · '+(link(nxt[0]+'.html',nxt[1]+' →') if nxt else nav)+'</footer>'
        write(slug+'.html',page(title,body));files.append(slug+'.html')
        print('Rendered',slug,flush=True)
    assert left=={k:n-total[k] for k,n in available.items()}
    with (OUT/'parts.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Design','Part','Kit + approved extra','Already in base',*[v[1] for v in GUIDES],'All trays','Robot total','Kit left','Earlier draft later count'])
        for k in order(stock):
            w.writerow([k,names[k],available[k],now[k],*[trays[g][k] for g,_,_ in GUIDES],total[k]-now[k],total[k],left[k],stock[k]['Later modules']])
    checks.update(base=len(base),additional=sum(total.values())-len(base),total=sum(total.values()),stock_scope='45544 + 45560 + one approved extra medium motor; colors pooled',no_shortfalls=min(left.values())>=0)
    checks['inventory_by_guide']={g:dict(pieces=sum(c.values()),design_quantities=dict(sorted(c.items()))) for g,c in trays.items()}
    checks['input_sha256']={f:hashlib.sha256((DESIGN/f).read_bytes()).hexdigest() for f in
        ['drive_base/assembly.json','drive_base/all-parts.csv','gripper_g1/assembly.json',
         'cad/library/subset/parts/mindsensors-nxtcam-v5.dat']}
    checks['placement_sha256']=hashlib.sha256((OUT/'placements.json').read_bytes()).hexdigest()
    checks['export_sha256']={f:hashlib.sha256((OUT/f).read_bytes()).hexdigest() for f in
         ['assembly.json','model.html','gripper-g1.glb','gripper-g1.mpd','steps.json','parts.csv']}
    write('checks.json',json.dumps(checks,indent=2))
    write('credits.txt','Illustrations derived from the LDraw Parts Library. Original headers and sources are in design/cad/library/subset in the repository.\nhttps://library.ldraw.org/\n\n'+'\n'.join(f'{f} | {metadata(f)["author"]} | {metadata(f)["license"]}' for f in sorted(dependencies(p.values())))+'\n')
    chapter_list='<ol class="chapters">'+''.join(f'<li>{link(g+".html",name)}<small>{sum(trays[g].values())} pieces · {h(desc)}</small></li>' for g,name,desc in GUIDES)+'</ol>'
    home=(CAD/'continuation_home.html').read_text(encoding='utf-8').replace('__CHAPTERS__',chapter_list).replace('__LAYOUT__',fig('layout','Integrated robot with the angled NXTCam-v5','The finished layout on the released 83-piece drive base. The lens looks down the approach to the jaws.')).replace('__LATER__',str(sum(total.values())-len(base))).replace('__TOTAL__',str(sum(total.values())))
    write('index.html',page('After the drive base',home))
    make_inventory()
    files.append('parts.html')
    (OUT/'browser-checks.json').unlink(missing_ok=True)
    package(files)
    print(f'{sum(total.values())} LEGO pieces + camera; {len(checks["passed_checks"])} targeted checks; {len(files)} offline files.')

def package(files):
    path=DESIGN/'EV3-G1-Continuation-Guide.zip'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(files):
            zi=zipfile.ZipInfo(fn,date_time=(2026,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(zi,(OUT/fn).read_bytes())
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and all(z.read(fn)==(OUT/fn).read_bytes() for fn in files)

if __name__=='__main__': main()
