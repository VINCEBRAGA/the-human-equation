// Run with node --test scripts/test_engagement.cjs. Synthetic, no network.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {randomUUID} = require('node:crypto');
const vm = require('node:vm');
const read = file => readFileSync(__dirname+'/../beta/'+file, 'utf8');
const html = read('index.html');
const id = '02456fda-012c-4d26-9626-be75878da9b7';
const origin = 'https://vincebraga.github.io', root = '/the-human-equation/';
function fixture({enabled=true,website=id, path=root, host=origin, privacy={}, fail=false, reply, missing,
                  search='?utm_source=linkedin&utm_campaign=he001&note=PRIVATE'}={}) {
  const nodes = {}, bus = new EventTarget(), sent = [], inbox = [];
  for (const [,key] of html.matchAll(/\bid="([^"]+)"/g)) {
    const e = nodes[key] = new EventTarget();
    Object.assign(e, {hidden:key!=='home',dataset:{},focus(){},removeAttribute(){},value:''});
  }
  Object.assign(nodes.usageSettings, {open:false, showModal(){this.open=true},close(){this.open=false}});
  nodes.usageIntro.append=()=>{};
  const panel = nodes.visitorFeedback;
  panel.dataset.inbox='https://inbox.invalid/api/feedback';
  panel.querySelector = k => nodes[k.slice(1)];
  const ctx = vm.createContext({
    URL, URLSearchParams, AbortController, crypto:{randomUUID}, navigator:privacy,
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
    assert.match(body.payload.url,/^\/the-human-equation\/(home|science|life|ai)\?utm_source=linkedin&utm_campaign=he001$/);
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
  const frame=vm.createContext({parent:ctx,frameElement:null,navigator:{},ResizeObserver:class{observe(){}},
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
