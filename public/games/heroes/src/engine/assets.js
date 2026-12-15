import{CREATURES,FACTIONS}from'../game/content.js';
import{chronicleArt}from'./chronicle-art.js';
import{OBJECTS}from'../game/chronicles.js';
const base='assets/generated/';
export const art=(name,ext='png')=>chronicleArt(name)||globalThis.__CR_EMBEDDED?.[base+name+'.'+ext]||base+name+'.'+ext;
export const unitArt=cid=>imported?.portraits?.[cid]||art(CREATURES[cid]?.art||'spear');
export const factionArt=f=>asset(f+'town');
let imported=null;const images=new Map;
export function img(path){if(!path)return null;if(!images.has(path)){const im=new Image;im.src=path;images.set(path,im)}let im=images.get(path);return im.complete&&im.naturalWidth?im:null}
export function drawImage(ctx,path,...args){let im=img(path);if(im){ctx.drawImage(im,...args);return true}return false}
export function asset(name,ext='png'){return imported?.images?.[name]||art(name,ext)}
export function importedInfo(){return imported}
export function setImported(m){imported=m;return m}
export async function loadAssets(){try{if(globalThis.__CR_EMBEDDED)throw Error('offline');const r=await fetch('assets/imported/manifest.json');if(r.ok){let m=await r.json();setImported(m)}}catch{}const keys=['grass','snow','sand','swamp','water','road'].flatMap(b=>Array.from({length:4},(_,i)=>art(b+i))).concat(['tree0','tree1','tree2','tree3','rock','castlehouse','rampart house','necropolis house','castle town','castle town'].filter(x=>!x.includes(' ')).map(x=>art(x)),Object.keys(FACTIONS).map(f=>factionArt(f)),['mine','mill','chest','well','gold','wood','ore','mercury','sulfur','crystal','gems',...Object.keys(OBJECTS),...Object.keys(FACTIONS).map(f=>f+'house'),...new Set(Object.values(CREATURES).map(c=>c.art))].map(x=>art(x)),['menu',...Object.keys(FACTIONS).map(f=>'town-'+f),'battle-grass','battle-snow','battle-sand','battle-swamp'].map(x=>art(x,'webp')));await Promise.all(keys.map(path=>new Promise(resolve=>{let im=new Image;im.onload=im.onerror=resolve;im.src=path;images.set(path,im)})))}
export function creatureFrame(cid,group,time){const anim=imported?.animations?.[cid];if(anim){const frames=anim.groups[group]||anim.groups[2]||Object.values(anim.groups)[0];if(frames?.length){let index=Math.floor(time/100)%frames.length;return frames[Math.max(0,index)]}}return null}
