"""Optional QA. Run after npm run build with Python Playwright/Chromium installed.
Sandbox blocks browser navigation, so use set_content; test diagnostics are only exposed via ?qa=1 in normal builds.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os, math, time
root=Path(__file__).resolve().parents[1]
html=(root/'dist/index.html').read_text().replace("new URLSearchParams(location.search).has('qa')","true")
output=root/'qa';output.mkdir(exist_ok=True)
passed=[];metrics=[]
def check(name,condition):
    assert condition,name
    passed.append(name);print('PASS',name,flush=True)
def state(page):
    return page.evaluate('''()=>{let {game:g,renderer:r,opts,sound}=__RIFT;return {mode:g.mode,wave:g.wave,remaining:g.remaining,p:{...g.p},kills:g.kills,score:g.score,elapsed:g.elapsed,enemies:g.enemies.length,shots:g.totalShots,hits:g.hits,stains:r.stains.length,particles:r.particles.length,fps:r.fps,scale:r.scale,quality:r.quality,opts:{...opts},active:__RIFT.active,backend:r.gpu?'WebGL2':'Canvas 3D',audio:!!sound.ctx,frames:__RIFT.frameCount}}''')
def wait(page,expression,timeout=10000):page.wait_for_function(expression,timeout=timeout)
def snap(page,name):page.screenshot(path=str(output/(name+'.png')),timeout=18000)
def center(page,selector):
    r=page.locator(selector).bounding_box();return r['x']+r['width']/2,r['y']+r['height']/2
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1);errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(html);wait(page,'window.__RIFT?.frameCount>5');check('menu and real scene loaded',state(page)['mode']=='menu' and state(page)['frames']>5);snap(page,'rift-menu-preview')
    page.locator('#help-btn').click();check('help accessible and explains controls',page.locator('.help-row').count()==13);page.locator('#close-modal').click();page.evaluate("__RIFT.opts.view='third'");page.locator('#start-btn').click();wait(page,'__RIFT.game.elapsed>.5');check('start initializes fresh wave',state(page)['wave']==1 and state(page)['mode']=='playing');check('audio context initialized on gesture',state(page)['audio']);
    # Real input events, not direct movement calls.
    start=state(page)['p'];page.keyboard.down('KeyD');page.wait_for_timeout(550);page.keyboard.up('KeyD');end=state(page)['p'];check('WASD moves in world space',math.hypot(end['x']-start['x'],end['z']-start['z'])>.6)
    page.keyboard.press('Digit2');wait(page,'__RIFT.game.p.weapon===1');check('keyboard selects shotgun',state(page)['p']['weapon']==1)
    page.locator('[data-weapon="2"]').click();check('weapon slot selects railgun',state(page)['p']['weapon']==2)
    # Set a deterministic target scene through diagnostic access, then fire by real mouse click.
    page.evaluate('''()=>{let g=__RIFT.game;g.spawnQueue=[];g.enemies=[];g.remaining=5;g.p.x=0;g.p.z=0;g.p.cool=0;g.p.reload=0;g.p.ammo[2]=5;let e=g.spawn('runner',0,-4);e.attack=999;e.speed=0;__RIFT.processEvents()}''');page.wait_for_timeout(450)
    point=page.evaluate('''()=>{let r=__RIFT.renderer,e=__RIFT.game.enemies[0],p=r.camera.project([e.x,.9,e.z]),box=r.canvas.getBoundingClientRect();return [p[0]*box.width/r.w,p[1]*box.height/r.h]}''');page.mouse.move(*point);page.mouse.down();page.wait_for_timeout(150);page.mouse.up();wait(page,'__RIFT.game.kills>=1');s=state(page);check('mouse aiming and real rail shot kills target',s['hits']>=1 and s['p']['ammo'][2]==4);check('kill generates blood/fragment effects',s['particles']>0 or s['stains']>0)
    page.keyboard.press('KeyR');wait(page,'__RIFT.game.p.reload>0');check('manual reload triggered',state(page)['p']['reload']>0);wait(page,'__RIFT.game.p.reload===0',10000);check('reload restores magazine',state(page)['p']['ammo'][2]==5)
    page.keyboard.press('Space');wait(page,'__RIFT.game.p.dashCool>0');check('dash activates',state(page)['p']['dashCool']>0)
    page.keyboard.press('KeyQ');wait(page,'__RIFT.game.p.pulseCool>0');check('pulse activates',state(page)['p']['pulseCool']>0)
    page.keyboard.press('KeyF');wait(page,'__RIFT.game.p.meleeCool>0');check('melee activates',state(page)['p']['meleeCool']>0)
    page.keyboard.press('Escape');wait(page,"!__RIFT.active");s=state(page);page.wait_for_timeout(300);check('pause freezes simulation time',state(page)['elapsed']==s['elapsed']);
    page.locator('[data-do=settings]').click();page.locator('[data-quality=low]').click();wait(page,"__RIFT.renderer.quality==='low'");check('quality changes renderer',state(page)['quality']=='low');page.locator('#volume-range').fill('32');check('sound slider changes actual setting',abs(state(page)['opts']['volume']-.32)<.001);page.locator('#zoom-range').fill('103');check('zoom slider changes camera target',abs(state(page)['opts']['zoom']-1.03)<.001);snap(page,'rift-settings-preview');page.locator('[data-quality=auto]').click();page.locator('#zoom-range').fill('83');page.locator('[data-do=resume]').click();check('resume unpauses',state(page)['active'])
    before=state(page)['opts']['zoom'];page.mouse.move(700,450);page.mouse.wheel(0,-100);page.wait_for_timeout(200);check('mouse wheel changes camera zoom',state(page)['opts']['zoom']<before)
    # Stage a dense combat frame with the same renderer and actual ability logic.
    page.evaluate('''()=>{let {game:g,renderer:r}=__RIFT;g.spawnQueue=[];g.enemies=[];g.bullets=[];g.wave=5;g.remaining=15;g.p.x=0;g.p.z=0;g.p.dx=0;g.p.dz=-1;g.p.weapon=2;g.p.pulseCool=0;g.p.cool=0;g.p.reload=0;for(let [t,x,z] of [['boss',-2,-7.5],['brute',5,-3],['stalker',-5,1],['runner',3,5],['spitter',-6,-4],['runner',6,4],['stalker',2,-3],['runner',-3,3],['runner',-5,-1]]){let e=g.spawn(t,x,z);e.dx=-x/Math.hypot(x,z);e.dz=-z/Math.hypot(x,z);e.speed=0;e.attack=999;}g.pulse();__RIFT.processEvents();g.p.weapon=2;g.p.cool=0;g.fire();__RIFT.processEvents();}''');page.wait_for_timeout(180);snap(page,'rift-combat-preview');check('boss and combat effects rendered',state(page)['particles']>0 and state(page)['kills']>=2);metrics.append({'viewport':'1440x900','backend':state(page)['backend'],'estimatedFPS':round(state(page)['fps'],1),'scenario':'staged boss combat'})
    # Actual clear condition + upgrade UI.
    page.evaluate('''()=>{let g=__RIFT.game;g.enemies=[];g.spawnQueue=[];g.remaining=0;}''');wait(page,"__RIFT.game.mode==='upgrade'");check('wave clear opens upgrade selection',page.locator('.upgrade').count()==3);snap(page,'rift-upgrades-preview');page.locator('.upgrade').first.click();wait(page,'__RIFT.game.wave===6');check('selecting upgrade advances next wave',state(page)['mode']=='playing' and state(page)['wave']==6)
    page.evaluate('''()=>{let g=__RIFT.game;g.p.inv=0;g.p.shield=0;g.hurt(9999);__RIFT.processEvents()}''');wait(page,"__RIFT.game.mode==='dead'");check('death opens result screen',page.locator('[data-do=restart]').is_visible());snap(page,'rift-results-preview');page.locator('[data-do=restart]').click();check('restart resets run',state(page)['wave']==1 and state(page)['kills']==0);check('desktop no uncaught JS errors',not errors);page.close()
    for name,w,h,dpr,mobile in [('mobile',390,844,2,True),('mobile-large',430,932,2,True),('landscape',844,390,1,True),('desktop-large',1920,1080,1,False)]:
        page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=mobile,is_mobile=mobile);errs=[];page.on('pageerror',lambda e: errs.append(str(e)));page.set_content(html);wait(page,'window.__RIFT?.frameCount>5');dims=page.evaluate('({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,vw:innerWidth,vh:innerHeight})');check(name+' fits viewport',dims['w']==dims['vw'] and dims['h']==dims['vh']);b=page.locator('#start-btn').bounding_box();check(name+' start accessible',b['y']>=0 and b['y']+b['height']<=h+1);page.evaluate("__RIFT.opts.view='third'");page.locator('#start-btn').click();wait(page,'__RIFT.game.elapsed>1');
        if mobile:check(name+' touch controls displayed',page.locator('#move-stick').is_visible() and page.locator('#aim-stick').is_visible())
        for selector in ['.vitals','.weapon-dock','.wave','.radar']:
            b=page.locator(selector).bounding_box();check(name+' '+selector+' within screen',b['x']>=-1 and b['y']>=-1 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1)
        if name=='mobile':
            cdp=page.context.new_cdp_session(page)
            touch=lambda typ,pts:cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
            before=state(page)['p'];x,y=center(page,'#move-stick');touch('touchStart',[(x,y)]);touch('touchMove',[(x+32,y-15)]);page.wait_for_timeout(550);touch('touchEnd',[]);after=state(page)['p'];check('mobile actual touch drag moves character',math.hypot(after['x']-before['x'],after['z']-before['z'])>.7)
            a=state(page)['shots'];x,y=center(page,'#aim-stick');touch('touchStart',[(x,y)]);page.wait_for_timeout(430);touch('touchEnd',[]);check('mobile right stick fires weapon',state(page)['shots']>a)
            page.touchscreen.tap(*center(page,'#touch-dash'));wait(page,'__RIFT.game.p.dashCool>0');check('mobile dash touch button',state(page)['p']['dashCool']>0)
            page.touchscreen.tap(*center(page,'#touch-pulse'));wait(page,'__RIFT.game.p.pulseCool>0');check('mobile pulse touch button',state(page)['p']['pulseCool']>0)
        if name in ['mobile','landscape']:
            page.evaluate('''()=>{let g=__RIFT.game;g.spawnQueue=[];g.enemies=[];g.remaining=7;g.p.x=0;g.p.z=0;for(let [t,x,z] of [['stalker',-2,-3],['runner',3,3],['brute',4,-4],['spitter',-4,2]]){let e=g.spawn(t,x,z);e.attack=999;e.speed=0;}__RIFT.processEvents();}''');page.wait_for_timeout(300);snap(page,'rift-'+name+'-preview')
        metrics.append({'viewport':f'{w}x{h}','backend':state(page)['backend'],'estimatedFPS':round(state(page)['fps'],1),'scenario':'sampled gameplay'});check(name+' no uncaught JS errors',not errs);page.close()
    browser.close()
(output/'browser-results.json').write_text(json.dumps({'passed':len(passed),'checks':passed,'metrics':metrics,'notes':'Canvas perspective fallback; WebGL browser context unavailable; staged QA scenes use test hooks, real input controls tested.'},ensure_ascii=False,indent=2));print('TOTAL',len(passed),'PASS',json.dumps(metrics,ensure_ascii=False),flush=True)
