import{cpSync,mkdirSync,rmSync}from'node:fs';rmSync('dist',{recursive:true,force:true});mkdirSync('dist');for(const p of ['index.html','src','assets'])cpSync(p,'dist/'+p,{recursive:true});console.log('Built dist/ — serve with npm run preview');

await import("./portable.mjs");
