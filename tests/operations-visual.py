import sys,os,re,urllib.request,time,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];qa=root/'qa/operations';qa.mkdir(exist_ok=True)
base=os.environ.get('LANFORGE_QA_BASE','http://127.0.0.1:4197')
store="""for(const k of ['localStorage','sessionStorage'])try{window[k].getItem('__qa')}catch{let m=new Map;Object.defineProperty(window,k,{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear()}})};"""
def read(p):return urllib.request.urlopen(base+p,timeout=8).read().decode()
def html(p):return read(p).replace('<script src="/bridge.js"></script>','').replace('<head>','<head><script>'+store+'</script>',1)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for name,w,h in [('desktop',1440,900),('mobile',390,844),('landscape',844,390)]:
  p=browser.new_page(viewport={'width':w,'height':h},has_touch=name!='desktop');errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.set_default_timeout(10000)
  s=html('/games/rift.html').replace("if(new URLSearchParams(location.search).has('qa'))window.__RIFT=","if(true)window.__RIFT=")
  p.set_content(s,wait_until='domcontentloaded');p.wait_for_function('window.__RIFT');p.evaluate("__RIFT.opts.quality='low'");p.locator('#start-btn').click();p.wait_for_function('__RIFT.game.mode==="playing"');p.wait_for_timeout(350);p.screenshot(path=str(qa/f'rift-combat-{name}.jpg'),type='jpeg',quality=84)
  p.evaluate('__RIFT.game.spawnQueue=[];__RIFT.game.enemies=[];__RIFT.game.remaining=0');p.wait_for_function('document.querySelectorAll("[data-route]").length===5');p.locator('[data-route=salvage]').click();assert p.locator('[data-route=salvage]').get_attribute('aria-pressed')=='true';assert p.locator('[data-deploy]').is_disabled();p.locator('[data-upgrade]').first.click();assert not p.locator('[data-deploy]').is_disabled();p.locator('#modal').evaluate('(m)=>m.scrollTop=0');p.screenshot(path=str(qa/f'rift-operations-{name}.jpg'),type='jpeg',quality=84)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('[data-deploy]').click();p.wait_for_function('__RIFT.game.mode==="playing"&&__RIFT.game.operation.id==="salvage"');assert p.evaluate('__RIFT.game.pickups.filter(p=>p.opCache).length')==3;assert not errors,errors;print('PASS RIFT plan, module, deploy, objective, '+name,flush=True);p.close()
 for name,path in [('cubic','/games/cubic.html'),('strata','/games/strata.html'),('horizon','/games/horizon.html'),('codex','/games/codex.html')]:
  for w,h in [(1280,800),(390,844)]:
   p=browser.new_page(viewport={'width':w,'height':h},has_touch=w<500);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(12000);p.set_content(html(path),wait_until='domcontentloaded',timeout=25000);p.wait_for_timeout(900)
   if name=='cubic':
    p.locator('#focusCube').click();assert p.locator('#focusCube').get_attribute('aria-pressed')=='true';assert p.locator('.right').is_hidden();p.locator('#focusCube').click();assert p.locator('#focusCube').get_attribute('aria-pressed')=='false';p.locator('#shuffleBtn').click();p.wait_for_timeout(300)
   if name=='strata':
    p.locator('#newBtn').click();p.wait_for_function("!document.getElementById('hud').classList.contains('hidden')");p.locator('#invBtn').click();p.locator('#recipeQuery').fill('доски');assert p.locator('#recipes .recipe').count()==1;p.locator('#recipeQuery').fill('')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,w);assert not errors,(name,errors);p.screenshot(path=str(qa/f'{name}-{w}.jpg'),type='jpeg',quality=84);print('PASS '+name+' '+str(w)+' visual and no JS errors',flush=True);p.close()
 browser.close()
