// Opt-in return visit. One record in this browser, written only when the visitor presses
// "Try this for a week". Nothing here is sent anywhere, including to analytics.
window.heReturn=(()=>{
const key='the-human-equation.week.v1', home=$('welcomeBack');
const said={yes:'I did it',part:'I did part of it',no:'Not this time'};
const id=(v,n)=>Number.isInteger(v)&&v>=0&&v<n;
const same=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
// The step and the two planner notes are optional.
const text=(v,max)=>v===undefined||(typeof v==='string'&&v.length<=max);
const day=d=>d.toLocaleDateString('en',{weekday:'long',day:'numeric',month:'long'});
// Storage can hold anything, so accept only a complete, well-formed record.
function validDay(value){
 if(!value)return value===undefined||value==='';
 if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value))return false;
 const parsed=new Date(value+'T12:00:00Z');
 return Number.isFinite(parsed.getTime()) && parsed.toISOString().slice(0,10)===value;
}
function load(){
 try{
  const r=JSON.parse(localStorage.getItem(key));
  const ok=r&&r.v===1&&Number.isFinite(r.at)&&Array.isArray(r.answers)&&r.answers.length===7&&r.answers.every(v=>id(v,7))
   &&Array.isArray(r.extra)&&r.extra.length<=3&&r.extra.every(v=>id(v,7))&&id(r.lead,7)&&id(r.card,28)&&(r.said===null||Object.hasOwn(said,r.said))
   &&validDay(r.on)&&text(r.step,200)&&text(r.time,110)&&text(r.keep,110);
  return ok&&!Number.isNaN(new Date(r.at).getTime())?r:null;
 }catch{return null}
}
function write(r){try{localStorage.setItem(key,JSON.stringify(r));return !!load()}catch{return false}}
// Check in on the seventh calendar day, whatever the time of day.
function due(r){const d=new Date(r.at);d.setHours(0,0,0,0);d.setDate(d.getDate()+7);return d}
const stepOf=r=>r.step||heProfiles[r.card].step;
const frame=()=>$('profileFrame').contentWindow;
function changed(){show();frame().refreshKeep?.();planner()}
function save(answers,extra,lead,card,plan={}){
 if(!withinWeek(answers,extra,plan.on))return false;
 const ok=write({v:1,at:Date.now(),answers:[...answers],extra:[...extra],lead,card,said:null,...plan});
 changed();return ok;
}
function forget(){try{localStorage.removeItem(key)}catch{/* Nothing was kept. */}changed()}
function mine(answers,extra){const r=load();return r&&same(r.answers,answers)&&same(r.extra,extra)?r:null}
function stepFor(answers,extra){const r=mine(answers,extra);return r?stepOf(r):''}
function dueFor(answers,extra){const r=mine(answers,extra);return r?day(due(r)):''}
function dateFor(a,x){return mine(a,x)?.on||''}
function withinWeek(a,x,on){
 if(!validDay(on))return false;
 if(!on)return true;
 const now=new Date();now.setHours(0,0,0,0);
 const d=new Date(on+'T12:00:00');
 return d>=now && d<due(mine(a,x)||{at:Date.now()});
}
function changeDate(a,x,on){
 const r=mine(a,x);
 if(!r||!withinWeek(a,x,on)||!write({...r,on}))return false;
 changed();return true;
}
function previous(answers,extra){
 const r=load();
 if(!r||(same(r.answers,answers)&&same(r.extra,extra)))return '';
 return 'Last time, on '+day(new Date(r.at))+', you were '+heProfiles[r.card].name+'.';
}
function calendar(){
 const r=load();if(!r)return;
 const pad=n=>String(n).padStart(2,'0'), d=due(r), date=''+d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate());
 const safe=s=>s.replace(/[\\;,]/g,'\\$&');
 // Calendar lines are limited to 75 bytes. Continue long ones with a leading space.
 const fold=s=>{let out='',size=0;for(const c of s){const n=new TextEncoder().encode(c).length;if(size+n>74){out+='\r\n ';size=1}out+=c;size+=n}return out};
 const online=location.hostname==='www.lifny.com';
 const back=online?' Check in at https://www.lifny.com/ in the same browser.':' Reopen the same Lifny preview file in this browser to check in.';
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Lifny - My Life with AI//Weekly check-in//EN','BEGIN:VEVENT',
  'UID:'+r.at+'@www.lifny.com','DTSTAMP:'+new Date().toISOString().replace(/[-:]|\.\d+/g,''),
  'DTSTART:'+date+'T090000','DTEND:'+date+'T091500','SUMMARY:How did my small change go?',
  'DESCRIPTION:'+safe(stepOf(r)+back),
  ...(online?['URL:https://www.lifny.com/']:[]),'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:How did my small change go?','TRIGGER:PT0M','END:VALARM','END:VEVENT','END:VCALENDAR'];
 brand.download(new Blob([lines.map(fold).join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'}),'check-in.ics');
}
function show(focus){
 const r=load();
 home.replaceChildren();home.hidden=!r;
 if(!r)return;
 const add=(tag,text,cls)=>{const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;home.append(e);return e};
 const open=!r.said&&Date.now()>=due(r).getTime(), step=stepOf(r);
 add('div','Welcome back','kicker');
 const title=add('h2',r.said?'You said: '+said[r.said].toLowerCase().replace(/^i /,'I ')+'.':open?'How did your week go?':'You were '+heProfiles[r.card].name+'.');
 title.id='welcomeTitle';title.tabIndex=-1;
 add('p',r.said?{yes:'What made room for it? See if your priorities still look the same.',part:'Part of it counts. See if your priorities still look the same.',no:'That tells you something too. Maybe another priority came first. See if your profile has changed.'}[r.said]:(open?'Your small change was: ':'This week you’re trying: ')+step);
 if(!r.said&&r.on)add('p','You picked '+day(new Date(r.on+'T12:00:00'))+' to try it.');
 if(!r.said&&r.time)add('p','Where you planned to find the time: '+r.time);
 if(!r.said&&r.keep)add('p','What you wanted to keep doing yourself: '+r.keep);
 if(!open&&!r.said)add('p','Come back here in this browser on '+day(due(r))+' to check in.');
 const row=add('div','','row');
 const put=(text,fn,cls)=>{const b=button(text,fn);if(cls)b.className=cls;row.append(b)};
 if(open)for(const k of Object.keys(said))put(said[k],()=>{write({...r,said:k});show(true)});
 const again=()=>put('Take the quiz again →',()=>{frame().retake?.();location.hash='profile'},r.said?'primary':'');
 const reopen=()=>put('See my last result',()=>{frame().openSaved?.(r.answers,r.extra);location.hash='profile'},!open&&!r.said?'primary':'');
 if(!open&&r.said)again();
 reopen();
 if(!open&&!r.said)again();
 put('Forget this',()=>{forget();$('main').focus({preventScroll:true})},'quiet');
 if(focus)title.focus({preventScroll:true});
}
// AI & Me: the same small change as the result page, and the same weekly record.
function advice(){
 const s=myStory(),own=s&&s.picks.includes($('goal08').value);
 if(!own)return $('idea11').textContent.replace(/^Try this — /,'').replace(/ Write down one idea below\..*$/,'');
 return heProfiles[s.card].step;
}
// Examples that suit any small change from the quiz. Other priorities keep their own.
function hints(){
 if($('goal08').disabled||!myStory()?.picks.includes($('goal08').value))return;
 $('timeHint').textContent='For example, I’ll use the first half hour after dinner on Thursday.';
 $('humanHint').textContent='For example, AI can suggest ideas, but I’ll make the final choice.';
}
function planner(focus){
 hints();
 $('whenStep').hidden=true;
 const box=$('weekKeep'),demo=$('goal08').disabled;
 $('idea11').hidden=true;$('weekStep').textContent=advice();
 box.replaceChildren();box.hidden=demo;
 if(demo)return;
 const add=(tag,value,cls,to=box)=>{const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;to.append(e);return e};
 const me=frame().current?.();
 if(!me){
  const p=add('p','Want to check in next week? '),a=add('a','Find my profile first →','',p);a.href='#profile';return;
 }
 const proposed=frame().draftDay?.()||'';
 const selected=dateFor(me.answers,me.extra)||(withinWeek(me.answers,me.extra,proposed)?proposed:'');
 $('whenStep').hidden=!selected;
 $('whenStep').textContent=selected?'Day to try it · '+day(new Date(selected+'T12:00:00')):'';
 $('note08').hidden=!!mine(me.answers,me.extra);
 const kept=mine(me.answers,me.extra),plan=()=>({on:selected,step:advice().slice(0,200),time:$('cost08').value.trim().slice(0,110),keep:$('human08').value.trim().slice(0,110)});
 const status=add('p',kept?'Kept in this browser. Check in on '+day(due(kept))+'.':'');status.setAttribute('role','status');status.tabIndex=-1;status.hidden=!kept;
 const row=add('div','','row'),put=(label,fn,cls)=>{const b=button(label,fn);if(cls)b.className=cls;row.append(b)};
 const failed=()=>{status.hidden=false;status.textContent='This browser can’t keep your plan. Save it as a picture instead.'};
 if(kept){
  put('Update my plan',()=>{if(write({...kept,...plan()})){changed();planner(true)}else failed()});
  put('Add a calendar reminder ↓',calendar,'primary');
  put('Forget this',()=>{forget();planner(true)},'quiet');
 }else put('Try this for a week →',()=>{if(save(me.answers,me.extra,me.lead,me.card,plan()))planner(true);else failed()},'primary');
 add('p','This keeps your answers, profile, chosen day and two notes in this browser until you forget them. Nothing is sent to us. Anyone using this browser could see it.','muted');
 if(focus){const target=kept?status:row.querySelector('button');target.focus({preventScroll:true})}
}
// app.js is a checksummed research input, so its planner is adjusted from here.
// The picture and My Story carry the step shown on screen instead of a second one.
const sections=checkin.summary;
checkin.summary=()=>sections().map(s=>({...s,kicker:s.kicker.replace('My seven-day check-in','My day count'),
 rows:s.rows.map(row=>row[0]==='One small change'&&myStory()?.picks.includes(s.title)?[row[0],heProfiles[myStory().card].step,row[2]]:row)}));
$('save08').onclick=()=>brand.saveImage('my-week-'+$('goal08').value.toLowerCase(),'My week',checkin.summary().filter(s=>s.title===$('goal08').value));
const label=()=>{if($('save08').textContent!=='Save this plan as a picture')$('save08').textContent='Save this plan as a picture'};
new MutationObserver(label).observe($('save08'),{childList:true,characterData:true,subtree:true});label();
$('counts11').addEventListener('input',e=>{if(!$('form08').contains(e.target))$('form08').oninput(e)});
$('goal08').addEventListener('change',()=>planner());$('demo08').addEventListener('click',()=>planner());
addEventListener('hashchange',()=>{if(location.hash==='#ai')planner()});
$('findMinutes').onclick=()=>{
 const pane=$('week').closest('details'), handle=pane.querySelector('summary');
 pane.open=true;handle.focus({preventScroll:true});handle.scrollIntoView({block:'center'});
};
show();planner();
addEventListener('storage',e=>{if(e.key===key||e.key===null){show();planner()}});
return {save,forget,dueFor,stepFor,previous,calendar,dateFor,withinWeek,changeDate};
})();
