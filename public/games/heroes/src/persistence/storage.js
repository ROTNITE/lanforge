const mem=new Map;
let backing;try{const s=globalThis.localStorage;s.setItem('cr-probe','1');s.removeItem('cr-probe');backing=s}catch{backing={getItem:k=>mem.has(k)?mem.get(k):null,setItem:(k,v)=>mem.set(k,String(v)),removeItem:k=>mem.delete(k)}}
export const storage=backing;
