"""Exercise the extracted offline guide with a dedicated headless Chrome profile."""
from make_continuation_guide import DESIGN, OUT, package
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory, gettempdir
from PIL import Image, ImageChops
import hashlib,json,os,subprocess,time,urllib.request,base64
import websocket
archive=DESIGN/'EV3-G1-Continuation-Guide.zip'
chrome=os.environ.get('CHROME',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
evidence={'viewports': [390,1280], 'height':850, 'pages':[], 'WebGL':[], 'build_diagrams':[], 'original_colors':[]}
with TemporaryDirectory(prefix='g1-pages-') as tmp:
 root=Path(tmp)
 extracted=root/'guide'
 with ZipFile(archive) as z:
  names=sorted(set(z.namelist())-{'browser-checks.json'})
  assert z.testzip() is None and all(z.read(n)==(OUT/n).read_bytes() for n in names)
  evidence['sha256']={n:hashlib.sha256(z.read(n)).hexdigest() for n in names}
  z.extractall(extracted)
 profile=root/'chrome'
 proc=subprocess.Popen([chrome,'--headless=new','--enable-unsafe-swiftshader','--use-angle=swiftshader','--enable-webgl','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for i in range(125):
   if (profile/'DevToolsActivePort').exists():break
   time.sleep(.1)
  port=(profile/'DevToolsActivePort').read_text().splitlines()[0]
  tabs=json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json/list'))
  sock=websocket.create_connection(tabs[0]['webSocketDebuggerUrl'],suppress_origin=True,timeout=15)
  seq=0
  def call(method,params={}):
   global seq
   seq+=1;sock.send(json.dumps(dict(id=seq,method=method,params=params)))
   while True:
    res=json.loads(sock.recv())
    if res.get('id')==seq:
     assert 'error' not in res,res
     return res.get('result',{})
  def ev(s):return call('Runtime.evaluate',{'expression':s,'returnByValue':True})['result'].get('value')
  def wait_for(expression):
   for _ in range(150):
    result=ev(expression)
    if result:return result
    time.sleep(.04)
   raise AssertionError(expression)
  call('Page.enable')
  evidence['browser']=call('Browser.getVersion')['product']
  for width in evidence['viewports']:
   call('Emulation.setDeviceMetricsOverride',{'width':width,'height':850,'deviceScaleFactor':1,'mobile':False})
   for page in sorted(extracted.glob('*.html')):
    uri=page.as_uri()
    call('Page.navigate',{'url':uri})
    for i in range(150):
     if ev('location.href==='+json.dumps(uri)+' && document.readyState==="complete"'):break
     time.sleep(.04)
    report=ev('''(()=>{document.querySelectorAll("details").forEach(d=>d.open=true);return {title:document.querySelector("h1")?.innerText,overflow:document.documentElement.scrollWidth>innerWidth,imgs:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src),anchors:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash),styles:document.styleSheets.length}})()''')
    assert report and report['title'] and not report['overflow'] and not report['imgs'] and not report['anchors'] and report['styles'],(page,width,report)
    if page.name=='model.html':
     assert ev('document.body.dataset.render')=='ok',ev('document.querySelector("#status").textContent')
     for pos,(lh,ja,group) in enumerate([(0,0,'all'),(6,8,'all'),(3,4,'05 Lift drive'),(4,6,'09 Camera mount'),(0,0,'Mindsensors NXTCam-v5')]):
      ev(f"document.getElementById('lift').value={lh};document.getElementById('jaw').value={ja};document.getElementById('module').value='{group}';document.getElementById('module').dispatchEvent(new Event('input'));")
      time.sleep(.38)
      data=ev('({...document.body.dataset})'); assert data['glError']=='0' and data['lift']==str(lh) and data['jaw']==str(ja),data
      assert ev("document.getElementById('module').value")==group
      evidence['WebGL'].append(dict(width=width,group=group,lift=lh,jaw=ja,glError=data['glError']))
      snap=call('Page.captureScreenshot',{'format':'png'})
      (Path(gettempdir())/f'g1-{width}-{pos}.png').write_bytes(base64.b64decode(snap['data']))
     assert ev("document.getElementById('reset').click();document.getElementById('module').value")=='all'
     ev("document.getElementById('view').focus()")
     before=ev('[yaw,distance]')
     for k in ['ArrowLeft','+']:
      call('Input.dispatchKeyEvent',dict(type='keyDown',key=k))
      call('Input.dispatchKeyEvent',dict(type='keyUp',key=k))
     time.sleep(.25)
     after=ev('[yaw,distance]')
     assert after[0]<before[0] and after[1]<before[1]
     assert ev("document.body.dataset.glError")=='0'
    diagrams=ev("[...document.querySelectorAll('figure[data-diagram]')].map(f=>f.dataset.diagram)")
    if diagrams:
     wait_for("document.querySelector('.step-viewer canvas')?.dataset.diagram")
     assert ev("document.querySelector('figure[data-diagram]').classList.contains('diagram-open')")
     assert ev("!document.querySelector('header [data-color-toggle]')")
     for position, name in enumerate(diagrams):
      figure=f"document.querySelectorAll('figure[data-diagram]')[{position}]"
      toggle=figure+".querySelector('[data-color-toggle]')"
      image=figure+".querySelector('img')"
      if position:
       ev(figure+".querySelector('[data-view-toggle]').click()")
      wait_for(figure+""".querySelector('canvas')?.dataset.diagram === """+json.dumps(name))
      state=ev("({..."+figure+".querySelector('canvas').dataset})")
      assert int(state['parts'])==ev(f"continuationSteps.diagrams[{json.dumps(name)}][0].length"), state
      assert state['glError']=='0' and ev("document.querySelectorAll('.step-viewer canvas').length")==1, state
      original=ev(f"{image}.dataset.originalSrc")
      assert ev(f"Boolean({toggle})")==bool(original), name
      if original:
       assert state['colors']=='highlighted' and ev(f"{toggle}.getAttribute('aria-pressed')")=='false'
       highlighted=ev(f"{image}.getAttribute('src')")
       with Image.open(extracted/highlighted) as a, Image.open(extracted/original) as b:
        assert a.size==b.size and ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox(),original
       shot=figure+".querySelector('canvas').toDataURL()"
       before_pixels=ev(shot)
       ev(f"{toggle}.click()")
       wait_for(f"{figure}.querySelector('canvas').dataset.colors==='original' && {image}.complete && {image}.naturalWidth && {image}.getAttribute('src')==={image}.dataset.originalSrc")
       assert before_pixels!=ev(shot), (page,width,name)
       assert ev("document.querySelectorAll('[data-color-toggle][aria-pressed=true]').length")==1
       ev(f"{toggle}.click()")
       wait_for(f"{figure}.querySelector('canvas').dataset.colors==='highlighted'")
       assert ev(shot)==before_pixels and ev(f"{image}.getAttribute('src')")==highlighted
       evidence['original_colors'].append(dict(page=page.name,width=width,diagram=name,canvas_pixels_changed=True))
      else:
       assert state['colors']=='original', state
      assert ev("document.documentElement.scrollWidth<=innerWidth"), (page,width,name)
      labels=ev(figure+""".querySelectorAll('svg text').length""")
      assert labels==ev(f"continuationSteps.diagrams[{json.dumps(name)}][3].length"), (page,width,name,labels)
      evidence['build_diagrams'].append(dict(width=width,page=page.name,diagram=name,parts=int(state['parts']),callouts=labels))
     if page.name=='mast.html':
      toggle="document.querySelector('[data-diagram=mast-1] [data-color-toggle]')"
      ev("""if (!document.querySelector('[data-diagram=mast-1].diagram-open')) {
       document.querySelector('[data-diagram=mast-1] > .diagram-toggle').click();
      }""")
      wait_for("document.querySelector('.step-viewer canvas')?.dataset.diagram==='mast-1'")
      ev("document.querySelector('.step-viewer canvas').focus()")
      before=ev("({...document.querySelector('.step-viewer canvas').dataset})")
      for key in ['ArrowLeft','+']:
       call('Input.dispatchKeyEvent',dict(type='keyDown',key=key))
       call('Input.dispatchKeyEvent',dict(type='keyUp',key=key))
      wait_for("Number(document.querySelector('.step-viewer canvas').dataset.zoom)>1")
      after=ev("({...document.querySelector('.step-viewer canvas').dataset})")
      assert float(after['yaw'])>float(before['yaw']), (before,after)
      labels_before=ev("document.querySelector('.step-viewer svg').innerHTML")
      ev(f"{toggle}.focus()")
      for event in ['keyDown','keyUp']:
       call('Input.dispatchKeyEvent',dict(type=event,key=' ',code='Space',windowsVirtualKeyCode=32))
      wait_for("document.querySelector('.step-viewer canvas').dataset.colors==='original'")
      after_toggle=ev("({...document.querySelector('.step-viewer canvas').dataset})")
      assert all(after_toggle[k]==after[k] for k in ('yaw','pitch','zoom','diagram','parts'))
      assert labels_before==ev("document.querySelector('.step-viewer svg').innerHTML")
      call('Emulation.setEmulatedMedia', {'media':'print'})
      assert ev("""(() => {
        const figure=document.querySelector('.diagram-open');
        return getComputedStyle(figure.querySelector('img')).display!=='none' &&
               getComputedStyle(figure.querySelector('.step-viewer')).display==='none';
      })()""")
      call('Emulation.setEmulatedMedia', {'media':'screen'})
      ev("document.querySelector('[data-reset]').click()")
      wait_for("document.querySelector('.step-viewer canvas').dataset.zoom==='1'")
      ev("document.querySelector('.diagram-open>[data-view-toggle]').click()")
      assert ev("!document.querySelector('.step-viewer') && !document.querySelector('.diagram-open')")
      assert ev("document.querySelector('[data-diagram=mast-1] img').getAttribute('src')")== 'drawings/mast-1-original.png'
      ev("document.querySelector('[data-diagram=mast-2]>[data-view-toggle]').click()")
      wait_for("document.querySelector('.step-viewer canvas')?.dataset.diagram==='mast-2'")
      assert ev("document.querySelector('.step-viewer canvas').dataset.colors")== 'highlighted'
      ev("document.querySelector('[data-diagram=mast-1]>[data-view-toggle]').click()")
      wait_for("document.querySelector('.step-viewer canvas')?.dataset.diagram==='mast-1'")
      assert ev("document.querySelector('.step-viewer canvas').dataset.colors")== 'original'
      ev("document.querySelector('.step-viewer input').click()")
      wait_for("!document.querySelector('.step-viewer svg text')")
      ev("document.querySelector('.step-viewer input').click()")
      wait_for("document.querySelector('.step-viewer svg text')?.textContent")
      ev("document.querySelector('.step-viewer canvas').scrollIntoView({block:'center'})")
      snap=call('Page.captureScreenshot',{'format':'png'})
      (Path(gettempdir())/f'g1-build-step-{width}.png').write_bytes(base64.b64decode(snap['data']))
    evidence['pages'].append(dict(width=width,page=page.name))
    print(width,page.name,'OK')
  # Exercise the actual fallback with WebGL disabled before the document loads.
  call('Page.addScriptToEvaluateOnNewDocument', {'source': """
   const getContext = HTMLCanvasElement.prototype.getContext;
   HTMLCanvasElement.prototype.getContext = function(type, ...options) {
    return type.startsWith('webgl') ? null : getContext.call(this, type, ...options);
   };
  """})
  call('Page.navigate', {'url': (extracted/'mast.html').as_uri()})
  wait_for("location.pathname.endsWith('/mast.html') && document.readyState==='complete'")
  assert ev("!document.querySelector('.step-viewer') && !document.querySelector('[data-color-toggle]').hidden")
  ev("document.querySelector('[data-color-toggle]').click()")
  call('Emulation.setEmulatedMedia', {'media':'print'})
  wait_for("""(() => {
   const img=document.querySelector('[data-diagram=mast-1] img');
   return img.complete && img.naturalWidth && img.src.endsWith('-original.png') &&
          getComputedStyle(img).display!=='none' &&
          getComputedStyle(document.querySelector('[data-color-toggle]')).display==='none';
  })()""")
  evidence['original_colors_fallback']='Verified with WebGL disabled and print media enabled'
 finally:
  try:call('Browser.close')
  except Exception:pass
  try:proc.wait(timeout=10)
  except subprocess.TimeoutExpired:proc.terminate();proc.wait()

evidence['passed']=['Offline ZIP content','All images loaded','Local anchor targets','No horizontal overflow','Lift and jaw positions','Module isolation and reset','Keyboard orbit and zoom','All build diagrams and callouts','Build diagram reset and drawing fallback','Original CAD colors in drawings, WebGL and print','WebGL error checks']
(OUT/'browser-checks.json').write_bytes(json.dumps(evidence,indent=2).encode('utf-8'))
package(names+['browser-checks.json'])
print('Browser evidence saved and ZIP verified.')
