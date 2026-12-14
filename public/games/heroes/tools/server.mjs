import {createServer} from 'node:http';
import {createReadStream,statSync} from 'node:fs';
import {resolve,extname,sep} from 'node:path';
const root=resolve(process.argv[2]||'.');
const first=Number(process.env.PORT??4173);
if(!Number.isInteger(first)||first<0||first>65535){console.error('PORT must be an integer from 0 to 65535');process.exit(1)}
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.png':'image/png','.webp':'image/webp','.json':'application/json','.svg':'image/svg+xml','.wav':'audio/wav','.mp3':'audio/mpeg'};
const server=createServer((req,res)=>{try{const u=new URL(req.url,'http://localhost');let p=resolve(root,'.'+decodeURIComponent(u.pathname));if(p!==root&&!p.startsWith(root+sep))throw 0;if(statSync(p).isDirectory())p=resolve(p,'index.html');const st=statSync(p);if(!st.isFile())throw 0;res.writeHead(200,{'Content-Type':mime[extname(p)]||'application/octet-stream','Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'});const stream=createReadStream(p);stream.on('error',()=>res.destroy());stream.pipe(res)}catch{res.writeHead(404);res.end('Not found')}});
let port=first,attempts=0;
server.on('error',e=>{if(e.code==='EADDRINUSE'&&attempts++<20&&port<65535){console.warn('Port '+port+' is busy; trying '+(port+1));port++;server.listen(port,'127.0.0.1')}else{console.error('Server failed: '+e.message);process.exitCode=1}});
server.on('listening',()=>console.log('Classic Reborn: http://127.0.0.1:'+server.address().port));
server.listen(port,'127.0.0.1');
