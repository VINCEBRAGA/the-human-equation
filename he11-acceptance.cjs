const {chromium}=require('playwright');
const fs=require('node:fs');
const crypto=require('node:crypto');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const expected='04c4073df16e65ff6a47ce3f1aa2a2e492b7a062c6a251a1aaba370c9bca2e0a';
 const preview=fs.readFileSync('HE11-preview.html');
 const wrapper=fs.readFileSync('HE11-browser-check.html','utf8');
 const embedded=JSON.parse(wrapper.match(/const source=(".*");/)[1]);
 if(crypto.createHash('sha256').update(preview).digest('hex')!==expected || !preview.equals(Buffer.from(embedded))) throw Error('Source mismatch');
 const browser=await chromium.launch();
 try {
 const page=await browser.newPage();const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve('HE11-browser-check.html')).href);
 await page.waitForFunction(()=>!document.querySelector('#save').disabled && /checks passed/.test(document.querySelector('#log').textContent),{},{timeout:120000});
 const log=await page.locator('#log').innerText();
 fs.writeFileSync('he11-browser-results.txt',log+'\nPage errors: '+JSON.stringify(errors));
 console.log(log);
 const m=log.match(/(\d+) of (\d+) checks passed/);
 if(!m || +m[1]!==+m[2] || +m[2]!==60 || errors.length) throw Error('Acceptance failed or incomplete');
 } finally {await browser.close()}
})().catch(e=>{fs.appendFileSync('he11-browser-results.txt','\n'+e.stack);process.exitCode=1});
