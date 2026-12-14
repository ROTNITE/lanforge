"""BLACKOUT 2.0.1: native Pointer Lock, unbounded yaw and denied-lock fallback.
Optional: python tests/browser_look.py (requires Playwright + Chromium).
"""
from pathlib import Path
import json, math, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'dist/index.html').read_text().replace("new URLSearchParams(location.search).has('qa')","true")
checks=[]
def check(name,condition):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
def wait(p,expr):p.wait_for_function(expr,timeout=12000)
def yaw(p):return p.evaluate('__RIFT.renderer.camera.lookYaw')
def pitch(p):return p.evaluate('__RIFT.renderer.camera.pitch')
def lock(p):return p.evaluate("document.pointerLockElement===document.getElementById('world')")
def stage(p):
    p.evaluate('''()=>{let g=__RIFT.game;g.spawnQueue=[];g.enemies=[];g.remaining=20;g.p.health=9999;g.p.shield=9999;}''')
def relative(p,dx,dy):
    # Pointer lock is truly active in this Chromium. Dispatch controlled relative
    # deltas to verify multiple rotations independent of its finite virtual mouse.
    p.evaluate('''([dx,dy])=>document.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,movementX:dx,movementY:dy,clientX:500,clientY:325}))''',[dx,dy])
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    p=browser.new_page(viewport={'width':1000,'height':650});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);wait(p,'__RIFT.frameCount>2');p.locator('#start-btn').click();wait(p,"document.pointerLockElement===document.getElementById('world')");stage(p);check('native pointer lock automatically acquired from Start click',lock(p) and not p.locator('#look-hint').is_visible())
    # Actual trusted mouse motion with native lock: client position fixed, yaw moves.
    p.evaluate("window.__mouseSamples=[];document.addEventListener('mousemove',e=>__mouseSamples.push({x:e.clientX,y:e.clientY,dx:e.movementX,trusted:e.isTrusted}));")
    start=yaw(p);p.mouse.move(600,300);p.mouse.move(800,300,steps=4);p.wait_for_timeout(120)
    samples=p.evaluate('__mouseSamples');check('native mouse events rotate camera',abs(yaw(p)-start)>.2 and any(s['trusted'] and s['dx'] for s in samples));check('locked cursor does not move to screen boundary',len({(s['x'],s['y']) for s in samples if s['trusted']})==1)
    # Controlled, document-level relative events beyond many full rotations.
    start=yaw(p);sens=p.evaluate('__RIFT.opts.sensitivity');p.evaluate('''()=>{for(let i=0;i<60;i++)document.dispatchEvent(new MouseEvent('mousemove',{movementX:250,movementY:0,bubbles:true,clientX:500,clientY:325}))}''');delta=yaw(p)-start;check('right turn exceeds 7 full rotations without clipping',abs(delta+60*250*.003*sens)<1e-8 and abs(delta)>7*math.tau)
    p.evaluate('''()=>{for(let i=0;i<60;i++)document.dispatchEvent(new MouseEvent('mousemove',{movementX:-250,movementY:0,bubbles:true,clientX:500,clientY:325}))}''');check('left turn exceeds 7 full rotations and returns exactly',abs(yaw(p)-start)<1e-8)
    before=yaw(p);p.evaluate("document.getElementById('world').dispatchEvent(new PointerEvent('pointermove',{pointerType:'mouse',movementX:200,clientX:900,clientY:300,bubbles:true}))");check('no duplicate pointermove rotation under lock',yaw(p)==before)
    relative(p,0,-2000);check('look up reaches near vertical safely',math.radians(87)<pitch(p)<math.pi/2);relative(p,0,2000);check('look down reaches near vertical safely',-math.pi/2<pitch(p)<-math.radians(87));relative(p,0,-300);check('vertical angle reverses immediately after limit',pitch(p)>-1)
    p.wait_for_timeout(100);check('camera basis remains finite after extreme rotation',p.evaluate('__RIFT.renderer.camera.forward.every(Number.isFinite)&&__RIFT.renderer.camera.up.every(Number.isFinite)'))
    p.evaluate('document.exitPointerLock()');wait(p,'!__RIFT.active');check('native lock loss pauses and frees cursor',not lock(p) and p.locator('[data-do=resume]').is_visible());before=yaw(p);relative(p,300,0);check('no look motion while paused',yaw(p)==before)
    p.locator('[data-do=resume]').click();wait(p,"document.pointerLockElement===document.getElementById('world')");check('resume button reacquires native lock',lock(p) and p.evaluate('__RIFT.active'))
    p.keyboard.press('Escape');wait(p,'!__RIFT.active&&!document.pointerLockElement');check('Escape pauses and releases locked mouse',p.locator('[data-do=resume]').is_visible());p.locator('[data-do=resume]').click();wait(p,"document.pointerLockElement===document.getElementById('world')");check('resume after Escape recaptures lock',lock(p))
    p.keyboard.press('KeyV');wait(p,'!document.pointerLockElement&&!__RIFT.renderer.camera.firstPerson');check('V releases lock and retains tactical mode',p.evaluate('__RIFT.active'))
    p.keyboard.press('KeyV');wait(p,"document.pointerLockElement===document.getElementById('world')&&__RIFT.renderer.camera.firstPerson");check('V back to FPS acquires native lock',lock(p))
    # Wave upgrade must let the player click, then reacquire after selection.
    p.evaluate('''()=>{let g=__RIFT.game;g.remaining=0;g.enemies=[];g.spawnQueue=[]}''');wait(p,"__RIFT.game.mode==='upgrade'&&!document.pointerLockElement");check('intermission releases mouse',p.locator('.upgrade').first.is_visible());p.locator('.upgrade').first.click();wait(p,"__RIFT.game.wave===2&&!!document.pointerLockElement");stage(p);check('next wave recaptures mouse automatically',lock(p))
    check('native path no uncaught JS errors',not errors);p.close()
    # Explicitly simulate browser denial, using real mouse input at the edges.
    p=browser.new_page(viewport={'width':1000,'height':650});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html);wait(p,'__RIFT.frameCount>2');p.evaluate("()=>{document.getElementById('world').requestPointerLock=()=>Promise.reject(new DOMException('Denied by test','NotAllowedError'))}");p.locator('#start-btn').click();stage(p);wait(p,'__RIFT.active&&!document.pointerLockElement&&document.getElementById("look-hint").textContent.includes("края")');check('denied lock keeps game active with visible fallback hint',p.locator('#look-hint').is_visible());p.mouse.move(500,320);p.mouse.move(998,320);p.wait_for_timeout(180);before=yaw(p);p.wait_for_timeout(3000);delta=yaw(p)-before;check('real cursor held at right edge continues rotating past 360 degrees',delta < -math.tau)
    p.mouse.move(500,320);p.wait_for_timeout(100);before=yaw(p);p.wait_for_timeout(300);check('center stops fallback edge rotation',abs(yaw(p)-before)<1e-8)
    p.mouse.move(1,320);p.wait_for_timeout(180);before=yaw(p);p.wait_for_timeout(3000);check('left edge continues rotation past 360 degrees',yaw(p)-before>math.tau)
    p.mouse.move(500,320);p.wait_for_timeout(100);p.keyboard.press('Escape');wait(p,'!__RIFT.active');check('fallback pauses normally',p.locator('[data-do=resume]').is_visible());check('denied path no uncaught JS errors',not errors);p.close()
    # Real touch events still allow unrestricted horizontal joystick rotation.
    p=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=1);p.set_content(html);wait(p,'__RIFT.frameCount>2');p.locator('#start-btn').tap();stage(p);check('touch never requests mouse lock',not lock(p) and p.locator('#aim-stick').is_visible());r=p.locator('#aim-stick').bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2;cdp=p.context.new_cdp_session(p)
    touch=lambda typ,pts:cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':a,'y':b,'id':i} for i,(a,b) in enumerate(pts)]})
    touch('touchStart',[(x,y)]);touch('touchMove',[(x+r['width']*.33,y)]);before=yaw(p);p.wait_for_timeout(2900);touch('touchEnd',[]);check('touch stick rotates more than 360 degrees',yaw(p)-before<-math.tau);p.close();browser.close()
(root/'qa'/'look-results.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'notes':'Native lock acquired in Chromium set_content; trusted mouse input and controlled relative-event stress tested. Denial path simulated via rejected browser API and real pointer events. Physical devices not tested.'},indent=2));print('TOTAL',len(checks),'PASS',flush=True)
