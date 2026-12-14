import {spawnSync} from 'node:child_process';
await import('./portable.mjs');
const r=spawnSync(process.env.PYTHON||(process.platform==='win32'?'python':'python3'),['tools/e2e.py'],{stdio:'inherit'});if(r.error)console.error(r.error.message);process.exit(r.status??1);
