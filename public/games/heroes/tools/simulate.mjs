import {createWorld} from '../src/game/world.js';
import {applyCommand,checkInvariants} from '../src/game/rules.js';
import {aiCommand} from '../src/ai/strategic.js';
import {battleAI} from '../src/game/combat.js';
for(const seed of [197903,42,2026]){
 let s=createWorld({seed,players:2,size:'S',water:true});s.players.forEach(p=>p.ai=true);let n=0,battles=0,errors=0;
 while(s.winner===null&&s.day<=80&&n<16000){let c=s.battle?{kind:'battle',action:battleAI(s.battle)}:aiCommand(s);try{const old=s.battle;s=applyCommand(s,c,{record:false}).state;checkInvariants(s);if(old&&!s.battle)battles++;n++}catch(e){console.error('seed',seed,'day',s.day,JSON.stringify(c),e.message);errors++;break}}
 console.log(JSON.stringify({seed,day:s.day,commands:n,battles,winner:s.winner,errors,heroes:s.heroes.length,towns:s.towns.map(t=>t.owner)}));if(errors)process.exitCode=1;
}
