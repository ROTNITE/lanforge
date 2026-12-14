import{storage}from'./storage.js';
import{checkInvariants}from'../game/rules.js';
export function checksum(str){let n=2166136261;for(let i=0;i<str.length;i++)n=Math.imul(n^str.charCodeAt(i),16777619);return(n>>>0).toString(16)}
export function encode(s){const payload=JSON.stringify(s);return JSON.stringify({format:'classic-reborn',version:1,checksum:checksum(payload),payload})}
export function decode(text){const e=JSON.parse(text);if(e.format!=='classic-reborn'||e.version!==1||checksum(e.payload)!==e.checksum)throw Error('Повреждённое или неподдерживаемое сохранение');const s=JSON.parse(e.payload);if(s.version!==1||!Array.isArray(s.tiles)||s.tiles.length!==s.width*s.height||s.width<1||s.width>128||!s.players[s.turn])throw Error('Некорректное состояние');checkInvariants(s);return s}
export const save=(s,slot='auto')=>storage.setItem('cr-save-'+slot,encode(s));export const load=(slot='auto')=>decode(storage.getItem('cr-save-'+slot)||'null');export const slots=()=>['auto','1','2','3'].filter(s=>storage.getItem('cr-save-'+s));
