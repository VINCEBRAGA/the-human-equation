// Node-only acceptance checks using synthetic answers and small DOM/storage doubles.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const beta=process.argv[2]||'beta', read=n=>fs.readFileSync(path.join(beta,n),'utf8');
const el=()=>({value:'',hidden:false,options:[],dataset:{},children:[],textContent:'',focus(){},select(){this.selected=true},setAttribute(){},addEventListener(){},add(o){this.options.push(o)},append(e){this.children.push(e)},replaceChildren(){this.children=[]},querySelector(){return el()},scrollIntoView(){}});
const controls={},get=id=>controls[id]??=el(),cache=new Map(),key='the-human-equation.week.v1';
const main=el(),box=el(),fields={};
let sent,reminder,locked=false,failed=false;
box.querySelector=q=>fields[q]??=el();
Object.defineProperty(box,'innerHTML',{set(html){for(const id in fields)delete fields[id];this.html=html}});
const doc={createElement:el,querySelectorAll:()=>[],querySelector:s=>s==='main'?main:s==='#keep'?box:box.querySelector(s)};
const harness={console,document:doc,frameElement:null,parent:{artFiles:[]},addEventListener(){},ResizeObserver:class{observe(){}},Option:class{constructor(text,value){this.text=text;this.value=value}},navigator:{clipboard:{async writeText(v){if(failed)throw Error('denied');sent=v}}}};
const q=vm.createContext(harness);q.window=q;
const run=s=>vm.runInContext(s,q);
run(read('profiles-data.js'));run(read('profile.js'));
const totals=run(`(()=>{
 const reached=new Set(),examples=new Map();let count=0,depth=0;
 for(let k=0;k<2187;k++){
  answers.splice(0,7,...questions.map((v,j)=>v[1+Math.floor(k/3**j)%3][0]));extra.length=0;
  function walk(){
   const ids=contenders();if(ids.length){
    if(extra.length>=3)throw Error("excess tie breaker");
    for(const id of ids){extra.push(id);walk();extra.pop()}return;
   }
   depth=Math.max(depth,extra.length);
   const a=leaders()[0],b=solo()?null:runners(a)[0],n=cardID(a,b);
   if(leaders().length!==1||(!solo()&&runners(a).length!==1))throw Error('unresolved');
   reached.add(n);count++;if(!examples.has(n))examples.set(n,[answers.slice(),extra.slice()]);
  }walk()
 }
 answers.length=extra.length=0;
 return {reached:reached.size,count,depth,examples:[...examples]};
})()`);
assert.equal(totals.reached,28);assert.equal(totals.depth,3);
console.log('PASS 2187 seven-choice sets,',totals.count,'completed paths,',totals.reached,'cards, at most',totals.depth,'tie-breakers');
if(!read('profile.js').includes('addWeekTools'))process.exit(0);
const parent=vm.createContext({document:doc,checkin:{summary:()=>[]},button:(textContent,click)=>({textContent,click,focus(){}}),$:get,addEventListener(){},Blob,TextEncoder,MutationObserver:class{observe(){}},brand:{download:b=>reminder=b},location:{hostname:''},localStorage:{getItem:k=>cache.get(k)||null,setItem(k,v){if(locked)throw Error('denied');cache.set(k,v)},removeItem:k=>cache.delete(k)},myStory:()=>q.readStory()});
parent.window=parent;harness.parent=parent;get('profileFrame').contentWindow=q;get('goal08').value='Connection';
vm.runInContext(read('profiles-data.js')+'\n'+read('return.js'),parent);
const api=parent.heReturn;
async function test(){
const invites=new Set();
for(const [id,[a,x]] of totals.examples){
 q.openSaved(a,x);assert.equal(q.readStory().card,id);assert.equal(fields['#tryDate'].options.length,7);
 const content=fields['#inviteText'].value;assert(content&&content.length<400);
 invites.add(content);assert(!content.includes('https:')); assert(!cache.size)
}
assert.equal(invites.size,28);
console.log('PASS 28 matching results, distinct invitation drafts and seven date options each, no automatic storage');
run("retake();[2,1,2,0,1,0,1].forEach((v,i)=>pick(i,questions[i][v+1][0]));settle(0)");
assert.equal(q.readStory().name,'The Open Invitation');
let date=fields['#tryDate'];date.value=date.options[2].value;date.onchange();
let msg=fields['#inviteText'];assert(msg.value.includes(date.options[2].text));assert(!cache.size);
msg.value='Lunch? <b>TEST</b>';msg.oninput();date.value=date.options[3].value;date.onchange();assert.equal(msg.value,'Lunch? <b>TEST</b>');
await fields['#copyInvite'].onclick();assert.equal(sent,msg.value);failed=true;await fields['#copyInvite'].onclick();assert(msg.selected);
run('tryWeek(8)');assert.equal(cache.size,1);const kept=JSON.parse(cache.get(key));assert.equal(kept.on,date.value);assert(!cache.get(key).includes('TEST'));assert.equal(fields['#inviteText'].value,msg.value);
assert(JSON.stringify(q.readStory()).includes(date.options[3].text));assert(!JSON.stringify(q.readStory()).includes('TEST'));
console.log('PASS chosen date, editable text, clipboard isolation, clipboard fallback, explicit save and My Story');
api.calendar();const ics=await reminder.text();assert(!ics.includes('TEST')&&!ics.includes('URL:https:'));assert(ics.includes('BEGIN:VEVENT'));assert(ics.split('\r\n').every(l=>Buffer.byteLength(l)<=75));
const next=date.options[4].value;assert(api.changeDate(kept.answers,kept.extra,next));assert.equal(JSON.parse(cache.get(key)).at,kept.at);assert.equal(fields['#tryDate'].value,next);
get('cost08').value='PRIVATE NOTE';get('weekKeep').children[1].children[0].click();
assert.equal(JSON.parse(cache.get(key)).time,'PRIVATE NOTE');assert.equal(JSON.parse(cache.get(key)).on,next);
failed=false;fields['#resetInvite'].onclick();await fields['#copyInvite'].onclick();assert(!sent.includes('PRIVATE')&&!sent.includes('TEST'));
assert(!api.changeDate(kept.answers,kept.extra,'2030-02-31'));assert(!api.changeDate(kept.answers,kept.extra,'<img>'));
cache.set(key,JSON.stringify({...kept,on:undefined}));q.openSaved(kept.answers,kept.extra);assert(!fields['#tryDate'].value);assert(api.dueFor(kept.answers,kept.extra));
cache.set(key,JSON.stringify({...kept,at:Date.now()-8*86400000}));api.changeDate(kept.answers,kept.extra,'');assert(get('welcomeBack').children.some(el=>el.textContent==='How did your week go?'));
api.forget();assert.equal(cache.size,0);assert(!fields['#tryDate'].value);
locked=true;run('tryWeek(8)');assert(fields['#keepNote'].textContent.includes('can’t keep'));assert.equal(cache.size,0);
console.log('PASS preview reminder, preserved check-in date, planner notes excluded from invitations, invalid dates, legacy saves, due check-in, forget and storage denial');
}
test().catch(e=>{console.error(e);process.exitCode=1});
