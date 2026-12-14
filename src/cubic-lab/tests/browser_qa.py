"""Optional QA: python -m pip install playwright; chromium executable via CHROMIUM env.
This sandbox blocks navigation, so Chromium loads the compiled HTML via set_content.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os, json, time
root=Path(__file__).resolve().parents[1]
html=(root/'dist/index.html').read_text()
output=Path(os.environ.get('CUBIC_QA_OUTPUT',str(root/'qa')));output.mkdir(exist_ok=True,parents=True)
report=[]
def check(name,condition):
    assert condition,name
    report.append(name);print('PASS',name,flush=True)
def state(page):return page.evaluate('CubicDiagnostics.state()')
def idle(page):page.wait_for_function('!CubicDiagnostics.state().active && !CubicDiagnostics.state().queued && !CubicDiagnostics.state().batch',timeout=15000)
def snap(page,name):page.screenshot(path=str(output/f'cubic-{name}-preview.png'),full_page=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(html);page.wait_for_function('CubicDiagnostics.state().pickables.length>0');snap(page,'desktop')
    initial=state(page)['snapshot'];check('initial state solved',state(page)['solved']);check('27 visible stickers',len(state(page)['pickables'])==27)
    page.keyboard.press('r');idle(page);s=state(page);check('keyboard R rotates layer and starts timer',s['moves']==['R'] and s['running'] and s['snapshot']!=initial)
    page.keyboard.press('Shift+r');idle(page);check('Shift+R inverse returns to solved and stops timer',state(page)['solved'] and not state(page)['running'])
    page.locator('#undoBtn').click();idle(page);check('undo after solved reopens state',not state(page)['solved'] and state(page)['redo']==["R'"])
    page.locator('#redoBtn').click();idle(page);check('redo restores solved',state(page)['solved'])
    page.locator('#resetBtn').click();check('reset returns exact state',state(page)['snapshot']==initial and state(page)['moves']==[])
    # Pointer drag on front top-center sticker, horizontal projected motion.
    rect=page.locator('canvas').bounding_box();pick=next(x for x in state(page)['pickables'] if x['pos']==[0,1,1] and x['normal']==[0,0,1]);x,y=pick['center'];x+=rect['x'];y+=rect['y'];page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+55,y+9,steps=6);page.mouse.up();idle(page);check('drag sticker turns real layer',len(state(page)['moves'])==1 and not state(page)['solved'])
    page.locator('#undoBtn').click();idle(page);check('undo final manual move stops timer and clears state',state(page)['solved'] and not state(page)['running'] and state(page)['elapsed']==0)
    page.locator('#orbitMode').click();before=state(page)['view']['yaw'];page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2);page.mouse.down();page.mouse.move(rect['x']+rect['width']/2+100,rect['y']+rect['height']/2+25,steps=8);page.mouse.up();page.wait_for_timeout(450);check('orbit mode moves camera only',abs(state(page)['view']['yaw']-before)>.4 and state(page)['solved'])
    before=state(page)['view']['distance'];page.mouse.wheel(0,-150);page.wait_for_timeout(400);check('mouse wheel zooms',state(page)['view']['distance']<before)
    page.locator('#viewReset').click();page.wait_for_timeout(500);check('camera reset',abs(state(page)['view']['distance']-8.6)<.02)
    page.keyboard.press('ArrowLeft');page.wait_for_timeout(400);check('arrow keyboard changes camera',abs(state(page)['view']['yaw']-.59)>.1)
    page.locator('#viewReset').click();page.locator('#turnMode').click();page.locator('#sliceToggle').click();page.locator('[data-move=M]').click();idle(page);check('middle layer M',state(page)['moves']==['M'] and not state(page)['solved']);page.locator('#resetBtn').click();page.locator('#sliceToggle').click()
    page.locator('[data-open=settings]').click();page.locator('[data-palette=porcelain]').click();check('palette changes actual renderer setting',state(page)['settings']['palette']=='porcelain');page.locator('[data-quality=eco]').click();check('quality changes actual renderer setting',state(page)['settings']['quality']=='eco');page.locator('#speedRange').fill('80');check('animation speed setting',state(page)['settings']['speed']==80);snap(page,'settings');page.locator('[data-palette=classic]').click();page.locator('[data-quality=auto]').click();page.locator('#closeModal').click()
    page.locator('#shuffleBtn').click();idle(page);s=state(page);check('22-move scramble, no premature timer',len(s['scramble'])==22 and not s['solved'] and not s['running'] and not s['moves']);snap(page,'scrambled')
    page.locator('#hintBtn').click();check('hint opens with actual inverse move',page.locator('.hint-move').inner_text() in [x+y for x in 'RLUDFBMES' for y in ['',"'",'2']]);page.locator('#hintApply').click();idle(page);check('hint executes move',len(state(page)['moves'])==1);page.locator('#solveBtn').click();idle(page);check('auto return restores cube',state(page)['solved'] and not state(page)['running']);check('assisted solution not counted as record',state(page)['records']==0);page.locator('#dismissSolve').click()
    # An unassisted solution using the inverse of the visible scramble sequence.
    page.locator('[data-open=settings]').click();page.locator('#motionSetting').check();page.locator('#closeModal').click();page.locator('#shuffleBtn').click();idle(page);moves=state(page)['scramble'];inv=lambda m: m if m.endswith('2') else m[0] if m.endswith("'") else m+"'"
    for m in reversed(moves):
        n=inv(m)
        for _ in range(2 if n.endswith('2') else 1):
            page.keyboard.press(('Shift+' if n.endswith("'") else '')+n[0].lower());idle(page)
    check('unassisted solution counts as personal record',state(page)['solved'] and state(page)['records']==1);page.locator('#dismissSolve').click();page.locator('.record-metric').click();check('records modal displays completed result',page.locator('.record-row').count()==1);page.locator('#closeModal').click();check('no uncaught desktop exceptions',not errors)
    page.close()
    for name,w,h,dpr in [('mobile',390,844,2),('mobile-large',430,932,2),('landscape',844,390,1),('desktop-large',1920,1080,1)]:
        mobile=name!='desktop-large';page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=mobile,is_mobile=mobile);errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(html);page.wait_for_function('CubicDiagnostics.state().pickables.length>0');dims=page.evaluate('({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,vw:innerWidth,vh:innerHeight})');check(name+' no horizontal overflow',dims['w']==dims['vw']);check(name+' main actions within viewport',page.locator('#shuffleBtn').bounding_box()['y']+page.locator('#shuffleBtn').bounding_box()['height']<=h+1);snap(page,name)
        if name=='mobile':
            page.touchscreen.tap(*[page.locator('[data-move=R]').bounding_box()[k]+page.locator('[data-move=R]').bounding_box()[size]/2 for k,size in [('x','width'),('y','height')]]);idle(page);check('mobile touch button',state(page)['moves']==['R']);page.locator('#resetBtn').click()
            rect=page.locator('canvas').bounding_box();pick=next(x for x in state(page)['pickables'] if x['pos']==[0,1,1] and x['normal']==[0,0,1]);x,y=pick['center'];x+=rect['x'];y+=rect['y'];cdp=page.context.new_cdp_session(page)
            touch=lambda typ,pts:cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':a,'y':b,'id':i} for i,(a,b) in enumerate(pts)]})
            touch('touchStart',[(x,y)]);touch('touchMove',[(x+55,y+8)]);touch('touchEnd',[]);idle(page);check('mobile touch swipe turns layer',len(state(page)['moves'])==1)
            before=state(page)['view']['distance'];cx,cy=rect['x']+rect['width']/2,rect['y']+rect['height']/2;touch('touchStart',[(cx-25,cy),(cx+25,cy)]);touch('touchMove',[(cx-60,cy),(cx+60,cy)]);touch('touchEnd',[]);page.wait_for_timeout(450);check('mobile two-finger pinch zoom',state(page)['view']['distance']<before)
            page.locator('.mobile-history').click();check('mobile history and net accessible',page.locator('.modal-net .net-face').count()==6);page.locator('#closeModal').click();page.locator('.record-metric').click();check('mobile records accessible',page.locator('.records-summary').count()==1);page.locator('#closeModal').click()
        check(name+' no uncaught exceptions',not errors);page.close()
    browser.close()
(output/'browser-results.json').write_text(json.dumps({'passed':len(report),'checks':report},ensure_ascii=False,indent=2));print('TOTAL',len(report),'PASS')
