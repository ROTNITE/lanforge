# Rebuild adapted games from checked-in original source, not a rewrite of their mechanics.
from pathlib import Path
R=Path(__file__).resolve().parents[1]; S=R/'src'; P=R/'public'/'games'
def replace(s,a,b):
 if a not in s: raise RuntimeError('missing anchor: '+a[:120])
 return s.replace(a,b,1)
def inject_bridge(s): return replace(s,'</head>','<script src="/bridge.js"></script></head>')
def make(root,files,app,render=None):
 p=S/root/'src'; h=(p/'index.html').read_text();
 for key,file in files:
  value=(p/file).read_text() if key!='APP' else app
  if key=='RENDER' and render is not None:value=render
  h=replace(h,'/*__'+key+'__*/',value)
 return inject_bridge(h)
# RIFT: local engine unchanged, network client gets host snapshots and sends inputs.
a=(S/'rift-arena/src/app.js').read_text();r=(S/'rift-arena/src/render.js').read_text()
a=replace(a,'function fps(){','const lan=window.LAN?.active;\nfunction fps(){')
a=replace(a,"function start(){if(game.mode", "function start(){if(lan){sound.init();if(netJoined){paused=false;hideOverlay();setMode();requestMouseLock()}return}if(game.mode")
a=replace(a,"function active(){return game.mode==='playing'&&!paused&&!modalKind}","function active(){return game.mode==='playing'&&!paused&&!modalKind&&(!lan||netJoined&&!netWaiting&&game.p.health>0)}")
a=replace(a,"let active=game.mode==='playing'&&!paused&&!modalKind;","let active=game.mode==='playing'&&!paused&&!modalKind&&(!lan||netJoined&&!netWaiting&&game.p.health>0);")
a=replace(a,"function saveRecord(){if(finished", "function saveRecord(){if(lan)return;if(finished")
a=replace(a,"function menuPreview(){clearTimeout", "function menuPreview(){if(lan&&netJoined){LAN.exit();return}clearTimeout")
a=replace(a,"case'restart':start();break;","case'restart':if(lan)LAN.exit();else start();break;")
a=replace(a,"if(b.dataset.buy){if(game.buy", "if(lan&&b.dataset.buy){if(!LAN.leader){toast('Покупает лидер комнаты');return}LAN.send('buy',{id:b.dataset.buy}).then(()=>{netChoice='';}).catch(netError);return}if(lan&&b.dataset.upgrade){if(!LAN.leader){toast('Улучшение выбирает лидер комнаты');return}LAN.send('choose',{id:b.dataset.upgrade}).catch(netError);return}if(b.dataset.buy){if(game.buy")
a=replace(a,"game.switchWeapon(+b.dataset.weapon);processEvents();updateHUD()", "if(lan)action.weapon=+b.dataset.weapon;else{game.switchWeapon(+b.dataset.weapon);processEvents();updateHUD()}")
a=replace(a,"if(a){[game.p.dx,game.p.dz]=norm(a[0]-game.p.x,a[1]-game.p.z);game.fire();processEvents()}return}","if(a){if(lan){pointer.x=e.clientX;pointer.y=e.clientY;pointer.valid=true;pointer.down=true;}else{[game.p.dx,game.p.dz]=norm(a[0]-game.p.x,a[1]-game.p.z);game.fire();processEvents()}}return}")
a=replace(a,"function processEvents(){let events=game.drain();", "function processEvents(){let events=game.drain();if(lan)events=events.filter(e=>!e.playerId||e.type!=='damage'||e.playerId===LAN.context?.id);")
# shared render path plus remote allies
r=replace(r,"let entities=fp?g.enemies:[p,...g.enemies];for(let a of entities)","let allies=Object.values(g.players||{}).filter(q=>q.id!==p.id&&q.connected!==false&&q.health>0);let entities=fp?[...allies,...g.enemies]:[p,...allies,...g.enemies];for(let a of entities)")
r=replace(r,"body(actors,a,a===p)","body(actors,a,a===p||allies.includes(a))")
a=replace(a,"for(let e of game.enemies){let [x,y]=point(e.x,e.z);", "for(let q of Object.values(game.players||{})){if(q===game.p||q.connected===false||q.health<=0)continue;let [x,y]=point(q.x,q.z);c.fillStyle='#78d9b2';c.beginPath();c.arc(x,y,3.8,0,E.TAU);c.fill()}for(let e of game.enemies){let [x,y]=point(e.x,e.z);")
a=replace(a,"if(active()){acc=Math.min(.14,acc+dt);", "if(lan&&netJoined){netInput(now,dt);renderer.tick(dt);}else if(active()){acc=Math.min(.14,acc+dt);")
# ensure input throttle and no local mutation, pause doesn't pause server
adapter=(S/'rift-lan-client.js').read_text()
a=replace(a,'applyOptions();menuPreview();requestAnimationFrame(loop);',adapter+'\napplyOptions();menuPreview();requestAnimationFrame(loop);')
# Preserve local camera shake for own shots only.
r=replace(r,"events(events){for(let e of events){switch(e.type)","events(events){for(let e of events){let oldShake=this.shake,oldFlash=this.flash;switch(e.type)")
r=replace(r,"case'damage':this.flash=.62;this.shake=.39;break;}}}","case'damage':this.flash=.62;this.shake=.39;break;}if(e.remote){this.shake=oldShake;this.flash=oldFlash;}}}")
(P/'rift.html').write_text(make('rift-arena',[('CSS','style.css'),('ENGINE','engine.js'),('RENDER','render.js'),('AUDIO','audio.js'),('APP','app.js')],a,r).replace('</head>','<script>'+ (S/'rift-net.js').read_text() + '</script></head>',1))
# Cubic: shared deterministic scramble and validated moves. Race board stays authoritative on host.
a=(S/'cubic-lab/src/app.js').read_text();a=replace(a,'const currentElapsed=',"const lan=window.LAN?.active;let raceStart=0,raceReady=false,raceFinished=false,racePending=false,netMoveCount=0;\nconst canRace=()=>!lan||raceReady&&raceStart&&LAN.now()>=raceStart&&!raceFinished&&!racePending;\nconst currentElapsed=")
a=replace(a,'function manual(m){if(batch',"function manual(m){if(!canRace()){showToast('Гонка ещё не началась или завершена');return}if(batch")
a=replace(a,'function beginShuffle(){if(active',"function beginShuffle(){if(lan){showToast('Общее перемешивание задаёт хост');return}if(active")
a=replace(a,'function undoMove(){if(active',"function undoMove(){if(!canRace())return;if(active")
a=replace(a,'function redoMove(){if(active',"function redoMove(){if(!canRace())return;if(active")
a=replace(a,"function autoSolve(){if(batch", "function autoSolve(){if(lan){showToast('Автосборка отключена в LAN-гонке');return}if(batch")
a=replace(a,"function commit(e){cube.apply(e.m);", "function commit(e){cube.apply(e.m);if(lan&&e.source!=='shuffle'){racePending=true;LAN.send('move',{move:e.m}).then(()=>netMoveCount++).catch(err=>{raceFinished=true;showToast('Синхронизация потеряна: '+err.message+' · начни новую гонку')}).finally(()=>racePending=false);}")
a=replace(a,"if(!active&&queue.length)beginAction(now)","if(!active&&queue.length&&!racePending)beginAction(now)")
a=replace(a,"()=>{resetState();showToast('Куб возвращён", "()=>{if(lan){showToast('Сброс отключён в LAN-гонке');return}resetState();showToast('Куб возвращён")
a=replace(a,"function openModal(page){if(page==='game')", "function openModal(page){if(lan&&page==='hint'){showToast('Подсказки отключены в LAN-гонке');return}if(page==='game')")
a=replace(a,"function solveCelebration(){if(finished)","function solveCelebration(){if(lan)raceFinished=true;if(finished)")
a=replace(a,"const currentElapsed=()=>elapsed+(running?performance.now()-startTime:0);", "const currentElapsed=()=>lan&&raceStart&&!finished?Math.max(0,LAN.now()-raceStart):elapsed+(running?performance.now()-startTime:0);")
# keep actual user clock in host time; reconnect via verified move history
adapter='''
if(lan){const board=document.createElement('div');board.id='lan-race-board';board.style.cssText='position:fixed;z-index:12;top:82px;right:14px;max-width:min(215px,44vw);background:#111821e6;color:#e8f4fa;border:1px solid #ffffff24;border-radius:13px;padding:10px;font:11px/1.6 system-ui;pointer-events:none';document.body.append(board);LAN.on('state',d=>{if(!d?.sequence)return;let own=d.rows.find(r=>r.id===LAN.context.id);if(!raceReady){resetState();scrambleList=d.sequence.slice();for(const m of scrambleList){cube.apply(m);trail.push(m)}for(const m of d.history||[]){cube.apply(m);trail.push(m);actions.push(m);}sessionScrambled=true;raceReady=true;renderer.dirty=true;updateUI();}raceStart=d.start||0;if(own?.finish!=null){raceFinished=true;finished=true;running=false;elapsed=own.finish;}board.replaceChildren();let title=document.createElement('b');title.textContent=!raceStart?'LAN · ждём игроков':LAN.now()<raceStart?'LAN · старт через '+Math.ceil((raceStart-LAN.now())/1000)+' с':'LAN · гонка';board.append(title);for(const q of [...d.rows].sort((a,b)=>(a.finish??Infinity)-(b.finish??Infinity)||b.progress-a.progress)){let e=document.createElement('div');e.textContent=q.name+' · '+q.progress+'/54 · '+q.moves+' ход.'+(q.finish!=null?' · '+formatTime(q.finish):'');board.append(e);}for(const id of ['resetBtn','shuffleBtn','solveBtn','hintBtn']){$(id).disabled=true;$(id).style.opacity='.35';}});LAN.ready(()=>{for(const id of ['resetBtn','shuffleBtn','solveBtn','hintBtn'])$(id).hidden=true;board.textContent='LAN · подключение';});}
'''
a=replace(a,'// Read-only diagnostics',adapter+'\n// Read-only diagnostics')
(P/'cubic.html').write_text(make('cubic-lab',[('CSS','style.css'),('ENGINE','engine.js'),('APP','app.js')],a))
# Event Horizon: host owns timeline, viewers see matching position with own camera and audio.
h=(S/'horizon-original.html').read_text();h=inject_bridge(h)
h=replace(h,"function begin(){if(!ready)return;navigate('journey');", "function begin(){if(!ready)return;if(window.LAN?.active&&!LAN.leader){toast('Путешествие запускает лидер комнаты');return}navigate('journey');")
# only sync when real change or periodic pulse; suppress controls for non-host in journey
h=replace(h,"function togglePause(){if(mode", "function togglePause(){if(window.LAN?.active&&!LAN.leader)return;if(mode")
h=replace(h,"function seek(t){clock.seek(t);", "function seek(t){if(window.LAN?.active&&!LAN.leader&&!window.__lanClockApply)return;clock.seek(t);")
# Keep last authoritative timestamp; set internal clock without rerender on each sample.
h=replace(h,"\ninit();\n", '''
if(window.LAN?.active){let previous=null,remote=null,wasJourney=false;const apply=()=>{if(!ready||!remote||LAN.leader)return;let t=Math.max(0,Math.min(90,remote.time+(remote.playing?(LAN.now()-remote.stamp)/1000:0)));if(mode!=='journey')navigate('journey',{start:false});window.__lanClockApply=true;if(Math.abs(clock.t-t)>.28||clock.playing!==remote.playing){seek(t);remote.playing&&t<90?clock.resume():clock.pause();}window.__lanClockApply=false;};LAN.on('state',s=>{remote=s;apply();});LAN.ready(()=>{if(!LAN.leader)document.body.classList.add('lan-viewer');});let pending=false;setInterval(()=>{if(!ready)return;if(LAN.leader){let playing=mode==='journey'&&clock.playing,time=mode==='journey'?clock.t:0;let k=String(playing)+'/'+Math.round(time*2);if(k!==previous&&!pending){previous=k;pending=true;LAN.send('clock',{time,playing}).catch(()=>{}).finally(()=>pending=false);}}else apply();},250);const st=document.createElement('style');st.textContent='.lan-viewer #seek,.lan-viewer #playPause,.lan-viewer #begin{pointer-events:none;opacity:.55}';document.head.append(st);}
init();
''')
(P/'horizon.html').write_text(h)
# Codex Glass: synchronize shared effort and studio material. Local page & simulated agent remain personal.
h=(S/'codex-original.html').read_text();h=inject_bridge(h)
h=replace(h,"function setEffort(n){level=", "function setEffort(n){if(window.LAN?.active&&!window.__lanMaterialApplying){if(!LAN.leader){notify('Настройка у ведущего');return}LAN.send('effort',{value:n}).catch(()=>{});}level=")
h=replace(h,"function saveMaterial(patch){material=", "function saveMaterial(patch){if(window.LAN?.active&&!window.__lanMaterialApplying){if(!LAN.leader){notify('Материал меняет ведущий');return}LAN.send('material',patch).catch(()=>{});}material=")
h=replace(h,'chrome();render();\n','''chrome();render();
if(window.LAN?.active){LAN.on('state',s=>{window.__lanMaterialApplying=true;try{if(Number.isFinite(s.effort))setEffort(s.effort);if(s.material)saveMaterial(s.material);}finally{window.__lanMaterialApplying=false;}});LAN.ready(()=>{notify(LAN.leader?'LAN · вы ведущий студии':'LAN · совместная студия');});}
''')
(P/'codex.html').write_text(h)
