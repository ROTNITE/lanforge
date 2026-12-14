from pathlib import Path
from playwright.sync_api import sync_playwright
import os, shutil
os.chdir(Path(__file__).resolve().parents[1])
Path('QA').mkdir(exist_ok=True)
def snap(page,name):
    page.wait_for_timeout(400);page.screenshot(path=f'QA/{name}.png')
def state(page): return page.evaluate('window.__CR.snapshot()')
def clickmap(page,x,y):
    r=page.locator('#map').bounding_box();c=page.evaluate('window.__CR.camera()');t=48*c['zoom'];px=r['x']+r['width']/2+(x+.5-c['x'])*t;py=r['y']+r['height']/2+(y+.5-c['y'])*t
    page.mouse.click(px,py);page.wait_for_timeout(100);page.mouse.click(px,py)
def hexclick(page,x,y):
    r=page.locator('#battle').bounding_box();w,h=r['width'],r['height'];dx=min((w-42)/15.5,(h*.77)/(11*.77)*1.12);dy=min(h*.61/10,dx*.76);ox=(w-dx*15.5)/2+dx/2;oy=h*.29+(h*.64-dy*10)/2
    page.mouse.click(r['x']+ox+(x+(y%2)*.5)*dx,r['y']+oy+y*dy)
with sync_playwright() as p:
    exe=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser');kw={'headless':True,'args':['--no-sandbox']}
    if exe: kw['executable_path']=exe
    browser=p.chromium.launch(**kw);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(Path('play.html').read_text(),wait_until='load',timeout=30000)
    page.get_by_role('button',name='Новая игра',exact=True).wait_for(timeout=30000);snap(page,'menu');page.get_by_role('button',name='Новая игра',exact=True).click();snap(page,'scenario');page.locator('#start-game').click();page.wait_for_selector('#map');snap(page,'map')
    page.get_by_role('button',name='Настройки',exact=True).click();page.locator('[data-setting="reduce"]').check();page.locator('[data-setting="battleSpeed"]').select_option('12');page.locator('[data-setting="aiSpeed"]').select_option('6');page.get_by_role('button',name='Готово').click()
    page.get_by_role('button',name='В город').click();page.wait_for_selector('.town-screen');snap(page,'town');page.get_by_role('button',name='Постройки').click();page.get_by_role('button',name='Построить').first.click();page.wait_for_timeout(300);assert state(page)['towns'][0]['builtDay']==1;snap(page,'build')
    page.get_by_role('button',name='Найм',exact=True).first.click();page.get_by_role('button',name='Нанять',exact=True).first.click();page.get_by_role('dialog').get_by_role('button',name='Нанять',exact=True).click();page.wait_for_timeout(300);snap(page,'recruit');assert sum(u['n'] for u in state(page)['towns'][0]['garrison'])>8
    page.get_by_role('button',name='Карта',exact=True).click();page.get_by_role('button',name='Герой',exact=True).click();snap(page,'hero');page.get_by_role('button',name='Закрыть').click();page.get_by_role('button',name='Сохранить',exact=True).click();page.get_by_role('dialog').get_by_role('button',name='Сохранить',exact=True).first.click();page.wait_for_timeout(300)
    s=state(page);h=s['heroes'][0];guard=min([o for o in s['objects'] if o['kind']=='guard'],key=lambda o:(o['x']-h['x'])**2+(o['y']-h['y'])**2);clickmap(page,guard['x'],guard['y']);page.wait_for_selector('#battle',timeout=10000);snap(page,'battle');print('battle start',flush=True)
    page.locator('[data-action="spellbook"]').first.click();snap(page,'spellbook');page.locator('[data-action="spell-select"][data-id="arrow"]').click();u=next(u for u in state(page)['battle']['units'] if u['side']==1);hexclick(page,u['x'],u['y']);page.wait_for_timeout(500);assert state(page)['battle']['heroes'][0]['mana']<20
    page.locator('[data-action="auto"]').click();page.get_by_role('button',name='Продолжить',exact=True).wait_for(timeout=60000);snap(page,'result');assert state(page)['pendingResult']['winner']==0;page.get_by_role('button',name='Продолжить',exact=True).click();page.wait_for_timeout(500)
    if page.locator('[data-action="skill"]').count():page.locator('[data-action="skill"]').first.click();page.wait_for_timeout(200)
    print('battle victory',state(page)['heroes'][0]['xp'],flush=True)
    for w,h in [(800,600),(1280,720),(1920,1080),(2560,1440),(3840,2160),(3440,1440),(844,390),(390,844)]:
        page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(150);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,h);print('viewport',w,h,'OK',flush=True)
    page.set_viewport_size({'width':1366,'height':768});page.wait_for_timeout(250)
    page.locator('#end-turn').click();page.wait_for_function('window.__CR.snapshot().day===2 && window.__CR.snapshot().turn===0',timeout=60000);print('AI turns and day 2 OK',flush=True);snap(page,'day2')
    page.get_by_role('button',name='Меню',exact=True).click();page.get_by_role('button',name='В меню',exact=True).click();page.get_by_role('button',name='Загрузить игру',exact=True).click();page.locator('[data-action="load-slot"][data-id="1"]').click();page.wait_for_selector('#map');assert state(page)['day']==1;print('save slot reload OK',flush=True)
    page.get_by_role('button',name='Меню',exact=True).click();page.get_by_role('button',name='В меню',exact=True).click();page.get_by_role('button',name='Локальная игра',exact=True).click();page.locator('#start-game').click();page.wait_for_selector('#map');page.locator('#end-turn').click();page.wait_for_timeout(500);assert state(page)['turn']==1 and state(page)['mode']=='hotseat';snap(page,'hotseat');print('Hot Seat handoff OK',flush=True)
    assert not errors,errors
    print('E2E PASS: menu, scenario, map, town build, recruit, hero, save, spell, battle victory, AI turns, viewports; JS errors: 0',flush=True);browser.close()
