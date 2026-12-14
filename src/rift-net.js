/* Shared RIFT LAN presentation/prediction helpers. Authority remains with the host.
 * Motion and weapon timing are shared by the authoritative simulation and prediction.
 */
(function(root,factory){const api=factory();if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RiftNet=api;})(typeof window!=='undefined'?window:globalThis,function(){'use strict';
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)), mix=(a,b,t)=>a+(b-a)*t;
 const edgeKeys=['dash','pulse','melee','reload','grenade','deploy','weapon'];
 const motionKeys=['x','z','dx','dz','pitch','firstPerson','walk','stamina','exhausted','dash','dashCool','dashX','dashZ'];
 const weaponKeys=['weapon','ammo','cool','reload','recoil'];
 const clone=p=>({...p,ammo:p.ammo.slice()});
 function constrain(p,mode){let d=Math.hypot(p.x,p.z);if(d>17.95){p.x*=17.95/d;p.z*=17.95/d;d=17.95;}if(mode==='siege'&&d<1.55){if(d>.001){p.x*=1.55/d;p.z*=1.55/d}else{p.x=0;p.z=1.55}}}
 function prep(p,i,dt){let mx=i.mx||0,mz=i.mz||0,mag=Math.hypot(mx,mz);let stamina=p.stamina??100;if(stamina<=0)p.exhausted=true;if(stamina>=25)p.exhausted=false;let sprint=!!i.sprint&&!p.exhausted&&stamina>0&&mag>.1;p.stamina=clamp(stamina+(sprint?-29:20)*dt,0,100);if(mag>1){mx/=mag;mz/=mag}return {mx,mz,sprint};}
 function aim(p,i){p.firstPerson=!!i.firstPerson;p.pitch=Number.isFinite(i.pitch)?i.pitch:0;let x=i.aimX,z=i.aimZ;if(!Number.isFinite(x)||!Number.isFinite(z)){x=i.ax-p.x;z=i.az-p.z}let d=Math.hypot(x,z);if(d>.12){p.dx=x/d;p.dz=z/d}}
 function dash(p,mx,mz,mods){if(p.dashCool>0)return false;if(Math.hypot(mx,mz)<.1){mx=p.dx;mz=p.dz}let d=Math.hypot(mx,mz)||1;p.dash=.19;p.dashCool=2.15*mods.dash;p.dashX=mx/d;p.dashZ=mz/d;return true}
 function move(p,m,dt,mods,mode){if(p.dash>0){p.x+=p.dashX*26*dt;p.z+=p.dashZ*26*dt;p.dash=Math.max(0,p.dash-dt)}else{p.x+=m.mx*6.4*mods.speed*dt*(m.sprint?1.5:1);p.z+=m.mz*6.4*mods.speed*dt*(m.sprint?1.5:1)}constrain(p,mode);p.walk+=Math.hypot(m.mx,m.mz)*dt*10;}
 // Only local visual state is predicted; no health, damage, hits, score or loot.
 function predictStep(p,i,dt,mods,mode,weapons,emit=()=>{}){let m=prep(p,i,dt);aim(p,i);p.dashCool=Math.max(0,p.dashCool-dt);p.cool=Math.max(0,p.cool-dt);p.recoil=Math.max(0,p.recoil-dt*6);const cap=k=>Math.ceil(weapons[k].mag*mods.mag);if(p.reload>0){p.reload=Math.max(0,p.reload-dt);if(p.reload<=0){p.ammo[p.weapon]=cap(p.weapon);emit({type:'loaded'})}}if(Number.isInteger(i.weapon)&&weapons[i.weapon]&&p.weapon!==i.weapon){p.weapon=i.weapon;p.reload=0;p.cool=Math.max(p.cool,.1);emit({type:'switch',weapon:p.weapon})}const reload=()=>{if(p.reload<=0&&p.ammo[p.weapon]<cap(p.weapon)){p.reload=weapons[p.weapon].reload*mods.reload;emit({type:'reload',duration:p.reload})}};if(i.reload)reload();if(i.dash&&dash(p,m.mx,m.mz,mods))emit({type:'dash',x:p.x,z:p.z});move(p,m,dt,mods,mode);if(i.fire&&p.cool<=0&&p.reload<=0){if(p.ammo[p.weapon]<=0)reload();else{let w=weapons[p.weapon];p.ammo[p.weapon]--;p.cool=w.rate/mods.rate;p.recoil=1;emit({type:'fire',x:p.x,z:p.z,dx:p.dx,dz:p.dz,weapon:p.weapon});if(p.ammo[p.weapon]===0)reload();}}return p}
 function held(i){let j={...i};for(const k of edgeKeys)delete j[k];return j}
 class Predictor{
  constructor(weapons){this.weapons=weapons;this.reset()}
  reset(){this.p=null;this.history=[];this.sent=new Map();this.errorX=0;this.errorZ=0;this.last=null;this.corrections=0;this.maxError=0;this.visual=[];}
  note(seq,at){this.sent.set(seq,at);while(this.sent.size>120)this.sent.delete(this.sent.keys().next().value)}
  init(p,at){this.p=clone(p);this.history=[];this.errorX=this.errorZ=0;this.last=at;this.visual=[];}
  step(i,at,dt,mods,mode,active){if(!this.p)return;let d=Math.min(.10,Math.max(0,dt));const start=at-d*1000;let j=active?{...i}:{mx:0,mz:0,fire:false,aimX:this.p.dx,aimZ:this.p.dz,pitch:this.p.pitch,firstPerson:this.p.firstPerson};if(d>0){this.history.push({start,end:at,input:j,mods,mode});while(this.history.length&&this.history[0].end<at-700)this.history.shift();let n=Math.max(1,Math.ceil(d*60));for(let k=0;k<n;k++)predictStep(this.p,k?held(j):j,d/n,mods,mode,this.weapons,e=>this.visual.push(e));}this.last=at;this.mode=mode;const t=Math.exp(-d*15);this.errorX*=t;this.errorZ*=t;}
  reconcile(p,ack,at,mods,mode,force=false){this.mode=mode;if(!this.p||force){this.init(p,at);return}let q=clone(p),sent=ack&&this.sent.get(ack.seq);if(sent===undefined||!Number.isFinite(ack.ageMs)||at-sent>600){ // No acknowledged input: do not replay arbitrary stale controls.
    if(at-(this.last??at)>300){this.init(p,at);return}
  }else{let from=clamp(sent+ack.ageMs,at-230,at);for(let h of this.history){if(h.end<=from)continue;let d=(h.end-Math.max(from,h.start))/1000;if(d<=0)continue;let i=from>h.start?held(h.input):h.input;let n=Math.max(1,Math.ceil(d*60));for(let k=0;k<n;k++)predictStep(q,k?held(i):i,d/n,h.mods||mods,h.mode||mode,this.weapons)}}
  const oldX=this.p.x+this.errorX,oldZ=this.p.z+this.errorZ,err=Math.hypot(oldX-q.x,oldZ-q.z);this.maxError=Math.max(this.maxError,err);this.corrections++;
  // Snap only on respawns or a major divergence; otherwise preserve visual continuity.
  if(err>3.5){this.errorX=this.errorZ=0}else{this.errorX=oldX-q.x;this.errorZ=oldZ-q.z}
  // Preserve continuous animation and immediate facing between snapshots.
  q.walk=this.p.walk;q.dx=this.p.dx;q.dz=this.p.dz;q.pitch=this.p.pitch;q.firstPerson=this.p.firstPerson;
  this.p=q;
 }
  view(authority){let p=this.p;if(!p)return authority;let q={...authority};for(let k of [...motionKeys,...weaponKeys])q[k]=p[k];q.x=p.x+this.errorX;q.z=p.z+this.errorZ;constrain(q,this.mode);return q;}
  drain(){const e=this.visual;this.visual=[];return e}
 }
 // Interpolation uses a monotonic presentation timeline, not a hard replacement at every packet.
 const blend=(a,b,t)=>{const q={...b};for(const k of ['x','z','walk','age','pitch','tele','flash','recoil','dash','life','t'])if(Number.isFinite(a[k])&&Number.isFinite(b[k]))q[k]=mix(a[k],b[k],t);if(Number.isFinite(a.dx)&&Number.isFinite(a.dz)&&Number.isFinite(b.dx)&&Number.isFinite(b.dz)){let aa=Math.atan2(a.dx,a.dz),bb=Math.atan2(b.dx,b.dz),da=Math.atan2(Math.sin(bb-aa),Math.cos(bb-aa));q.dx=Math.sin(aa+da*t);q.dz=Math.cos(aa+da*t)}return q};
 const byId=(a,b,t)=>{let map=new Map(a.map(v=>[v.id,v])),next=new Map(b.map(v=>[v.id,v]));return (t<1?a:b).map(v=>map.has(v.id)&&next.has(v.id)?blend(map.get(v.id),next.get(v.id),t):v)};
 class Interpolator{
  constructor(){this.reset()}
  reset(){this.samples=[];this.cursor=null;this.lastArrival=null;this.lastTick=-1;this.interval=33.33;this.jitter=0;this.delay=85;this.gaps=0;this.maxGap=0;}
  push(s,tick,arrival){if(!Number.isFinite(tick))tick=this.lastTick+2;if(tick<=this.lastTick)return false;let old=this.samples.at(-1),time=tick*1000/60;if(old){let gap=arrival-this.lastArrival;let expected=time-old.time;this.interval=mix(this.interval,expected,.08);this.jitter=mix(this.jitter,Math.abs(gap-expected),.10);this.delay=clamp(2*this.interval+2*this.jitter,70,165);this.maxGap=Math.max(this.maxGap,gap);if(gap>170)this.gaps++}this.lastTick=tick;this.lastArrival=arrival;this.samples.push({s,time});while(this.samples.length>18)this.samples.shift();if(this.cursor===null)this.cursor=time;return true}
  view(dt){let samples=this.samples;if(!samples.length)return null;let latest=samples.at(-1),target=latest.time-this.delay; // clock catches up gently; never runs backward
   let speed=clamp(1+(target-this.cursor)*.009,.35,1.35);this.cursor=Math.min(latest.time+50,this.cursor+Math.max(0,dt)*1000*speed);if(this.cursor<latest.time-300)this.cursor=latest.time-this.delay;
   while(samples.length>2&&samples[1].time<=this.cursor)samples.shift();let a=samples[0],b=samples[1];if(!b)return a.s;let t=clamp((this.cursor-a.time)/(b.time-a.time),0,1.5); // short, capped extrapolation, no unbounded dead reckoning
   if(t>1){a=samples.at(-2);b=latest;t=1+Math.min(50,this.cursor-b.time)/(b.time-a.time);t=clamp(t,1,1.5)}
   let players={};for(const [id,p] of Object.entries(b.s.players||{}))players[id]=a.s.players?.[id]?blend(a.s.players[id],p,t):p;
   return {...b.s,players,enemies:byId(a.s.enemies||[],b.s.enemies||[],t),bullets:byId(a.s.bullets||[],b.s.bullets||[],t),pickups:byId(a.s.pickups||[],b.s.pickups||[],Math.min(t,1)),turrets:byId(a.s.turrets||[],b.s.turrets||[],Math.min(t,1)),mines:byId(a.s.mines||[],b.s.mines||[],Math.min(t,1))};
  }
 }
 return {prep,aim,dash,move,constrain,predictStep,held,edgeKeys,Predictor,Interpolator};
});
