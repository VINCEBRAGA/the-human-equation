// Opt-in return visit. One record in this browser, written only when the visitor presses
// "Try this for a week". Nothing here is sent anywhere, including to analytics.
window.heReturn=(()=>{
const key='the-human-equation.week.v1', home=$('welcomeBack');
const said={yes:'I did it',part:'I did part of it',no:'Not this time'};
const id=(v,n)=>Number.isInteger(v)&&v>=0&&v<n;
const same=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
const day=d=>d.toLocaleDateString('en',{weekday:'long',day:'numeric',month:'long'});
// Storage can hold anything, so accept only a complete, well-formed record.
function load(){
 try{
  const r=JSON.parse(localStorage.getItem(key));
  const ok=r&&r.v===1&&Number.isFinite(r.at)&&Array.isArray(r.answers)&&r.answers.length===7&&r.answers.every(v=>id(v,7))
   &&Array.isArray(r.extra)&&r.extra.length<=3&&r.extra.every(v=>id(v,7))&&id(r.lead,7)&&id(r.card,28)&&(r.said===null||Object.hasOwn(said,r.said));
  return ok&&!Number.isNaN(new Date(r.at).getTime())?r:null;
 }catch{return null}
}
function write(r){try{localStorage.setItem(key,JSON.stringify(r));return !!load()}catch{return false}}
// Check in on the seventh calendar day, whatever the time of day.
function due(r){const d=new Date(r.at);d.setHours(0,0,0,0);d.setDate(d.getDate()+7);return d}
function save(answers,extra,lead,card){
 const ok=write({v:1,at:Date.now(),answers:[...answers],extra:[...extra],lead,card,said:null});
 show();return ok;
}
function forget(){try{localStorage.removeItem(key)}catch{/* Nothing was kept. */}show()}
function dueFor(answers,extra){const r=load();return r&&same(r.answers,answers)&&same(r.extra,extra)?day(due(r)):''}
function previous(answers,extra){
 const r=load();
 if(!r||(same(r.answers,answers)&&same(r.extra,extra)))return '';
 return 'Last time, on '+day(new Date(r.at))+', you were '+heProfiles[r.lead].name+(r.lead===r.card?'':' with '+heProfiles[r.card].name+' as your blend')+'.';
}
function calendar(){
 const r=load();if(!r)return;
 const pad=n=>String(n).padStart(2,'0'), d=due(r), date=''+d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate());
 const safe=s=>s.replace(/[\\;,]/g,'\\$&');
 // Calendar lines are limited to 75 bytes. Continue long ones with a leading space.
 const fold=s=>{let out='',size=0;for(const c of s){const n=new TextEncoder().encode(c).length;if(size+n>74){out+='\r\n ';size=1}out+=c;size+=n}return out};
 const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//The Human Equation//Weekly check-in//EN','BEGIN:VEVENT',
  'UID:'+r.at+'@www.lifny.com','DTSTAMP:'+new Date().toISOString().replace(/[-:]|\.\d+/g,''),
  'DTSTART:'+date+'T090000','DTEND:'+date+'T091500','SUMMARY:How did my small change go?',
  'DESCRIPTION:'+safe(heProfiles[r.card].step+' Check in at https://www.lifny.com/ in the same browser.'),
  'URL:https://www.lifny.com/','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:How did my small change go?','TRIGGER:PT0M','END:VALARM','END:VEVENT','END:VCALENDAR'];
 brand.download(new Blob([lines.map(fold).join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'}),'check-in.ics');
}
function show(focus){
 const r=load();
 home.replaceChildren();home.hidden=!r;
 if(!r)return;
 const add=(tag,text,cls)=>{const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;home.append(e);return e};
 const open=!r.said&&Date.now()>=due(r).getTime(), step=heProfiles[r.card].step;
 add('div','Welcome back','kicker');
 const title=add('h2',r.said?'You said: '+said[r.said].toLowerCase().replace(/^i /,'I ')+'.':open?'How did your week go?':'You were '+heProfiles[r.lead].name+'.');
 title.id='welcomeTitle';title.tabIndex=-1;
 add('p',r.said?{yes:'What made room for it? See if your priorities still look the same.',part:'Part of it counts. See if your priorities still look the same.',no:'That tells you something too. Maybe another priority came first. See if your profile has changed.'}[r.said]:(open?'Your small change was: ':'This week you’re trying: ')+step);
 if(!open&&!r.said)add('p','Check in on '+day(due(r))+'.');
 const row=add('div','','row');
 const put=(text,fn,cls)=>{const b=button(text,fn);if(cls)b.className=cls;row.append(b)};
 const frame=()=>$('profileFrame').contentWindow;
 if(open)for(const k of Object.keys(said))put(said[k],()=>{write({...r,said:k});show(true)});
 const again=()=>put('Take the quiz again →',()=>{frame().retake?.();location.hash='profile'},r.said?'primary':'');
 const reopen=()=>put('See my last result',()=>{frame().openSaved?.(r.answers,r.extra);location.hash='profile'},!open&&!r.said?'primary':'');
 if(!open&&r.said)again();
 reopen();
 if(!open&&!r.said)again();
 put('Forget this',()=>{forget();$('main').focus({preventScroll:true})},'quiet');
 if(focus)title.focus({preventScroll:true});
}
show();
addEventListener('storage',e=>{if(e.key===key||e.key===null)show()});
return {save,forget,dueFor,previous,calendar};
})();
