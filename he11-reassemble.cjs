const fs=require('node:fs'),crypto=require('node:crypto');
const manifest=JSON.parse(fs.readFileSync('he11-parts/manifest.json','utf8'));
for(const [name,m] of Object.entries(manifest)){const b=Buffer.concat(m.parts.map(p=>Buffer.from(fs.readFileSync(p,'utf8'),'base64')));if(crypto.createHash('sha256').update(b).digest('hex')!==m.sha256)throw Error('Hash mismatch: '+name);fs.writeFileSync(name,b);console.log('Verified '+name);}
