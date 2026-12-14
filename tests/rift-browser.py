"""Real host + Chromium game client, with a QA-only HTTP/SSE relay because direct localhost is blocked in this sandbox.
Usage: python tests/rift-browser.py [--root PATH] [--baseline]
"""
import asyncio, json, os, queue, subprocess, tempfile, threading, time, urllib.request, argparse, statistics, shutil
from pathlib import Path
from playwright.async_api import async_playwright
parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--baseline',action='store_true');args=parser.parse_args();ROOT=args.root.resolve();PORT=4193;BASE=f'http://127.0.0.1:{PORT}'

def req(path,data=None,token=None):
 h={'Content-Type':'application/json'}
 if token:h['Authorization']='Bearer '+token
 r=urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data).encode(),headers=h)
 with urllib.request.urlopen(r,timeout=4) as f:return json.load(f)

class Client:
 def __init__(self,name):
  r=req('/api/session',{'name':name});self.id=r['id'];self.token=r['token'];self.q=queue.Queue();self.connected=threading.Event();self.stop=False;self.thread=threading.Thread(target=self.read,daemon=True);self.thread.start();assert self.connected.wait(3)
 def read(self):
  try:
   with urllib.request.urlopen(BASE+'/api/events?token='+self.token,timeout=15) as f:
    self.connected.set()
    while not self.stop:
     line=f.readline()
     if not line:break
     if line.startswith(b'data: '):
      m=json.loads(line[6:]);
      if m.get('type')=='game':self.q.put((time.monotonic()+.045,m))
  except Exception as e:
   if not self.stop:print('SSE relay',str(e),flush=True)
 def action(self,type,**data):return req('/api/action',{'type':type,**data},self.token)
 def game(self,kind,data,session):return self.action('game',kind=kind,data=data,session=session)

async def main():
 data=tempfile.mkdtemp(prefix='rift-smooth-qa-');proc=subprocess.Popen(['node','server.js'],cwd=ROOT,env={**os.environ,'PORT':str(PORT),'LANFORGE_DATA':data},stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
 a=b=None
 try:
  for _ in range(60):
   try:req('/api/info');break
   except Exception:await asyncio.sleep(.1)
  a,b=Client('Host'),Client('Guest');r=a.action('create',game='rift',difficulty='story');b.action('join',code=r['state']['room']['code']);b.action('ready',ready=True);r=a.action('start');sid=r['state']['room']['session'];b.game('enter',{},sid)
  async with async_playwright() as pw:
   browser=await pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-background-timer-throttling','--disable-renderer-backgrounding'])
   page=await browser.new_page(viewport={'width':800,'height':500});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
   async def api(source,kind,data):
    if kind=='input':await asyncio.sleep(.045)
    res=await asyncio.to_thread(a.game,kind,data,sid)
    if kind=='input':await asyncio.sleep(.045)
    return res
   async def poll(source):
    out=[];t=time.monotonic()
    while not a.q.empty():
     # Queue is ordered; only release after the injected downlink delay.
     with a.q.mutex:
      if not a.q.queue or a.q.queue[0][0]>t:break
     _,m=a.q.get_nowait();out.append(m)
    return out
   await page.expose_binding('__qaApi',api);await page.expose_binding('__qaPoll',poll)
   stub='''(()=>{const ctx={id:%s,name:'Host',leader:%s};const handlers={};let busy=false;window.LAN={active:true,context:ctx,leader:true,now:()=>Date.now(),on(k,f){(handlers[k]??=[]).push(f)},ready(f){f(ctx);setTimeout(()=>LAN.send('enter',{}),0)},send:(k,d)=>window.__qaStop?Promise.resolve({ok:true,seq:d?.seq,ackActions:d?.edges||{}}):window.__qaApi(k,d),exit(){},notify(){}};setInterval(async()=>{if(busy||window.__qaStop)return;busy=true;try{for(let m of await window.__qaPoll()){for(let f of handlers[m.kind]||[])f(m.data)}}finally{busy=false}},12)})()'''%(json.dumps(a.id),json.dumps(a.id))
   html=(ROOT/'public/games/rift.html').read_text();html=html.replace('<script src="/bridge.js"></script>','<script>'+stub+'</script>',1).replace("if(new URLSearchParams(location.search).has('qa'))window.__RIFT=",'if(true)window.__RIFT=',1)
   await page.set_content(html,wait_until='domcontentloaded',timeout=20000)
   await page.wait_for_function('window.__RIFT?.active',timeout=15000)
   await page.evaluate("__RIFT.opts.quality='low';__RIFT.opts.effects=false;__RIFT.opts.shake=false;__RIFT.opts.view='fps';__RIFT.opts.sound=false;__RIFT.opts.music=false;")
   await page.wait_for_timeout(350)
   result=await page.evaluate('''async()=>{const r=__RIFT,s=[];let start=performance.now(),p=r.game.p,origin={x:p.x,z:p.z,ammo:p.ammo[0]},last=origin;const key=(type,code)=>document.body.dispatchEvent(new KeyboardEvent(type,{code,key:code==='KeyW'?'w':'',bubbles:true}));key('keydown','KeyW');document.getElementById('world').dispatchEvent(new PointerEvent('pointerdown',{button:0,pointerType:'mouse',clientX:400,clientY:250,pointerId:100,bubbles:true}));await new Promise(resolve=>{function frame(t){let p=r.game.p,d=window.RIFTNetworkDiagnostics?.();s.push({t:t-start,x:p.x,z:p.z,ammo:p.ammo[0],cx:r.renderer.camera.pos[0],cz:r.renderer.camera.pos[2],host:d?.hostPosition});if(t-start>=1300)resolve();else requestAnimationFrame(frame)}requestAnimationFrame(frame)});key('keyup','KeyW');window.dispatchEvent(new PointerEvent('pointerup',{button:0,pointerType:'mouse',bubbles:true}));await new Promise(r=>setTimeout(r,550));let p2=r.game.p;return {origin,s,stop:{x:p2.x,z:p2.z,ammo:p2.ammo[0]},diag:window.RIFTNetworkDiagnostics?.()||null,mode:r.game.mode,frames:r.frameCount}}''')
   samples=result['s'];d=[(q['t'],((q['x']-result['origin']['x'])**2+(q['z']-result['origin']['z'])**2)**.5) for q in samples];first=next((round(t,1) for t,x in d if x>.001),None);first_fire=next((round(q['t'],1) for q in samples if q['ammo']<result['origin']['ammo']),None)
   steady=[(x,y) for x,y in zip(samples,samples[1:]) if x['t']>200 and y['t']<1200];stationary=sum(abs(y['z']-x['z'])<.0001 and abs(y['x']-x['x'])<.0001 for x,y in steady)
   print(json.dumps({'baseline':args.baseline,'renderer':await page.evaluate("__RIFT.renderer.gpu?'WebGL2':'Canvas3D'"),'firstMotionMs':first,'firstAmmoDecreaseMs':first_fire,'frameCountDuringMotion':len(samples),'stationaryFramesSteady':stationary,'steadyFrames':len(steady),'medianFrameMs':round(statistics.median([y['t']-x['t'] for x,y in zip(samples,samples[1:])]),1),'distance':round(d[-1][1],3),'afterReleaseDistance':round(((result['stop']['x']-samples[-1]['x'])**2+(result['stop']['z']-samples[-1]['z'])**2)**.5,3),'diagnostics':result['diag'],'errors':errors},ensure_ascii=False),flush=True)
   assert not errors,errors;assert first is not None and first_fire is not None;assert d[-1][1]>1.5;assert result['mode']=='playing';assert result['stop']['ammo']<result['origin']['ammo'];
   if not args.baseline:
    assert result['diag'] and result['diag']['snapshotHz']>=24;assert result['diag']['pendingInputs']<=4;assert result['diag']['hostDroppedMs']<150;assert result['diag']['lastSnapshotAgeMs']<500;assert result['diag']['renderFps']>0;assert ((result['stop']['x']-result['diag']['hostPosition']['x'])**2+(result['stop']['z']-result['diag']['hostPosition']['z'])**2)**.5<.5
   await page.evaluate("window.__qaStop=true");await page.wait_for_timeout(350);await browser.close()
 finally:
  if a:a.stop=True
  if b:b.stop=True
  proc.terminate();proc.wait(timeout=5);err=proc.stderr.read();
  if err:print(err[-4000:],flush=True)
  shutil.rmtree(data,ignore_errors=True)
asyncio.run(main())
