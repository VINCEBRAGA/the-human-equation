// Run with node --test scripts/test_engagement.cjs. Synthetic, no network.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {randomUUID} = require('node:crypto');
const vm = require('node:vm');
const read = file => readFileSync(__dirname+'/../beta/'+file, 'utf8');
const html = read('index.html');
const id = '02456fda-012c-4d26-9626-be75878da9b7';
const origin = 'https://www.lifny.com', root = '/';
function fixture({storage,enabled=true,website=id, path=root, host=origin, privacy={}, fail=false, reply, missing,
                  search='?utm_source=linkedin&utm_campaign=he001&note=PRIVATE'}={}) {
  const nodes = {}, bus = new EventTarget(), sent = [], inbox = [];
  for (const [,key] of html.matchAll(/\bid="([^"]+)"/g)) {
    const e = nodes[key] = new EventTarget();
    Object.assign(e, {textContent:key==='usageMemory'?'remembered':'',hidden:key!=='home',dataset:{},focus(){},removeAttribute(){},value:''});
  }
  Object.assign(nodes.usageSettings, {open:false, showModal(){this.open=true},close(){this.open=false}});
  nodes.usageIntro.append=()=>{};
  const panel = nodes.visitorFeedback;
  panel.dataset.inbox='https://inbox.invalid/api/feedback';
  panel.querySelector = k => nodes[k.slice(1)];
  const ctx = vm.createContext({
    localStorage:storage, URL, URLSearchParams, AbortController, crypto:{randomUUID}, navigator:privacy,
    document:{getElementById:k=>nodes[k],referrer:'https://www.linkedin.com/in/PRIVATE'},
    location:new URL(host+path+search+'#card-27'), setTimeout, clearTimeout,
    addEventListener:bus.addEventListener.bind(bus),
    fetch:async (url,options)=>{
      const body = JSON.parse(options.body);
      if(url===panel.dataset.inbox){
        inbox.push(body);
        return {ok:true,json:async()=>({received:true,receipt:inbox.length===1?'wrong':body.receipt})};
      }
      sent.push({url,options,body});
      if(fail) throw Error('blocked');
      return reply || {ok:true,json:async()=>({sessionId:'fixture',visitId:'fixture'})};
    }
  });
  ctx.window = ctx;
  vm.runInContext(read('feedback.js'),ctx);
  if (missing) ctx[missing] = undefined;
  let code = read('engagement.js');
  if (!enabled) code = code.replace('const enabled = true;', 'const enabled = false;');
  if (website !== id) code = code.replace("const website = '"+id+"';", "const website = '"+website+"';");
  vm.runInContext(code,ctx);
  function go(section){
    for(const key of ['home','life','profile','profiles','ai','science','summary']) nodes[key].hidden=key!==section;
    bus.dispatchEvent(new Event('hashchange'));
  }
  return {nodes,ctx,bus,sent,inbox,go,names:()=>sent.map(x=>x.body.payload.name).filter(Boolean)};
}
test('deployment needs explicit consent, with no automatic tracker',async()=>{
  assert.doesNotMatch(html, /<script[^>]+(?:umami\.is|data-website-id)/i);
  const {nodes:n,sent,go,ctx}=fixture();
  assert.equal(n.usageChoice.hidden,false);
  go('science');ctx.heMilestone('chart-1');
  assert.equal(sent.length,0);
  n.usageAllow.onclick();
  await new Promise(setImmediate);
  assert.equal(sent.length,1);
  assert.equal(sent[0].body.payload.website,id);
  assert.equal(sent[0].body.payload.name,undefined);
  assert.equal(n.usageStatus.textContent,'Umami received this visit.');
  n.usageChange.onclick();go('life');
  assert.equal(n.usageStatus.textContent,'');
  assert.equal(sent.length,1);
});
test('rejected or missing acknowledgement is never reported as a received visit',async()=>{
  for (const opts of [{fail:true},{reply:{ok:false}},{reply:{ok:true,json:async()=>({})}}]) {
    const {nodes:n}=fixture(opts);
    n.usageAllow.onclick();
    await new Promise(setImmediate);
    assert.equal(n.usageStatus.textContent,'Visit delivery unconfirmed.');
    n.usageChange.onclick();
    assert.equal(n.usageStatus.textContent,'');
  }
  const {nodes:n}=fixture();
  n.usageAllow.onclick();n.usageChange.onclick();
  await new Promise(setImmediate);
  assert.equal(n.usageStatus.textContent,'');
});
test('unconfigured, other sites, malformed ID, DNT and GPC are inert',()=>{
  for(const c of [{enabled:false},{website:''},{website:'bad'},{host:'https://example.org'},
    {host:'https://vincebraga.github.io',path:'/the-human-equation/'},
    {host:'https://lifny.com'},{host:'http://www.lifny.com'},{host:'https://www.lifny.com.example.org'},
    {missing:'crypto'},{missing:'AbortController'},{missing:'fetch'},
    {path:'/something-else/'},{privacy:{doNotTrack:'1'}},{privacy:{globalPrivacyControl:true}}]){
    const f=fixture(c);
    assert.ok(f.nodes.usageChoice.hidden);
    assert.equal(f.ctx.heMilestone,undefined);
    assert.equal(f.sent.length,0);
  }
});
test('consent, decline, withdrawal, fresh salt, stale feedback and page exit',()=>{
  const {ctx,nodes:n,go,bus,sent}=fixture();
  n.usageSettings.open=true;
  n.usageDecline.onclick();go('profile');ctx.heMilestone('profile-start');
  assert.equal(sent.length,0);
  assert.equal(n.usageSettings.open,false);
  assert.equal(n.usageIntro.hidden,true);
  assert.equal(n.usageState.textContent,'Off');
  n.usageSettings.open=true;
  n.usageAllow.onclick();
  assert.equal(n.usageState.textContent,'On');
  assert.equal(n.usageSettings.open,false);
  assert.equal(n.usageIntro.hidden,true);
  assert.equal(n.usageChange.hidden,false);
  const late=ctx.heFeedbackAck();
  n.usageChange.onclick();go('life');
  assert.ok(sent[0].options.signal.aborted);
  assert.equal(n.usageChange.hidden,true);
  n.usageSettings.open=true;
  n.usageAllow.onclick();late();
  assert.notEqual(sent[0].body.payload.salt,sent[1].body.payload.salt);
  bus.dispatchEvent(new Event('pagehide'));go('science');
  assert.equal(sent.length,2);
  assert.equal(n.usageState.textContent,'Off');
  assert.equal(n.usageSettings.open,false);
  assert.equal(n.usageChange.hidden,true);
  assert.equal(n.usageOptions.hidden,false);
});
test('Alex, repeated chart opens, saves and campaign privacy',()=>{
  const {ctx,nodes:n,sent,names,go}=fixture();
  n.usageAllow.onclick();
  n.result.hidden=false;
  n.decisions.dispatchEvent(new Event('change'));go('life');
  n.decisions.dispatchEvent(new Event('change'));
  go('science');go('science');
  for(const name of ['chart-52','chart-52','chart-53','chart-0','PRIVATE','profile-complete']) ctx.heMilestone(name);
  go('ai');
  for(const key of ['save08','saveWeek','storyLink']) n[key].dispatchEvent(new Event('click'));
  assert.deepEqual(names(),['scenario-result','chart-52','checkin-save','plan-save','story-download']);
  assert.equal(sent.length,9);
  for(const {body,url,options} of sent){
    assert.equal(url,'https://gateway.umami.is/api/send');
    assert.equal(options.referrerPolicy,'no-referrer');
    assert.equal(options.credentials,'omit');
    assert.equal(options.redirect,'error');
    assert.equal(body.type,'event');
    assert.equal(body.payload.website,id);
    assert.equal(body.payload.hostname,'www.lifny.com');
    assert.match(body.payload.url,/^\/(home|science|life|ai)\?utm_source=linkedin&utm_campaign=he001$/);
    assert.ok(Object.keys(body.payload).every(k=>['website','url','hostname','salt','name'].includes(k)));
    assert.doesNotMatch(options.body,/PRIVATE|card-27/);
  }
});
test('blocked delivery and invalid campaign leave controls usable',async()=>{
  const {nodes:n,sent,go}=fixture({fail:true,path:root+'beta/',search:'?utm_source=linkedin&utm_campaign=PRIVATE'});
  n.usageAllow.onclick();go('profile');n.usageChange.onclick();
  await new Promise(setImmediate);
  assert.equal(sent.length,2);
  assert.equal(sent[0].body.payload.url,root+'home?utm_source=linkedin');
});
test('actual profile code counts a completed quiz once and ignores previews',()=>{
  const {ctx,nodes:n,go,names}=fixture();
  go('profile');n.usageAllow.onclick();
  const frame=vm.createContext({parent:ctx,frameElement:null,navigator:{},addEventListener(){},ResizeObserver:class{observe(){}},
    document:{querySelector:()=>({addEventListener(){},querySelector:()=>({})}),querySelectorAll:()=>[]}});
  frame.window=frame;
  vm.runInContext(read('profiles-data.js')+'\n'+read('profile.js'),frame);
  frame.result(2,true);frame.quiz(0);
  assert.deepEqual(names(),[]);
  [0,2,5,4,0,1,0].forEach((v,j)=>frame.pick(j,v));
  frame.result(0);
  assert.deepEqual(names(),['profile-start','profile-complete']);
});
test('actual feedback code requires matching receipt and never copies message or receipt',async()=>{
  const {nodes:n,sent,inbox,names}=fixture();
  n.usageAllow.onclick();
  n.feedbackText.value='PRIVATE message';
  n.feedbackSend.dispatchEvent(new Event('click'));await new Promise(setImmediate);
  assert.deepEqual(names(),[]);
  n.feedbackSend.dispatchEvent(new Event('click'));await new Promise(setImmediate);
  assert.deepEqual(names(),['feedback-received']);
  assert.equal(inbox[0].receipt,inbox[1].receipt);
  for(const item of sent) {
    assert.ok(!item.options.body.includes(inbox[0].receipt));
    assert.ok(!item.options.body.includes('PRIVATE'));
  }
});

const preference = 'the-human-equation.analytics.v1';
function preferences(value) {
  const data = new Map(value ? [[preference,value]] : []);
  return {data,getItem:key=>data.get(key) ?? null,setItem:(key,v)=>data.set(key,v),
    removeItem:key=>data.delete(key)};
}
test('save only the choice, restore both outcomes and rotate the visit code',()=>{
  const storage=preferences(), visit=()=>fixture({storage});
  const first=visit();
  assert.equal(first.nodes.usageIntro.hidden,false);
  assert.equal(storage.data.size,0);
  first.nodes.usageDecline.onclick();
  assert.deepEqual([...storage.data],[[preference,'decline']]);
  const second=visit();
  assert.equal(second.nodes.usageIntro.hidden,true);
  assert.equal(second.sent.length,0);
  second.nodes.usageAllow.onclick();
  assert.deepEqual([...storage.data],[[preference,'allow']]);
  const third=visit();
  assert.equal(third.nodes.usageIntro.hidden,true);
  assert.equal(third.sent.length,1);
  assert.notEqual(third.sent[0].body.payload.salt,second.sent[0].body.payload.salt);
  third.nodes.usageChange.onclick();
  assert.equal(visit().sent.length,0);
  assert.deepEqual([...storage.data],[[preference,'decline']]);
});
test('privacy signals, corrupt values, blocked storage and failed writes',()=>{
  for (const privacy of [{globalPrivacyControl:true},{doNotTrack:'1'}])
    assert.equal(fixture({storage:preferences('allow'),privacy}).sent.length,0);
  const blocked=()=>{throw Error('denied')};
  for (const storage of [preferences('true'),{getItem:blocked,setItem:blocked,removeItem:blocked}]) {
    const f=fixture({storage});
    assert.equal(f.sent.length,0);
    assert.equal(f.nodes.usageIntro.hidden,false);
    f.nodes.usageAllow.onclick();
    assert.equal(f.sent.length,1);
    f.nodes.usageChange.onclick();
    assert.equal(fixture({storage}).sent.length,0);
  }
  const storage=preferences('allow');
  storage.setItem=blocked;
  fixture({storage}).nodes.usageChange.onclick();
  assert.equal(storage.data.size,0);
  storage.data.set(preference,'allow');
  storage.removeItem=blocked;
  const f=fixture({storage});
  f.nodes.usageSettings.open=true;
  f.nodes.usageChange.onclick();
  assert.equal(f.nodes.usageSettings.open,true);
  assert.match(f.nodes.usageMemory.textContent,/Clear site data/);
  f.nodes.usageDecline.onclick();
  assert.equal(f.nodes.usageSettings.open,true);
  assert.match(f.nodes.usageMemory.textContent,/Clear site data/);
  assert.ok(f.sent[0].options.signal.aborted);
});
test('another tab can withdraw or clear permission, including while away',()=>{
  const storage=preferences('allow'), f=fixture({storage});
  storage.setItem(preference,'decline');
  f.go('life');
  assert.equal(f.sent.length,1);
  assert.ok(f.sent[0].options.signal.aborted);
  storage.removeItem(preference);
  f.bus.dispatchEvent(Object.assign(new Event('storage'),{key:null}));
  assert.equal(f.nodes.usageIntro.hidden,false);
  f.nodes.usageAllow.onclick();
  f.bus.dispatchEvent(new Event('pagehide'));
  storage.setItem(preference,'decline');
  f.bus.dispatchEvent(Object.assign(new Event('pageshow'),{persisted:true}));
  assert.equal(f.nodes.usageIntro.hidden,true);
  assert.equal(f.nodes.usageState.textContent,'Off');
  assert.equal(f.sent.length,2);
});
