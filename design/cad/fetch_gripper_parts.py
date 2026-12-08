import urllib.request,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'library'/'subset'
seen=set()
def fetch(name):
 name=name.lower().replace('\\','/')
 if name in seen:return
 seen.add(name)
 for sub in ['parts','p']:
  path=ROOT/sub/name
  if path.exists():break
 else:
  for sub in ['parts','p']:
   try:
    data=urllib.request.urlopen(urllib.request.Request('https://library.ldraw.org/library/official/'+sub+'/'+name,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read()
    if not data.startswith(b'0 '):continue
    path=ROOT/sub/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);break
   except Exception:pass
  else:raise RuntimeError('Missing official geometry '+name)
 for line in path.read_text(encoding='utf-8-sig',errors='replace').splitlines():
  t=line.split()
  if t and t[0]=='1':fetch(' '.join(t[14:]))
for n in ['32014.dat','4519.dat','64781.dat','32905.dat','99380.dat','95652.dat','45590.dat','4716.dat','32034.dat']:
 fetch(n);print(n,'ready',flush=True)
