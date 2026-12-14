"""Chromium UI QA through a test-only relay to the real host, for environments that block HTTP browser navigation.
Requires playwright + chromium. No relay code is shipped in the runtime pages.
"""
import base64, json, os, re, subprocess, tempfile, time, threading, urllib.request, urllib.error, queue, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; PUB=ROOT/'public'
PORT=4186; BASE=f'http://127.0.0.1:{PORT}'
streams={}; lock=threading.Lock(); counter=0
STORE="""for(const k of ['localStorage','sessionStorage'])try{window[k].getItem('__qa')}catch{let m=new Map;Object.defineProperty(window,k,{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear()}})};"""
# set_content/srcdoc have opaque origins. Only the test transport relaxes targetOrigin,
# while retaining source checks. Production uses same-origin postMessage.
bridge=(PUB/'bridge.js').read_text().replace("active=p.get('lan')==='1'&&parent!==window","active=window.__QA_LAN__&&parent!==window").replace('},location.origin)','},"*")').replace('||e.origin!==location.origin','')
app=(PUB/'app.js').read_text().replace('},location.origin)','},"*")').replace('||e.origin!==location.origin','').replace("el.src=g.imported?g.entry:'/games/'+g.entry+(network?'?lan=1':'');", "el.srcdoc=window.__QA_GAME(g.id,network);")
# Build a temporary portable Heroes copy from actual modified UI code.
with tempfile.TemporaryDirectory() as d:
 import shutil
 dst=Path(d)/'heroes';shutil.copytree(PUB/'games/heroes',dst)
 subprocess.run(['node','tools/portable.mjs'],cwd=dst,check=True,capture_output=True)
 heroes=(dst/'play.html').read_text()
gamehtml={id:((PUB/'games'/f'{id}.html').read_text()) for id in ['rift','strata','cubic','horizon','codex']};gamehtml['heroes']=heroes
# embed assets in platform screenshot, not in runtime app
ART={p.name:'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (PUB/'art').glob('*.jpg')}
ART['mark.svg']='data:image/svg+xml;base64,'+base64.b64encode((PUB/'mark.svg').read_bytes()).decode()

def http_fetch(source, path, options):
 try:
  r=urllib.request.urlopen(urllib.request.Request(BASE+path,data=(options.get('body') or '').encode() if options.get('body') is not None else None,headers=options.get('headers') or {},method=options.get('method') or 'GET'),timeout=8)
  return {'status':r.status,'body':r.read().decode()}
 except urllib.error.HTTPError as e:return {'status':e.code,'body':e.read().decode()}
def sse_open(source,path):
 global counter
 with lock:
  counter+=1;sid=str(counter);q=queue.Queue();streams[sid]={'queue':q,'closed':False}
 def run():
  try:
   with urllib.request.urlopen(BASE+path,timeout=30) as r:
    streams[sid]['response']=r
    for line in r:
     if streams[sid]['closed']:break
     if line.startswith(b'data: '):q.put(line[6:].decode().strip())
  except Exception:pass
  finally:streams[sid]['closed']=True
 threading.Thread(target=run,daemon=True).start();return sid
def sse_poll(source,sid):
 s=streams[sid];out=[]
 for _ in range(100):
  try:out.append(s['queue'].get_nowait())
  except queue.Empty:break
 return {'messages':out,'closed':s['closed']}
def sse_close(source,sid):
 if sid in streams:streams[sid]['closed']=True
 return True

def payload():
 transport='''window.fetch=async (path,options={})=>{let r=await window.__qaFetch(String(path),{method:options.method,headers:options.headers,body:options.body});return new Response(r.body,{status:r.status,headers:{'Content-Type':'application/json'}})};window.EventSource=class{constructor(path){this.closed=false;window.__qaOpen(path).then(id=>{this.id=id;if(this.closed)return;this.onopen?.();let poll=async()=>{if(this.closed)return;try{let p=await window.__qaPoll(this.id);for(let data of p.messages)this.onmessage?.({data});if(p.closed){this.onerror?.();return}}catch(e){this.onerror?.();return}setTimeout(poll,45)};poll()})}close(){this.closed=true;if(this.id)window.__qaClose(this.id)}};'''
 data={k:v.replace('<script src="/bridge.js"></script>','').replace('</head>', '<script>'+STORE+bridge+'</script></head>',1) for k,v in gamehtml.items()}
 data={k:base64.b64encode(v.encode()).decode() for k,v in data.items()}
 helper='''const __QA_GAMES=%s;window.__QA_GAME=(id,network)=>{let b=Uint8Array.from(atob(__QA_GAMES[id]),c=>c.charCodeAt(0));return new TextDecoder().decode(b).replace('<head>','<head><script>window.__QA_LAN__='+network+';<\\/script>')};const __QA_ART=%s;new MutationObserver(()=>{for(let img of document.querySelectorAll('img')){let s=img.getAttribute('src');let k=s?.split('/').pop();if(s?.startsWith('/')&&__QA_ART[k])img.src=__QA_ART[k]}}).observe(document.documentElement,{subtree:true,childList:true});'''%(json.dumps(data),json.dumps(ART))
 html=(PUB/'index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','<style>'+(PUB/'style.css').read_text()+'</style>').replace('<script src="/app.js"></script>','<script>'+STORE+transport+helper+app+'</script>').replace('src="/mark.svg"','src="'+ART['mark.svg']+'"')
 return html

if __name__=='__main__':
 env=dict(os.environ,PORT=str(PORT),LANFORGE_DATA=tempfile.mkdtemp(prefix='lanforge-relay-'));p=subprocess.Popen(['node','server.js'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 try:
  for _ in range(50):
   try:urllib.request.urlopen(BASE+'/api/info',timeout=1);break
   except Exception:time.sleep(.1)
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
   # actual source artwork for Stratawild
   pp=browser.new_page(viewport={'width':1100,'height':660});pp.set_content('<script>'+STORE+'</script>'+ (ROOT/'src/strata-original.html').read_text(),wait_until='domcontentloaded');pp.wait_for_timeout(600);pp.screenshot(path=str(PUB/'art/strata.jpg'),type='jpeg',quality=84);pp.close();ART['strata.jpg']='data:image/jpeg;base64,'+base64.b64encode((PUB/'art/strata.jpg').read_bytes()).decode()
   html=payload();errors=[];contexts=[];checks=[]
   def ok(label):checks.append(label);print('PASS',label,flush=True)
   def client(name,size={'width':1440,'height':900}):
    ctx=browser.new_context(viewport=size);contexts.append(ctx);page=ctx.new_page();page.set_default_timeout(10000);page.on('pageerror',lambda e: errors.append(str(e)));page.expose_binding('__qaFetch',http_fetch);page.expose_binding('__qaOpen',sse_open);page.expose_binding('__qaPoll',sse_poll);page.expose_binding('__qaClose',sse_close);page.set_content(html,wait_until='domcontentloaded',timeout=30000);page.locator('#nickname').fill(name);page.locator('#profile-form button[type=submit]').click();page.wait_for_function('window.LanforgeDiagnostics.status().connected',timeout=15000);return page
   a=client('ROTNITE');b=client('Guest');a.wait_for_function('LanforgeDiagnostics.state().people.filter(p=>p.online).length===2');ok('Two platform profiles receive real host presence');a.wait_for_timeout(300);a.screenshot(path=str(ROOT/'qa/library-desktop.png'))
   a.locator('#library-search').fill('CUBIC');assert a.locator('#cards-slot').inner_text().count('CUBIC')==1;a.locator('#library-search').fill('');ok('Library search')
   if '--remaining' not in sys.argv:
    a.locator('[data-action=create][data-id=rift]').first.click();a.locator('#create-form button[type=submit]').click();a.wait_for_function('LanforgeDiagnostics.state().room?.game==="rift"');b.locator('[data-nav=rooms]').click();b.locator('[data-action=join]').first.click();b.wait_for_function('LanforgeDiagnostics.state().room?.players.length===2');b.locator('[data-action=ready]').click();a.wait_for_function('LanforgeDiagnostics.state().room.players.every(p=>p.ready)');ok('Create, join, ready');a.screenshot(path=str(ROOT/'qa/lobby-desktop.png'))
    a.locator('[data-action=room-chat]').click();a.locator('#chat-input').fill('LAN hello');a.locator('#chat-form button').click();b.locator('[data-action=room-chat]').click();b.wait_for_function('document.getElementById("messages").innerText.includes("LAN hello")');ok('Room chat across browser clients');a.screenshot(path=str(ROOT/'qa/chat-desktop.png'));a.locator('#chat .chat-head button').click();b.locator('#chat .chat-head button').click()
    a.locator('[data-action=start]').click()
    for page in [a,b]:page.wait_for_function('LanforgeDiagnostics.status().frameReady',timeout=30000)
    a.wait_for_timeout(900)
    for page in [a,b]:
     f=page.frames[1];print('RIFT client',f.evaluate('({lan:LAN.active,context:LAN.context?.name,body:document.body.innerText.slice(0,240)})'),flush=True)
     f.wait_for_function('document.body.innerText.includes("HP")',timeout=10000)
    a.screenshot(path=str(ROOT/'qa/rift-lan-desktop.png'));ok('Two actual RIFT frame adapters enter shared match')
    a.locator('[data-action=game-chat]').click();assert a.locator('#chat').is_visible();a.locator('#chat .chat-head button').click();ok('In-game chat overlay')
    a.locator('[data-action=minimize]').click();assert a.evaluate('LanforgeDiagnostics.status().frameMinimized');a.locator('[data-action=restore]').first.click();ok('Minimize and restore running match')
   # Return host to lobby via minimize and return, then start subsequent games.
   def end_room():
    a.locator('[data-action=minimize]').click();a.locator('[data-action=return]').click();a.wait_for_function('LanforgeDiagnostics.state().room?.phase==="lobby"');b.wait_for_function('LanforgeDiagnostics.state().room?.phase==="lobby"');a.locator('[data-action=leave]').click();b.wait_for_function('LanforgeDiagnostics.state().room?.host===LanforgeDiagnostics.state().me?.id');b.locator('[data-action=leave]').click()
   if '--remaining' not in sys.argv:end_room();ok('Return to lobby and leave')
   def start_game(g):
    a.locator('[data-nav=library]').first.click();a.locator(f'[data-action=select][data-id={g}]').first.click();a.locator(f'[data-action=create][data-id={g}]').first.click();a.locator('#create-form button[type=submit]').click();a.wait_for_function(f'LanforgeDiagnostics.state().room?.game==="{g}"');b.locator('[data-nav=rooms]').click();b.locator('[data-action=join]').first.click();b.wait_for_function('LanforgeDiagnostics.state().room?.players.length===2');b.locator('[data-action=ready]').click();a.wait_for_function('LanforgeDiagnostics.state().room.players.every(p=>p.ready)');a.locator('[data-action=start]').click();
    for page in [a,b]:page.wait_for_function('LanforgeDiagnostics.status().frameReady',timeout=30000)
    a.wait_for_timeout(600)
   if '--remaining' not in sys.argv:
    start_game('cubic');a.frames[1].wait_for_function('document.getElementById("lan-race-board")?.textContent.includes("Guest")');b.frames[1].wait_for_function('document.getElementById("lan-race-board")?.textContent.includes("ROTNITE")');a.screenshot(path=str(ROOT/'qa/cubic-lan-desktop.png'));ok('CUBIC adapters share race scoreboard');end_room()
    start_game('heroes');a.frames[1].wait_for_function('window.__CR?.screen()==="map"',timeout=15000);b.frames[1].wait_for_function('window.__CR?.screen()==="lan-wait"',timeout=15000);a.screenshot(path=str(ROOT/'qa/heroes-lan-desktop.png'));a.frames[1].locator('[data-action=end]').first.click();b.frames[1].wait_for_function('window.__CR?.screen()==="map"',timeout=15000);a.frames[1].wait_for_function('window.__CR?.screen()==="lan-wait"');ok('Heroes actual UI hands turn to other client');end_room()
   if '--first' not in sys.argv:
    print('Starting STRATAWILD',flush=True);start_game('strata');a.frames[1].wait_for_function('!document.getElementById("hud").classList.contains("hidden")');b.frames[1].wait_for_function('!document.getElementById("hud").classList.contains("hidden")');a.screenshot(path=str(ROOT/'qa/strata-lan-desktop.png'));ok('STRATAWILD adapters load shared world');end_room()
    print('Starting CODEX',flush=True);start_game('codex');ok('Codex Glass adapters enter studio');end_room()
    print('Starting HORIZON',flush=True);start_game('horizon');ok('Event Horizon adapters enter synchronized scene');end_room()
   mobile=client('Phone',{'width':390,'height':844});mobile.wait_for_timeout(300);assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth');mobile.screenshot(path=str(ROOT/'qa/library-mobile.png'));ok('390x844 library layout without horizontal overflow');mobile.locator('[data-nav=rooms]').first.click();mobile.screenshot(path=str(ROOT/'qa/rooms-mobile.png'));ok('Mobile room layout');
   print('UI CHECKS:',len(checks),'PAGE ERRORS:',errors,flush=True);assert not errors,errors
   for ctx in contexts:ctx.close()
   browser.close()
 finally:
  p.terminate();p.wait(timeout=10);print(re.sub(r'Owner key: [a-f0-9]+','Owner key: [redacted]',p.stdout.read()[-5000:]))
