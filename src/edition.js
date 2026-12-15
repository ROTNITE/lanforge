'use strict';
// Genre-specific presentation for the built-in games; no changes to imported HTML.
const paths=Object.freeze({'index.html':'launcher','games/rift.html':'rift','games/cubic.html':'cubic','games/strata.html':'strata','games/heroes/index.html':'heroes','games/heroes/play.html':'heroes','games/horizon.html':'horizon','games/codex.html':'codex'});
function installOperations(E){
 const routes=Object.freeze({standard:{name:'Patrol',desc:'Обычная волна',icon:'shield',reward:0},salvage:{name:'Salvage',desc:'Собрать 3 контейнера (+35 CR каждый) до конца волны',icon:'ammo',reward:90},rush:{name:'Breach',desc:'Три дополнительных бойца. Зачистить сектор до истечения времени',icon:'bolt',reward:130},siege:{name:'Hazard',desc:'Две зоны перегрузки. Уложиться в лимит урона',icon:'pulse',reward:150},uplink:{name:'Uplink',desc:'Удерживать маяк 10 секунд во время боя',icon:'crosshair',reward:110}});
 const proto=E.Arena.prototype;if(proto.operationEdition)return routes;Object.defineProperty(proto,'operationEdition',{value:true});
 const reset=proto.reset,begin=proto.beginWave,choose=proto.choose,step=proto.step,team=proto.teamChoose;
 const modules=[{id:'scavenger',name:'SCAVENGER',desc:'Пополнение командного запаса',value:'+2 гранаты / +1 турель',icon:'ammo'},{id:'phase',name:'PHASE WALK',desc:'Быстрее перемещайся и уклоняйся',value:'+6% SPEED / −18% DASH CD',icon:'move'},{id:'surge',name:'SURGE',desc:'Мощнее энергетический импульс',value:'+14% PULSE / −15% CD',icon:'pulse'},{id:'mechanic',name:'MECHANIC',desc:'Расширенный магазин и ускоренная перезарядка',value:'+10% MAG / −20% RELOAD',icon:'reload'}];
 E.UPGRADES.push(...modules.filter(m=>!E.UPGRADES.some(x=>x.id===m.id)));
 const parse=v=>{if(typeof v!=='string')return null;const p=v.split(':');return p.length<=2&&p[0]&&Object.hasOwn(routes,p[1]||'standard')?{id:p[0],route:p[1]||'standard'}:null};
 proto.reset=function(){const result=reset.call(this);this.operation=null;this.lastOperation=null;this.pendingRoute='standard';return result;};
 proto.beginWave=function(){
  this.pickups=this.pickups.filter(p=>!p.opCache);const result=begin.call(this),id=this.pendingRoute||'standard';this.pendingRoute='standard';this.lastOperation=null;
  if(id==='standard'){this.operation=null;return result;}
  const o=this.operation={id,wave:this.wave,reward:routes[id].reward,start:this.elapsed,damage:this.damageTaken,progress:0,total:3,done:false,caches:[]};
  if(id==='salvage'){let angle=this.rand()*Math.PI*2;for(let i=0;i<3;i++){let a=angle+i*Math.PI*2/3,x=Math.cos(a)*10,z=Math.sin(a)*10;this.pickups.push({id:this.nextId++,x,z,type:'credit',life:9999,opCache:true});o.caches.push({x,z,collected:false});}}
  if(id==='rush'){this.spawnQueue.push('guardian','charger','brute');this.remaining+=3;this.waveTotal+=3;o.total=Math.max(30,Math.ceil(this.waveTotal*1.6));for(let e of this.events)if(e.type==='wave'&&e.wave===this.wave)e.total=this.waveTotal;}
  if(id==='siege'){o.total=Math.max(40,40+this.wave*4);let a=this.rand()*Math.PI*2;for(let i=0;i<2;i++)this.hazards.push({x:Math.cos(a+i*Math.PI)*11,z:Math.sin(a+i*Math.PI)*11,r:3.1,phase:i*2.5,active:false});}
  if(id==='uplink'){let a=this.rand()*Math.PI*2;o.total=10;o.beacon={x:Math.cos(a)*7,z:Math.sin(a)*7,r:2.6};}
  return result;
 };
 proto.choose=function(v){let p=parse(v);if(!p||this.mode!=='upgrade'||!this.choices.some(c=>c.id===p.id))return false;this.pendingRoute=p.route;switch(p.id){case'scavenger':this.grenades=Math.min(9,this.grenades+2);this.turretCharges=Math.min(5,this.turretCharges+1);break;case'phase':this.mods.speed*=1.06;this.mods.dash*=.82;break;case'surge':this.mods.pulse*=1.14;this.mods.capacitor*=.85;break;case'mechanic':this.mods.mag*=1.10;this.mods.reload*=.80;break;}return choose.call(this,p.id);};
 // The original teamChoose checks a raw module ID then calls choose(id). Pass the route only inside that call.
 if(team)proto.teamChoose=function(v){const p=parse(v);if(!p||this.mode!=='upgrade'||!this.choices.some(c=>c.id===p.id))return false;this.operationTeamRoute=p.route;try{return team.call(this,p.id);}finally{delete this.operationTeamRoute;}};
 const wrappedChoose=proto.choose;proto.choose=function(v){return wrappedChoose.call(this,this.operationTeamRoute?v+':'+this.operationTeamRoute:v);};
 proto.step=function(dt,input){
  const o=this.operation,was=this.mode,from=this.events.length,result=step.call(this,dt,input);if(was!=='playing'||!o||o.done)return result;
  if(o.id==='salvage'){for(let i=from;i<this.events.length;i++){const e=this.events[i];if(e.type!=='pickup'||e.kind!=='credit')continue;const c=o.caches.find(c=>!c.collected&&Math.hypot(c.x-e.x,c.z-e.z)<.001);if(c){c.collected=true;o.progress++;}}}
  else if(o.id==='uplink'){const b=o.beacon,players=this.players?Object.values(this.players):[this.p];if((this.enemies.length||this.spawnQueue.length)&&players.some(p=>p.health>0&&p.connected!==false&&Math.hypot(p.x-b.x,p.z-b.z)<=b.r))o.progress=Math.min(o.total,o.progress+Math.max(0,Math.min(dt,.05)));}
  else if(o.id==='rush')o.progress=Math.min(o.total,Math.max(0,this.elapsed-o.start));
  else o.progress=Math.max(0,this.damageTaken-o.damage);
  const clear=this.mode==='upgrade'||this.mode==='won'&&this.remaining===0;
  const success=o.id==='salvage'?o.progress===3:o.id==='uplink'?o.progress>=o.total-1e-8:o.id==='rush'?clear&&this.elapsed-o.start<=o.total:clear&&o.progress<=o.total;
  if(success||this.mode!=='playing'){o.done=true;this.lastOperation={id:o.id,success,reward:success?o.reward:0};if(success){this.credits+=o.reward;this.score+=o.reward*5;this.emit('operationReward',{id:o.id,reward:o.reward});}}
  return result;
 };return routes;
}
function riftUX(routes){
 // Runs inside the existing game closure, keeping the input, camera and LAN pipeline intact.
 let route='standard',selectedModule=null,committing=false,boardWave=-1,operationText='';
 const oldOpen=openModal,oldHUD=updateHUD,oldBanner=showBanner,oldHide=hideOverlay;
 const status=document.createElement('div');status.id='operation-status';status.className='operation-status';status.hidden=true;status.setAttribute('role','status');$('hud').append(status);
 const svgNS='http://www.w3.org/2000/svg',bank=document.querySelector('.symbols');
 const paths={grenade:'M9 4h6v4l2 2 2 5-2 5H7l-2-5 2-5 2-2zM12 4V2h5l2 2M8 13h8M8 17h8',turret:'M3 9h12l4 2h3v3h-7l-3 2H7l-4-3zM10 16v3m-6 2 6-2 7 2',gun1:'M2 9h25l5-3h14v4H29l-4 5H16l-3 7H7l4-7H2zM30 7v6',gun2:'M2 9h16l5-4h14l3 2h7v3H32l-7 6H14l-3 5H6l3-6H2zM20 5V2h15v3',gun3:'M2 9h15l4-5h19l5 4v5l-6 3H16l-3 6H6l4-6H2zM25 7h15m-14 3h12',gun4:'M2 8h13l6-4h12l9 4h5v5h-8l-7 5H15l-3 4H5l4-7H2zM25 6l-3 7h8l-3 4'};
 for(const [id,d] of Object.entries(paths)){let sym=document.createElementNS(svgNS,'symbol'),p=document.createElementNS(svgNS,'path');sym.id='op-'+id;sym.setAttribute('viewBox',id.startsWith('gun')?'0 0 48 24':'0 0 24 24');p.setAttribute('d',d);sym.append(p);bank.append(sym);}
 for(const [id,sym] of [['grenade-btn','grenade'],['deploy-btn','turret']])$(id).querySelector('use')?.setAttribute('href','#op-'+sym);
 for(let i=1;i<5;i++)document.querySelector('[data-weapon="'+i+'"] use')?.setAttribute('href','#op-gun'+i);
 const styleNames={standard:'01 / SAFE',salvage:'02 / RESOURCE',rush:'03 / ASSAULT',siege:'04 / DANGER',uplink:'05 / CONTROL'};
 const shopIcons={heal:'heart',grenade:'pulse',turret:'crosshair',repair:'shield',reroll:'reload'};
 function syncRoute(){const root=$('modal-content'),buttons=[...root.querySelectorAll('[data-upgrade]')];if(!buttons.some(b=>b.dataset.upgrade===selectedModule))selectedModule=null;for(let b of root.querySelectorAll('[data-route]'))b.setAttribute('aria-pressed',String(b.dataset.route===route));for(let b of buttons){let chosen=b.dataset.upgrade===selectedModule;b.setAttribute('aria-pressed',String(chosen));let x=b.querySelector('.deploy-caption');if(x)x.textContent=chosen?'Модуль выбран':'Выбрать модуль';}const deploy=root.querySelector('[data-deploy]');if(deploy){deploy.disabled=!selectedModule||lan&&!LAN.leader;deploy.querySelector('span').textContent=selectedModule?'В бой · '+routes[route].name:'Выбери модуль';}}
 openModal=function(kind){oldOpen(kind);const root=$('modal-content');$('modal').dataset.phase=kind;if(kind!=='upgrade')return;
  if(boardWave!==game.wave){boardWave=game.wave;route='standard';selectedModule=null;$('modal').classList.remove('operation-enter');void $('modal').offsetWidth;$('modal').classList.add('operation-enter');}
  const title=root.querySelector('h2');title.textContent='Сектор защищён.';root.querySelector('.intro').textContent='Выбери маршрут, модуль и снаряжение. Подтверди вылет, когда будешь готов к следующей волне.';
  const grid=root.querySelector('.upgrade-grid'),plan=document.createElement('section');plan.className='operation-plan';plan.innerHTML='<div class="op-heading"><b>01 / ПЛАН ОПЕРАЦИИ</b><span>Волна '+pad(game.wave+1)+'</span></div><div class="route-grid">'+Object.entries(routes).map(([k,r])=>'<button type="button" class="route-card" data-route="'+k+'" aria-pressed="false" '+(lan&&!LAN.leader?'disabled':'')+'><span class="route-icon">'+icon(r.icon)+'</span><small>'+styleNames[k]+'</small><b>'+r.name+'</b><span>'+r.desc+'</span><em>'+(r.reward?'Бонус +'+r.reward+' CR':'Без модификатора')+'</em></button>').join('')+'</div>';
  grid.before(plan);const heading=document.createElement('div');heading.className='op-heading';heading.innerHTML='<b>02 / УСТАНОВИТЬ МОДУЛЬ</b><span>1 из 3</span>';grid.before(heading);
  for(const [i,b] of [...grid.querySelectorAll('[data-upgrade]')].entries()){b.dataset.moduleIndex=String(i+1);let label=document.createElement('span');label.className='deploy-caption';b.append(label);}
  for(const b of root.querySelectorAll('[data-buy]')){const pic=document.createElement('span');pic.className='supply-icon';pic.innerHTML=['grenade','turret'].includes(b.dataset.buy)?'<svg><use href="#op-'+b.dataset.buy+'"/></svg>':icon(shopIcons[b.dataset.buy]||'ammo');b.prepend(pic);}
  if(game.lastOperation){const r=game.lastOperation,x=document.createElement('div');x.className='operation-result';x.textContent=routes[r.id].name+' / '+(r.success?'Выполнено · +'+r.reward+' CR':'Задача не выполнена');root.querySelector('.contract-result').after(x);}
  const deploy=document.createElement('div');deploy.className='operation-deploy';deploy.innerHTML='<div><b>03 / РАЗВЁРТЫВАНИЕ</b><small>Щит и боезапас восстанавливаются при старте.</small></div><button type="button" class="primary" data-deploy>'+icon('play')+'<span>Выбери модуль</span></button>';root.append(deploy);
  syncRoute();
 };
 $('modal-content').addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled||modalKind!=='upgrade')return;if(b.dataset.route&&Object.hasOwn(routes,b.dataset.route)){route=b.dataset.route;syncRoute();return;}if(b.hasAttribute('data-deploy')){if(!selectedModule||lan&&!LAN.leader)return;const chosen=[...$('modal-content').querySelectorAll('[data-upgrade]')].find(x=>x.dataset.upgrade===selectedModule);if(!chosen)return;committing=true;try{chosen.click();}finally{committing=false;}if(lan&&b.isConnected){b.disabled=true;setTimeout(()=>{if(b.isConnected)syncRoute();},1000);}return;}if(b.dataset.upgrade&&(!lan||LAN.leader)){if(!committing){e.stopImmediatePropagation();selectedModule=b.dataset.upgrade;syncRoute();return;}if(route!=='standard'){const v=b.dataset.upgrade;b.dataset.upgrade=v+':'+route;queueMicrotask(()=>{b.dataset.upgrade=v;});}}},true);
 hideOverlay=function(){oldHide();boardWave=-1;route='standard';selectedModule=null;$('modal').classList.remove('operation-enter');};
 showBanner=function(e){oldBanner(e);const o=game.operation;if(o&&o.wave===e.wave)$('banner-desc').textContent=routes[o.id].name.toUpperCase()+' / '+routes[o.id].desc;};
 updateHUD=function(){oldHUD();const o=game.operation;status.hidden=!o||game.mode!=='playing';if(status.hidden)return;let detail=o.done?'ЗАДАЧА ВЫПОЛНЕНА':o.id==='salvage'?o.progress+' / 3 контейнера':o.id==='uplink'?Math.min(o.total,Math.floor(o.progress))+' / '+o.total+' сек.':o.id==='rush'?Math.max(0,Math.ceil(o.total-o.progress))+' сек. до дедлайна':'Урон '+Math.ceil(o.progress)+' / '+o.total;let value=routes[o.id].name.toUpperCase()+' · '+detail+' · +'+o.reward+' CR';if(operationText!==value){operationText=value;status.textContent=value;}};
 // Radar markers are rendered on top of the existing radar, using its current camera transform.
 const oldRadar=radar;radar=function(){oldRadar();const o=game.operation;if(!o||!['salvage','uplink'].includes(o.id)||o.done)return;let c=$('radar').getContext('2d'),cam=renderer.camera;c.save();c.translate(74,74);for(let p of o.id==='uplink'?[o.beacon]:o.caches){if(p.collected)continue;let x=(p.x*cam.right[0]+p.z*cam.right[2])*63/19,y=(-p.x*cam.forward[0]-p.z*cam.forward[2])*63/19/Math.max(.35,Math.hypot(cam.forward[0],cam.forward[2]));c.strokeStyle=o.id==='uplink'?'#9cf8df':'#ffcc78';c.lineWidth=1.5;if(o.id==='uplink'){c.beginPath();c.arc(x,y,9,0,Math.PI*2);c.stroke();}else c.strokeRect(x-3,y-3,6,6);}c.restore();};
}
function kind(rel){return Object.hasOwn(paths,rel)?paths[rel]:null;}
function decorate(rel,html,css){const id=kind(rel);if(!id||html.includes('data-edition='))return html;html=html.replace(/<body(?=[\s>])/,'<body data-edition="'+id+'"');html=html.replace('</head>',()=>'<style id="game-edition">'+css+'</style></head>');
 if(id==='strata'){
  const anchor='<div class="sectiontitle">Рецепты</div>';html=html.replace(anchor,anchor+'<label class="recipe-search"><span>Найти рецепт</span><input id="recipeQuery" placeholder="Название предмета" autocomplete="off" maxlength="48" aria-label="Поиск рецептов"></label>');
  const filter="recipes.filter(r=>tab==='Все'||r.category===tab)";html=html.replace(filter,"recipes.filter(r=>(tab==='Все'||r.category===tab)&&items[r.out].name.toLowerCase().includes(($('recipeQuery').value||'').trim().toLowerCase()))");
  const hook="function renderInventory(){";html=html.replace(hook,"$('recipeQuery').addEventListener('input',renderInventory);"+hook);
 }
 if(id==='cubic'){
  const anchor='<div class="header-actions">';html=html.replace(anchor,anchor+'<button class="icon glass focus-cube" id="focusCube" aria-label="Режим концентрации" title="Режим концентрации" aria-pressed="false"><svg><use href="#i-expand"/></svg></button>');
  html=html.replace('</body>',()=>'<script>document.getElementById("focusCube").addEventListener("click",function(){const v=document.body.classList.toggle("cube-focus");this.setAttribute("aria-pressed",String(v));dispatchEvent(new Event("resize"));});</script></body>');
 }
 if(id==='rift'){
  const anchor='</script><script>(function(){\'use strict\';const E=RiftEngine';if(!html.includes(anchor))throw Error('RIFT engine anchor missing');html=html.replace(anchor,()=>'</script><script>window.RiftRoutes=('+installOperations.toString()+')(window.RiftEngine);</script><script>(function(){\'use strict\';const E=RiftEngine');
  const marker='for(let h of g.hazards){this.worldCircle';if(!html.includes(marker))throw Error('RIFT marker anchor missing');html=html.replace(marker,()=>"if(g.operation?.id==='uplink'&&!g.operation.done){let b=g.operation.beacon;this.worldCircle(b.x,b.z,b.r,[115,238,200],.78,false,.12);this.glow([b.x,.4,b.z],1.3,[115,238,200],.32)}"+marker);
  html=html.replace("if(e.type==='contract')toast(","if(e.type==='operationReward')toast('Операция выполнена · +'+e.reward+' CR');if(e.type==='contract')toast(");
  const hook='applyOptions();menuPreview();requestAnimationFrame(loop);';if(!html.includes(hook))throw Error('RIFT UI anchor missing');html=html.replace(hook,()=> '('+riftUX.toString()+')(window.RiftRoutes);\n'+hook);html=html.replace('BLACKOUT / 2.0.1','BLACKOUT / OPERATIONS').replace('BLACKOUT / UPDATE 02','BLACKOUT / OPERATIONS');
 }
 return html;
}
module.exports={kind,decorate,installOperations};
