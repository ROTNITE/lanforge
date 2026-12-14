import json, os, sys, tempfile, subprocess, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
env=dict(os.environ,PORT='4186',LANFORGE_DATA=tempfile.mkdtemp(prefix='lanforge-browser-'))
p=subprocess.Popen(['node','server.js'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
try:
 for _ in range(60):
  try:
   urllib.request.urlopen('http://127.0.0.1:4186/api/info',timeout=1);break
  except Exception:time.sleep(.15)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  errors=[]
  contexts=[];pages=[]
  def client(name,viewport={'width':1440,'height':900}):
   ctx=browser.new_context(viewport=viewport);contexts.append(ctx);page=ctx.new_page();pages.append(page)
   page.on('pageerror',lambda e: errors.append(str(e)))
   page.goto('http://127.0.0.1:4186/',wait_until='domcontentloaded',timeout=20000)
   page.locator('#nickname').fill(name);page.locator('#profile-form button[type=submit]').click()
   page.wait_for_function('window.LanforgeDiagnostics.status().connected',timeout=10000)
   return page
  a=client('Vasiliy');b=client('Guest')
  a.wait_for_function('LanforgeDiagnostics.state().people.filter(p=>p.online).length===2')
  a.screenshot(path=str(ROOT/'qa/library-desktop.png'),full_page=False)
  print('library and two users OK',flush=True)
  # create and join actual room through UI
  a.locator('[data-action=create][data-id=rift]').click();a.locator('#create-form button[type=submit]').click();a.wait_for_function('LanforgeDiagnostics.state().room?.game==="rift"')
  b.locator('[data-nav=rooms]').click();b.locator('[data-action=join]').first.click();b.wait_for_function('LanforgeDiagnostics.state().room?.players.length===2');b.locator('[data-action=ready]').click();a.wait_for_function('LanforgeDiagnostics.state().room.players.every(p=>p.ready)')
  a.screenshot(path=str(ROOT/'qa/lobby-desktop.png'))
  a.locator('[data-action=room-chat]').click();a.locator('#chat-input').fill('LAN hello');a.locator('#chat-form button').click();b.locator('[data-action=room-chat]').click();b.wait_for_function('document.getElementById("messages").innerText.includes("LAN hello")')
  print('room chat OK',flush=True)
  a.locator('#chat .chat-head button').click();b.locator('#chat .chat-head button').click()
  a.locator('[data-action=start]').click()
  for page in [a,b]:page.wait_for_function('LanforgeDiagnostics.status().frameReady',timeout=20000)
  print('rift both frames ready',flush=True)
  time.sleep(2)
  for page in [a,b]:
   frame=page.frames[1]
   print('rift',frame.url,frame.evaluate('({hud:!document.getElementById("hud").hidden,mode:document.getElementById("session-label").textContent,hp:document.getElementById("hp-text").textContent})'),flush=True)
  a.screenshot(path=str(ROOT/'qa/rift-lan-desktop.png'))
  print('ERRORS',errors,flush=True)
  browser.close()
finally:
 p.terminate();p.wait(timeout=10);print(p.stdout.read()[-5000:])
