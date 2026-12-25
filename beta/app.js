const values=['Meaning','Money','Wellbeing','Connection','Growth','Freedom','Contribution'];
const people={work:{name:'Alex',story:'Alex, 38, works full time and raises a child. A promotion is possible, but evenings are already crowded. Alex wants career progress without losing family connection or recovery.',constraint:'Alex has five extra hours this week. Choose one use below. You can also compare a separate split.',choices:[['Extra work','Money, Growth','Connection, Wellbeing','Extra work could support career progress, but the promotion is uncertain.'],['Family time','Connection, Meaning','Growth, Money','Protected family time could strengthen relationships without guaranteeing improved wellbeing.'],['Learn AI skills','Growth, Freedom','Connection, Wellbeing','Learning may expand future options but requires effort now.'],['Rest and exercise','Wellbeing, Freedom','Money, Growth','Recovery may support health but leaves less time for career development.']],prompt:'If AI drafts routine reports, will Alex protect the saved time or accept more work?',research:'Explore time, productivity and the possibility that bigger batches create longer waits (Experiment 12).'},care:{name:'Sam',story:'Sam, 46, coordinates care for an older relative while working part time. Family members can help, but coordination is difficult. Sam values care and independence.',constraint:'Sam has three free hours on Saturday. Choose one use below. You can also compare a separate split.',choices:[['Coordinate care','Contribution, Connection','Freedom, Wellbeing','Planning may reduce uncertainty for the family but consumes personal time.'],['Ask family for help','Freedom, Wellbeing','Connection','Sharing responsibilities may help, but requires negotiation and reliable support.'],['Take a break','Wellbeing, Freedom','Contribution','Rest can protect capacity, provided essential care is covered.']],prompt:'Could AI organize appointments without exposing sensitive family information or replacing human contact?',research:'Explore how more contact can coexist with loneliness (Experiment 19).'},learn:{name:'Jordan',story:'Jordan, 22, is learning digital tools while studying and working shifts. AI can speed up assignments, but Jordan wants durable skills and confidence.',constraint:'Jordan has four hours to prepare for a difficult assignment.',choices:[['Practice independently','Growth, Meaning','Freedom','Independent practice may reveal gaps but take longer.'],['Use AI as a tutor','Growth, Freedom','Wellbeing','Feedback may help learning if Jordan verifies explanations and practices.'],['Delegate a first draft','Freedom','Growth, Meaning','A draft may save time but reduce practice unless Jordan actively reviews it.']],prompt:'How can Jordan use AI without losing the practice needed to develop independent skills?',research:'Explore whether faster learning means better retention (Experiment 31).'},money:{name:'Casey',story:'Casey, 31, has irregular income and limited savings. An AI subscription promises convenience, but monthly expenses already compete with emergency savings.',constraint:'Casey has $40 of discretionary money this month.',choices:[['Save the money','Money, Freedom','Growth','Savings may increase resilience but delay access to tools.'],['Try an AI subscription','Growth, Freedom','Money','A tool may help with tasks, but its value and recurring cost are uncertain.'],['Spend on social time','Connection, Meaning','Money','Social time may support relationships while reducing savings.']],prompt:'What evidence would Casey need before committing to a recurring AI fee?',research:'Explore how fees can change the distribution of modeled AI benefits (Experiment 52).'}};
const examples={work:['Write the report and check it yourself.','Ask AI for an outline. Check every claim yourself.','Let AI write the first draft. Review and correct it yourself.','Let AI produce routine reports. Step in when something looks off.','Hand off the formatting. Keep the judgment and sensitive analysis yourself.'],care:['Arrange every appointment yourself.','Ask AI for a checklist. Leave out private details.','Let AI suggest a schedule. Keep sensitive details out of it.','Automate routine reminders, with everyone’s consent. Check them regularly.','Let tools handle the logistics. Keep decisions about care with people.'],learn:['Practice and check your answers yourself.','Ask AI for hints and feedback.','Study with exercises AI creates. Check the answers against a trusted source.','Let AI set your practice and give feedback throughout.','Use AI for feedback. Practice alone when you need to master something.'],money:['Track your spending by hand.','Ask AI to explain budget categories, using made-up numbers.','Let AI draft the budget. Check every figure yourself.','Let AI sort routine spending. Keep account details private.','Let AI organize the numbers. Check them, and make the spending decisions yourself.']};
const policy=['Human-led','AI-Enabled','AI-First','AI-Native','Adaptive'];let person='work',selected=[],decision=null;const notes={},decided={};const $=id=>document.getElementById(id);function button(text,fn){let b=document.createElement('button');b.type='button';b.textContent=text;b.addEventListener('click',fn);return b}let fromProfile='';function forgetProfile(){if(fromProfile&&fromProfile===selected.join()){selected=[];render()}fromProfile='';checkin.forget();weekly.forget()}
function applyPriorities(next){if(!next.length||next.length>2||!next.every(v=>values.includes(v)))return;selected=next.slice();fromProfile=selected.join();render();location.hash='life'}
const checkin=(()=>{
// One observable habit and one AI use per priority, measured separately.
const guide={
Connection:['An uninterrupted conversation or meal','AI helped with plans or messages','Ask AI to group errands before dinner. Put the phone away for the meal.','A polished reply can replace a call you both needed.','Make the invitation in your own words.','Make room for one more shared meal','I’ll skip a late email check and close my laptop at six.'],
Money:['A deliberate check of spending or savings','AI helped organize a budget or compare costs','Use a fictional list to practice grouping expenses. Check your own totals privately.','A convincing estimate can hide a fee or leave out a bill.','Check the source numbers and decide what to buy yourself.','Review spending at a regular time','I’ll swap ten minutes of browsing for a budget check.'],
Wellbeing:['A real break away from screens','AI helped simplify a routine or chore','Ask for a short list of chores that can wait. Take a walk before opening another app.','An efficient schedule can fill every minute you meant to leave empty.','Keep one break free of reminders and tracking.','Give yourself a screen-free break','I’ll leave one nonessential chore until tomorrow.'],
Growth:['Practice without hints or an answer key','AI gave a lesson, feedback or a solution','Try the problem first. Then ask for one hint and repeat it unaided.','A quick answer can feel like understanding until you try alone.','Do the first attempt and final explanation yourself.','Practice a skill on your own','I’ll trade one tutorial for a practice session.'],
Freedom:['A block of time you could spend however you liked','AI organized tasks or planned a schedule','Ask for two ways to group errands. Leave the space between them unbooked.','More organization can turn your free afternoon into another checklist.','Decide what to do with the open time on the day.','Leave part of the day open','I’ll turn down one optional meeting.'],
Meaning:['Time spent on a project you care about','AI helped with a personal project','Let AI sort a list of topics. Write the part you care about in your own voice.','Finishing faster can remove the part you enjoyed making.','Keep the most personal part of the work yours.','Spend time making something you care about','I’ll swap a scrolling break for a page of writing.'],
Contribution:['Time giving someone practical help','AI helped organize a favor or volunteer work','Ask AI for a checklist. Ask the person what would actually help before using it.','Planning more favors can leave less energy to follow through.','Choose one promise you can keep and show up in person.','Show up for someone','I’ll set aside part of Saturday and move a nonurgent errand.']
}
const keys=Object.keys(guide), periods=['Last week','My target','Next week'], data={},sample=['2','5','4','6','3','3'],fields=['cost08','human08']
let goal=keys[0],demo=false,picks=[],manual=false,chosen=false
const fresh=()=>Array(8).fill('')
const state=()=>demo?[...sample,guide.Connection[6],guide.Connection[4]]:(data[goal]??=fresh())
const key=()=>demo?'Connection':keys.find(k=>k===goal)||keys[0]
$('goal08').innerHTML=keys.map(k=>'<option>'+k+'</option>').join('')
function load(){
 const k=key(),g=guide[k],s=state()
 $('goal08').value=k;$('goal08').disabled=demo
 $('demo08').textContent=demo?'Back to my week':'See an example'
 $('from08').textContent=demo?'This is an example. Your own entries are safe.':picks.length?'Your priorities: '+picks.join(' and ')+'. Plan one at a time.':'More AI, less AI or none at all. Refreshing clears your entries.'
 $('form08').hidden=demo;$('save08').hidden=demo;$('note08').hidden=demo
 $('entry08').innerHTML=g.slice(0,2).map((t,r)=>'<fieldset><legend>'+t+'</legend><div class="trio">'+periods.map((p,j)=>'<label>'+p+'<select id="day08'+(r*3+j)+'"><option value="">Unsure</option>'+Array.from({length:8},(_,d)=>'<option value="'+d+'">'+d+(d===1?' day':' days')+'</option>').join('')+'</select></label>').join('')+'</div></fieldset>').join('')
 s.slice(0,6).forEach((v,i)=>$('day08'+i).value=v)
 fields.forEach((id,j)=>{$(id).value=s[j+6];$(j?'humanHint':'timeHint').textContent='For example, '+g[6-j*2]})
 render()
}
const days=x=>x===''?'Not set':Number(x)+(+x===1?' day':' days')
function gap(a,t){return a===''||t===''?'add both numbers to compare':+a===+t?'On target':days(Math.abs(t-a))+(a<t?' below target':' above target')}
function chart(g,s){
 return g.slice(0,2).map((name,r)=>{
 let a=s.slice(r*3,r*3+3)
 return '<div class="metric08"><div class="eyebrow">'+(r?'AI use':'Life priority')+'</div><h3>'+name+'</h3>'+periods.map((p,j)=>'<div class="strip08"><span>'+p+'</span><div aria-hidden="true"><i style="width:'+((+a[j]||0)*100/7)+'%"></i></div><strong>'+days(a[j])+'</strong></div>').join('')+'<p>Last week · '+gap(a[0],a[1])+'</p></div>'}).join('')
}
function report(k,s){
 let g=guide[k],a=s.slice(0,6),[now,want,next,use,limit,plan]=a
 let complete=a.every(v=>v!=='')
 let abstain=use==='0'&&limit==='0'&&plan==='0'
 let warning= !complete?'This is a partial check-in. You can download a draft or complete all six counts for a full comparison.':abstain?(now<want?'You kept your week AI-free. Your personal goal fell short by '+days(+want-+now)+'. What got in the way?':'You met your goal without AI. What helped you make time for it?'):use==='0'&&now<want?'You used no AI last week. Consider one change to your routine that could help you reach your goal.':now<want&&use>=limit?'You already used AI as often as you wanted or more, yet your personal goal fell short. Try changing what AI handles before adding another AI day.':now>=want&&use<limit?'Your personal goal was met with fewer AI days than planned. Is there a reason to add more?':now<want?'Your personal goal fell short. Try one small change and see whether the activity itself happens more often.':use>limit?'You met your personal goal but went past your preferred AI use. Choose a task to do yourself.':'You met your personal goal. Consider what helped you keep it.'
 let outlook=!complete?'':(plan>use&&next<=now?'You plan more AI days without adding a day for your priority. ':plan<use&&next>now?'Your plan makes room for more of what matters with fewer AI days. ':'')+'Next week’s personal goal is '+gap(next,want).toLowerCase()+'. Your AI use would be '+gap(plan,limit).toLowerCase()+'.'
 return [k+(complete?' · Days per week':' · Partial check-in · Days per week'),...g.slice(0,2).map((n,r)=>n+' — '+periods.map((p,j)=>p+' '+days(s[3*r+j])).join(', ')+'. Last week · '+gap(s[3*r],s[3*r+1])+'.'),warning,outlook,'Watch for this — '+(plan==='0'?'What might you need to set aside to protect that time?':g[3]),(plan==='0'?'Try a week without AI. '+g[5]+'.':plan===''?'One possibility — '+g[5]+'.':g[2]),'Time comes from — '+(s[6]||'Still to decide'),'Keep human — '+(s[7]||g[4]),'After seven days, count again. Did the change help, and what did it cost?']
}
function render(){
 let k=key(),g=guide[k],s=state(),r=report(k,s)
 let today=s[0]!==''&&s[3]!==''?g[0]+' on '+days(s[0])+'. '+g[1]+' on '+days(s[3])+'. ':''
 let tomorrow=s[2]!==''&&s[5]!==''?'Your plan gives '+days(s[2])+' to '+k.toLowerCase()+' and uses AI for it on '+days(s[5])+'. ':''
 $('idea11').textContent='Try this — '+g[5]+'. Write down one idea below. You can skip the day counts.'
 $('board08').hidden=!s.slice(0,6).some(Boolean)
 $('read08').hidden=!demo&&!s.some(Boolean)
 $('board08').innerHTML='<h2 class="sr">'+(demo?'Example week':'My comparison')+'</h2><div class="top08"><small>'+(demo?'Illustrative example':'My check-in')+' · '+k+' · Days per week</small><div class="pair08">'+chart(g,s)+'</div><small>Last week is self-reported. Next week is a plan. These counts cannot establish whether AI caused a change.</small></div>'
 $('read08').innerHTML='<div class="pair08"><div class="card"><h3>Life today</h3><p>'+today+r[3]+'</p></div><div class="card"><h3>Life tomorrow</h3><p>'+tomorrow+(r[4]||'Enter next week’s plan and the other counts to see what would change.')+'</p></div></div><div class="guard08"><b>What would you like to protect?</b><p>'+r[5].replace('Watch for this — ','')+'</p><b>Try this for a week</b><p>'+r[6]+'</p><p id="time08"></p><p id="protect08"></p><p>'+r[9]+'</p></div>'
 $('read08').firstElementChild.hidden=s.slice(0,6).includes('')
 $('time08').textContent=r[7];$('protect08').textContent=r[8]
 $('save08').disabled=demo||!s.some(x=>x!=='')
 $('save08').textContent=!demo&&s.some(x=>x!=='')&&s.slice(0,6).includes('')?'Save partial check-in':'Save my check-in'
 const completed=s.slice(0,6).filter(v=>v!=='').length
 const progress=demo||!completed?'':completed+' of 6 counts entered. '+(completed===6?'Your comparison is below.':'')
 if($('countProgress').textContent!==progress)$('countProgress').textContent=progress
 $('countProgress').hidden=demo
 $('note08').textContent=demo?'Return to your week to save your own check-in.':$('save08').disabled?'Add a note or a count to save your week.':'Save a copy before you refresh or close this page. It includes your notes.'
}
$('goal08').onchange=e=>{goal=e.target.value;manual=true;load()}
$('demo08').onclick=()=>{demo=!demo;load();if(!demo)$('goal08').focus()}
$('form08').oninput=()=>{if(demo)return;let a=state();for(let i=0;i<6;i++)a[i]=$('day08'+i).value;fields.forEach((id,j)=>a[6+j]=$(id).value.trim());render()}
function section(k){
 const s=data[k],g=guide[k],mine=[['Where the time comes from',s[6]],['What I’ll keep human',s[7]]]
 if(!s.slice(0,6).some(Boolean))return {kicker:'My week',title:k,rows:[...mine,['One small change',g[5]+'.','gain'],['After a week','What felt worth keeping?']]}
 const r=report(k,s),full=!s.slice(0,6).includes(''),week=o=>periods.map((p,j)=>p+': '+days(s[o+j])).join('\n')
 return {kicker:full?'My seven-day check-in':'My seven-day check-in · Partial',title:k,rows:[[g[0],week(0)],[g[1],week(3)],['What stands out',full?(r[3]+' '+r[4]).trim():''],['Watch for this',r[5].replace('Watch for this — ',''),'cost'],['Try this for a week',r[6],'gain'],...mine,['After seven days',r[9]]]}
}
function summary(){return keys.filter(k=>data[k]?.some(v=>v!=='')).map(section)}
$('save08').onclick=()=>brand.saveImage('my-week-'+goal.toLowerCase(),'My week',[section(goal)])
load()
return {summary,forget(){picks=[];chosen=false;if(!Object.values(data).some(a=>a.some(Boolean))){manual=false;goal=keys[0]}load()},
visit(story){
 $('storyHint').textContent=story?'Your profile today is '+story.name+'. You can start with '+story.picks[0]+' or choose another priority.':'Pick one priority. You decide whether AI has a role.'
 if(!chosen)picks=story?story.picks.slice():[]
 if(!manual&&!demo&&!Object.values(data).some(a=>a.some(Boolean)))goal=picks[0]||keys[0]
 load()
},select(a){manual=true;chosen=true;picks=a.slice();goal=a[0];demo=false;load()}}
})()

const weekly=(()=>{
const tasks=['Reports and email','Family scheduling','Learning a skill','Household budgeting']
const keys=['work','care','learn','money']
const protect=['Read the final draft and check names and figures.','Ask people what works for them before booking anything.','Try the problem yourself before asking for a hint.','Check the totals against the original records yourself.']
const aims={Meaning:'Work on a project you’d care about even if nobody saw it.',Connection:'Call someone you keep meaning to see.',Wellbeing:'Take a walk without your phone.',Growth:'Practice a skill without hints.',Freedom:'Leave a space in the calendar and decide on the day.',Money:'Set aside time to review a recurring expense.',Contribution:'Give someone a hand with a job they’ve been putting off.'}
const options=a=>a.map((v,i)=>'<option value="'+i+'">'+v+'</option>').join('')
let lines=[],rows=[],title='',source='',touched=false
$('jobs').innerHTML=tasks.map((t,i)=>`<article><h3>${t}</h3><label>How will I tackle it?<select id="approach${i}">${options(policy)}</select></label><p id="idea${i}"></p><div class="grid">${['Minutes now','Minutes saved before checks','Setup and review minutes'].map((name,j)=>`<label>${name}<input aria-label="${t} — ${name}" type="number" min="0" max="10080" step="1" value="0" id="num${i}${j}"></label>`).join('')}</div><strong id="delta${i}"></strong></article>`).join('')
const one=$('focusOne'),two=$('focusTwo'),split=$('split')
one.innerHTML=two.innerHTML=options(values)
const time=m=>m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+m%60+' min':'')
function fill(i,method,a,b,c){
 $('approach'+i).value=method
 ;[a,b,c].forEach((x,j)=>$('num'+i+j).value=x)
}
function presets(sample){
 tasks.forEach((_,i)=>fill(i,...(sample?[[2,240,100,35],[4,90,40,10],[1,120,20,25],[0,60,0,0]][i]:[0,0,0,0])))
 source=sample?'Example week':'Your week';touched=true;update()
}
function update(){
 let total=0,gross=0,check=0,valid=true,best=-Infinity,pick=-1
 lines=[source||'Your week'];rows=[]
 tasks.forEach((t,i)=>{
 const m=+$('approach'+i).value
 $('idea'+i).textContent=examples[keys[i]][m]
 let [a,b,c]=[0,1,2].map(j=>{
 let el=$('num'+i+j);el.disabled=j>0&&!m
 return el.disabled?0:el.value===''?NaN:Number(el.value)})
 let ok=[a,b,c].every(x=>Number.isInteger(x)&&x>=0&&x<=10080)&&b<=a
 let net=b-c
 $('delta'+i).textContent=!ok?'Enter whole minutes from 0 to 10,080. Savings cannot exceed the original time.':net<0?time(-net)+' extra work':time(net)+' back'
 if(!ok)valid=false
 if(m&&a&&net>best){best=net;pick=i}
 total+=a;gross+=b;check+=c
 if(a||c)lines.push(t+' · '+policy[m]+' · '+a+' min now, '+b+' saved, '+c+' review. '+examples[keys[i]][m])
 if(a||c)rows.push([t,time(a)+' now'+(m?', about '+time(b)+' saved and '+time(c)+' to set up and check':'')+'. '+examples[keys[i]][m]])
 })
 const net=gross-check,x=values[+one.value],y=values[+two.value],share=+split.value
 split.disabled=x===y||net<=0||!valid
 $('splitLabel').textContent=x===y?'All available time goes to '+x:share+'% for '+x+' · '+(100-share)+'% for '+y
 let error=!valid?'Check the time entries above.':Math.max(total,total-net)>10080?'A week has only 10,080 minutes. Check for overlapping tasks.':''
 title=error||(!total&&!check?'Start with one task or try the example.':net<0?time(-net)+' more work each week':net===0?'No time gained this week':time(net)+' back each week')
 let detail=error?'':time(gross)+' saved before checks, less '+time(check)+' for setup and review. '+(net>0?'At the same pace for 52 weeks, that’s '+time(net*52)+' in a year.':'')
 $('balance').innerHTML='<small>'+(source||'Your week')+'</small><h2>'+title+'</h2>'+detail
 let n=x===y?net:Math.round(net*share/100)
 let uses=error||net<=0?[]:[[x,n],[y,net-n]].filter(a=>a[1]>0).map(([v,z])=>v+' · '+time(z)+' — '+aims[v])
 $('uses').innerHTML=uses.length?uses.map(u=>'<p>'+u+'</p>').join(''):'<p>Only spare minutes can be allocated.</p>'
 let trial=error||(pick<0?'Keep your current routine or pick one task to try with AI.':best<=0?'Your estimates favor doing this yourself for speed. Test AI only if you see another benefit.':'Start with '+tasks[pick].toLowerCase()+'. '+examples[keys[pick]][+$('approach'+pick).value]+' '+protect[pick])
 $('experiment').textContent=trial
 $('saveWeek').disabled=!!error||!total
 lines.push(title,detail,...uses,trial)
 rows.push(['How it adds up',detail],...uses.map(u=>{let [a,b]=u.split(' — ');return [a,b,'gain']}),['Where to start',trial],['When I’ll try it',$('whenTry').value.trim()],['What I’ll keep human',$('keepMine').value.trim()])
 for(let id of ['whenTry','keepMine'])if($(id).value.trim())lines.push((id==='whenTry'?'When — ':'Keep human — ')+$(id).value.trim())
 if(error){lines=[error];rows=[]}
}
function priorities(a){picked=true;checkin.select(a);
 one.value=values.indexOf(a[0]);two.value=values.indexOf(a[1]||a[0])
 $('why').textContent='You picked '+a.join(' and ')+'. What could you hand off to make more room for that? You can change your priorities below.'
 update();location.hash='ai'
}
one.value=values.indexOf('Connection');two.value=values.indexOf('Wellbeing')
let picked=false,suggested=false
const prompt='Choose your priorities below or bring them over from My Profile.'
function suggest(a){if(touched||source||picked)return;suggested=true;one.value=values.indexOf(a[0]);two.value=values.indexOf(a[1]||a[0]);update()}
function forget(){
 if(picked||suggested){one.value=values.indexOf('Connection');two.value=values.indexOf('Wellbeing');update()}
 picked=suggested=false;$('why').textContent=prompt
}
$('why').textContent=prompt
for(const select of [one,two])select.addEventListener('input',()=>{picked=suggested=false;$('why').textContent=prompt})
$('week').addEventListener('input',e=>{touched=true;if(e.target.closest('#jobs'))source='Your estimates';update()})
$('sample').onclick=()=>{if(!touched||confirm('Replace the time estimates with an example? Cancel to keep your entries.'))presets(true)};$('wipe').onclick=()=>presets(false)
const section=()=>({kicker:'My AI week · '+(source||'Your week'),title,rows})
$('saveWeek').onclick=()=>brand.saveImage('my-ai-week','My AI week',[section()])
update()
return {priorities,suggest,forget,summary:()=>touched&&rows.some(r=>r[1])&&!$('saveWeek').disabled?[section()]:[]}
})()
window.startWeek=weekly.priorities

function route(event){
 let v=location.hash.slice(1), match=/^experiment-([1-9]|[1-4][0-9]|5[0-2])$/.exec(v)
 if(/^card-([1-9]|1\d|2[0-8])$/.test(v)){
  const id=Number(v.slice(5))-1,hash=location.hash;
  v='profiles';
  const revealCard=()=>requestAnimationFrame(()=>{if(location.hash===hash)openCardShare(id)});
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',revealCard,{once:true});
  else revealCard();
 }
 if(match){
  v='science';$('researchSearch').value=match[1]
  if($('researchSearch').oninput)$('researchSearch').oninput()
  requestAnimationFrame(()=>{if(location.hash==='#'+match[0]){$('researchSearch').focus();$('researchSearch').scrollIntoView({block:'center'})}})
 }
 if(!['home','profile','profiles','life','ai','science','summary'].includes(v))v='home';document.querySelectorAll('.view').forEach(e=>{e.hidden=e.id!==v;e.inert=e.hidden});document.querySelectorAll('#links a').forEach(a=>{if(a.hash==='#'+v)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});if(v==='summary')showDiscovery();
 if(v==='ai'){checkin.visit(myStory());if(myStory())weekly.suggest(myStory().picks)}
 fillArt();
 const first=$(v).querySelector('h1');
 $('main').setAttribute('aria-label',v==='profile'?'My profile':(first?.innerText||v).replace(/\s+/g,' ').trim());document.title=({life:'Explore Possibilities | ',profile:'My Profile | ',profiles:'Meet the Profiles | ',ai:'AI & Me | ',science:'The Science | ',summary:'My Story | '}[v]||'')+'The Human Equation';window.scrollTo(0,0);
 const maybeFocus=()=>{if(!$('profile').hidden){
  const q=$('profileFrame').contentDocument?.querySelector('main h1');if(q){q.tabIndex=-1;q.focus({preventScroll:true});return}
 }
 if(event || (location.hash && v!=='home')) $('main').focus({preventScroll:true})};
 maybeFocus()}window.addEventListener('hashchange',route);document.querySelector('a[href="#main"]').addEventListener('click',e=>{e.preventDefault();$('main').focus();$('main').scrollIntoView()});
values.forEach(v=>$('homeValues').append(button(v,()=>{if(!selected.includes(v)){if(selected.length===3){render();$('priorityStatus').textContent='Three selected. Deselect a priority before adding '+v+'.';location.hash='life';return}selected.push(v)}render();location.hash='life'})));
function render(){let p=people[person];$('people').replaceChildren();Object.entries(people).forEach(([k,x])=>{let b=button(x.name,()=>{notes[person]=$('reflection').value;decided[person]=decision;person=k;$('reflection').value=notes[k]||'';decision=decided[k]??null;$('activity').value=k;renderAI();render();$('people').querySelectorAll('button')[Object.keys(people).indexOf(k)].focus()});b.setAttribute('aria-pressed',String(k===person));let n=Object.keys(people).indexOf(k),skin=['#c47b4d','#8a5038','#e4a47d','#ad6845'][n];
b.innerHTML=`<svg aria-hidden="true" viewBox="0 0 80 80"><circle cx="40" cy="40" r="39" fill="#EFE6D6"/><circle cx="40" cy="33" r="${[23,21,25,22][n]}" fill="${n===1?'#676457':'#183636'}"/><path fill="${['#C1A16D','#8DAB98','#7A5F33','#4F7164'][n]}" d="M12 66Q40 33 68 66Q40 92 12 66"/><ellipse cx="40" cy="37" rx="17" ry="20" fill="${skin}"/><path fill="${n===1?'#676457':'#183636'}" d="M21 34Q21 7 45 13Q61 15 58 34L${[45,34,54,28][n]} 23Z"/><path stroke="#232727" stroke-width="3" d="M34 35v3m12-3v3"/><path stroke="#522e28" fill="none" d="M36 45q4 4 9 0"/></svg><strong>${x.name}, ${x.story.split(', ')[1]}</strong><small>${['Career or family time?','Care or paid work?','Study or work shifts?','Is AI worth the cost?'][n]}</small>`;
$('people').append(b)});$('story').textContent=p.story;$('priorities').replaceChildren();values.forEach(v=>{let b=button(v,()=>{if(selected.includes(v))selected=selected.filter(x=>x!==v);else if(selected.length<3)selected.push(v);else{$('priorityStatus').textContent='Three selected. Deselect a priority before adding another.';return}render();$('priorities').querySelectorAll('button')[values.indexOf(v)].focus()});b.setAttribute('aria-pressed',String(selected.includes(v)));$('priorities').append(b)});$('priorityStatus').textContent=selected.length+' of 3 priorities selected'+(selected.length?': '+selected.join(', '):'.');$('constraint').textContent=p.constraint;$('decisions').replaceChildren();p.choices.forEach((c,i)=>{let l=document.createElement('label'),r=document.createElement('input');r.type='radio';r.name='decision';r.checked=decision===i;r.addEventListener('change',()=>{decision=i;renderResult()});l.append(r,' '+c[0]);$('decisions').append(l)});renderResult();renderAllocation()}
const plans={},saved={},extras={};
function matchText(gains,costs){
 const up=selected.filter(x=>gains.includes(x)),down=selected.filter(x=>costs.includes(x)),list=a=>new Intl.ListFormat('en').format(a.map(x=>x.toLowerCase()));
 if(!up.length&&!down.length)return 'This choice doesn’t speak directly to the priorities you picked. What might it leave out?';
 return 'Of the priorities you picked, this choice '+[up.length?'may support '+list(up):'',down.length?'could compete with '+list(down):''].filter(Boolean).join(' and ')+'.';
}
function renderResult(){let p=people[person];$('result').hidden=decision===null&&!plan().some(Number);if(decision===null){$('resultTitle').textContent='Your split for '+p.name;$('trade').textContent='You shared the time or money between several options. What did you find hardest to cut? You can also pick one decision above.';$('aiPrompt').textContent=p.prompt;$('sciencePrompt').textContent=p.research;return;}let c=p.choices[decision];$('resultTitle').textContent=c[0];$('trade').replaceChildren();let gains=c[1].split(', '),costs=c[2].split(', ');[c[3],'What you may strengthen — '+c[1],'What you may give up — '+c[2],selected.length?matchText(gains,costs):'Choose priorities above to see how they sit with this decision.'].forEach(t=>{let e=document.createElement('p');e.textContent=t;$('trade').append(e)});$('aiPrompt').textContent=p.prompt;$('sciencePrompt').textContent=p.research}
function renderAI(){$('policies').replaceChildren();policy.forEach((p,i)=>{let a=document.createElement('article');a.className='card';let h=document.createElement('h3'),t=document.createElement('p');let tag=document.createElement('small');tag.textContent=p;a.append(tag);h.textContent=['I do it myself','AI helps me','AI starts, I review','AI handles the routine','I choose what to delegate'][i];t.textContent=examples[$('activity').value][i];a.append(h,t);$('policies').append(a)})}$('activity').addEventListener('change',renderAI);
[['Time and productivity','Can bigger batches create longer waits?',12],['Relationships','Can more contact coexist with loneliness?',19],['Learning','Does faster learning mean better retention?',31],['AI costs','Can a majority benefit while the average falls?',52]].forEach(([t,q,n])=>{let a=document.createElement('article');a.className='card';let h=document.createElement('h3'),p=document.createElement('p'),l=document.createElement('a');h.textContent=t;p.textContent=q;l.textContent='Experiment '+n+' →';l.href='#experiment-'+n;a.append(h,p,l);$('topics').append(a)});
const budgets={work:[5,1,'hours',2],care:[3,1,'hours',1],learn:[4,1,'hours',1],money:[40,5,'dollars',0]};

function amount(n,k=person){const u=budgets[k][2],m=Math.abs(n);return (n<0?'−':'')+(u==='dollars'?'$'+m:m+' '+(m===1?u.slice(0,-1):u))}
function plan(k=person){return plans[k]??=people[k].choices.map(()=>0)}
function limit(k=person){let b=budgets[k];return b[0]+(extras[k]?b[3]:0)}
function renderAllocation(){let b=budgets[person],a=plan(),sum=a.reduce((x,y)=>x+y,0);$('exportPlan').disabled=!sum;$('budgetStatus').textContent=amount(sum)+' of '+amount(limit())+' shared out. '+amount(limit()-sum)+' left.';$('extra').checked=!!extras[person];$('extra').disabled=!b[3];$('extraInfo').textContent=b[3]?'Assume AI frees up '+amount(b[3])+' more. This is a what-if, not a measured effect.':'No monetary savings assumed; AI fees may instead consume money.';let root=$('allocation');root.replaceChildren();people[person].choices.forEach((c,i)=>{let row=document.createElement('div');row.className='row';row.style.margin='10px 0';let label=document.createElement('strong');label.style.flex='1';label.textContent=c[0];let minus=button('−',()=>changeAllocation(i,-b[1],'minus')),plus=button('+',()=>changeAllocation(i,b[1],'plus'));minus.id='minus'+i;plus.id='plus'+i;minus.setAttribute('aria-label','Reduce '+c[0]);plus.setAttribute('aria-label','Increase '+c[0]);minus.disabled=a[i]===0;plus.disabled=sum+b[1]>limit();let shown=document.createElement('span');shown.textContent=amount(a[i]);row.append(label,minus,shown,plus);root.append(row)});$('allocationTrade').replaceChildren();let active=people[person].choices.filter((c,i)=>a[i]>0);let text=document.createElement('p');text.textContent=active.length?'Potentially supported values: '+[...new Set(active.flatMap(c=>c[1].split(', ')))].join(', ')+'. These are qualitative associations, not outcome scores.':'Allocate resources to explore potential trade-offs.';$('allocationTrade').append(text);people[person].choices.forEach((c,i)=>{let t=document.createElement('p');t.textContent=a[i]?c[0]+': '+c[3]+' Potential competing values: '+c[2]+'.':'No additional resources allocated to '+c[0]+'.';$('allocationTrade').append(t)});$('comparison').textContent=saved[person]?'Change from saved plan: '+people[person].choices.map((c,i)=>c[0]+': '+(a[i]-saved[person][i]>0?'+':'')+amount(a[i]-saved[person][i])).join('; '):'Save an allocation to compare alternatives.';}
function changeAllocation(i,delta,focus){let a=plan();if(a[i]+delta<0||a.reduce((x,y)=>x+y,0)+delta>limit())return;a[i]+=delta;renderAllocation();renderResult();let target=$(focus+i);if(target.disabled)target=$((focus==='plus'?'minus':'plus')+i);target.focus()}
$('extra').onchange=()=>{if(!$('extra').checked&&plan().reduce((x,y)=>x+y,0)>budgets[person][0]){$('extra').checked=true;$('extraInfo').textContent='Reduce your allocation to the original budget before removing the hypothetical gain.';return}extras[person]=$('extra').checked;renderAllocation()};$('savePlan').onclick=()=>{saved[person]=[...plan()];renderAllocation()};$('clearPlan').onclick=()=>{delete plans[person];renderAllocation();renderResult()};$('exportPlan').onclick=()=>brand.saveImage('allocation','A plan for '+people[person].name,[allocationSection()]);
$('reset').onclick=()=>{selected=[];decision=null;delete plans[person];delete saved[person];delete extras[person];delete notes[person];delete decided[person];$('reflection').value='';render();$('people').querySelector('button').focus()};$('export').onclick=()=>brand.saveImage('reflection','My reflection',[storySection()]);

const researchTitles=["Same circumstances, different weighted value", "Uncertainty in ten-year wealth within each life", "Money sensitivity depends on the utility function", "Largest weight versus largest independent-input variance share", "Weakest dimension versus best feasible gain", "Best goal count with equal effort and 0.08 overhead", "Number of nondominated policies per person", "Gain from targeted versus equal effort", "Daily learning, social and leisure time", "Where released time is allocated", "Practice ranking changes with assessment timing", "Batch size and mean delay", "Setup costs spread over repeated use", "Time released during technology outages", "Preferred split of one discretionary hour", "Digital capability by resource quartile", "Sampled network betweenness from 100 sources", "Reach across repeated diffusion trials", "More contact and a larger modeled shortfall", "Nearest profile versus random compatibility", "When two improvements interact", "How much of the remaining network stays connected?", "Distance from the average profile across 14 characteristics", "Confidence minus accuracy by person", "AI-Native minus Human-led independent skill", "Time saved with increased setup and verification effort", "Experience and time to adapt", "Top priority after one change in weights", "Outage proxy scores below Human-led", "Weakest skill among maximizers, including ties", "Learning and retention endpoints", "Independent and assisted capability over time", "Capability abundance under fixed demand", "Who scored higher on both skill proxies?", "At least one occupation within a skill gap", "Tenth-percentile payoff with independent demand shocks", "Losses on unsuccessful decisions", "Calibration of all generated forecasts", "Prior belief versus updated belief", "Average reward in the original run", "Stopping rule versus accepting immediately", "Value of being able to decline", "Four prediction rules on held-out people", "Best net offer minus search cost", "Privacy valuation changes modeled choices", "Top achievers below median satisfaction proxy", "Utility lost by targeting money alone", "Net utility change from resource transfers", "When average preferences disagree", "Time forgone under a privacy boundary", "How many modes minimized time across four activities?", "V1 Adaptive minus Human-led at reference fees after ten years"];let researchData={"10": [["Learning", "Social", "Leisure"], [26.81787683477073, 26.81787683477073, 22.986751572660623], "Minutes per day", "V4 AI-First year 10; allocation shares imposed by model, not observed choices"], "49": [["Different", "Same"], [82.9, 17.1], "Percent of people", "science-batch3/results.csv; Agent uses population average weights; hypothetical equal increments"], "51": [["AI-Enabled", "AI-First", "AI-Native", "Adaptive", "Human-led"], [5.322222222222222, 25.34444444444445, 7.622222222222222, 41.455555555555556, 20.255555555555553], "Percent of 9,000 matched cases", "Integrated simulation; ex-post best policy, not a deployable choice rule; ties resolved alphabetically; distinct from original time-only optimization"], "15": [["0.00 to 6.25", "6.25 to 12.50", "12.50 to 18.75", "18.75 to 25.00", "25.00 to 31.25", "31.25 to 37.50", "37.50 to 43.75", "43.75 to 50.00", "50.00 to 56.25", "56.25 to 62.50", "62.50 to 68.75", "68.75 to 75.00", "75.00 to 81.25", "81.25 to 87.50", "87.50 to 93.75", "93.75 to 100.00"], [262, 92, 76, 57, 50, 47, 34, 46, 50, 30, 31, 36, 41, 32, 42, 74], "Count; bins in Percent allocated to productive activity", "Recalculated batch 5 two-use schedule; assumed square-root returns"], "25": [["-6.77 to -5.87", "-5.87 to -4.97", "-4.97 to -4.07", "-4.07 to -3.17", "-3.17 to -2.27", "-2.27 to -1.37", "-1.37 to -0.47", "-0.47 to 0.43", "0.43 to 1.32", "1.32 to 2.22", "2.22 to 3.12", "3.12 to 4.02", "4.02 to 4.92", "4.92 to 5.82", "5.82 to 6.72", "6.72 to 7.62"], [2, 4, 10, 29, 55, 68, 140, 359, 162, 72, 42, 24, 14, 12, 3, 4], "Count; bins in percentage points", "V4 annual_activity, month 120; matched people"]};
const chartQuestions=["How can identical circumstances have different value?", "How wide is the range of modeled savings?", "Does the health comparison hold savings fixed?", "Which outcome drives variation?", "Is the weakest area always the best one to improve?", "Does equal effort change the best number of goals?", "Can several futures be equally defensible?", "How do two ways of averaging gains differ?", "How much time goes to learning, social activity and leisure?", "Where does saved time go?", "Which schedule leads at each assessment?", "Can bigger batches create longer waits?", "When does automation cost time?", "What happens during an outage?", "How would you split one spare hour?", "How does digital capability vary by resource group?", "Does sampling change the top network intermediaries?", "How far can an opportunity spread?", "Can contact rise alongside a larger contact shortfall?", "How does the matching rule change compatibility scores?", "Can a score ceiling reverse an interaction?", "What happens when a network loses its best-connected people?", "How close is each fictional person to the average?", "How does forecast confidence compare with accuracy?", "Can the same AI have opposite effects?", "When does saving time add modeled effort?", "Does experience accelerate adaptation?", "How often does changing the weights once switch the top priority?", "How does fallback affect scores during an outage?", "When is the weakest skill the unique best choice?", "Does faster learning mean better retention?", "What can you do without assistance?", "What does an inverse pricing rule imply?", "How often did one person lead on both skill proxies?", "How does the skill-gap cutoff change matches?", "How does shared demand risk change portfolio rankings?", "What losses did we assume for a wrong decision?", "Which forecast has the lowest held-out Brier score?", "How much does evidence change beliefs?", "How much does exploration change average reward?", "When should you stop searching?", "What is the immediate payoff from refusing an offer?", "Can a simple rule compete?", "Does searching more pay off?", "What would you trade for privacy?", "How much does noise change the satisfaction comparison?", "What happens when you optimize a proxy?", "Who gains and who loses from transfers?", "Would another person choose differently?", "What does a boundary cost?", "How many different modes saved the most time?", "Can a majority gain while the mean falls?"];
function evidenceChart(v,id){
const NS='http://www.w3.org/2000/svg', W=600,H=300,L=65,R=20,T=18,B=65, colors=['#176653','#98621c','#346ca0','#a34f68','#6355a0','#477b38','#555','#b15c28'];
let fig=document.createElement('figure');fig.style.margin='12px 0';let cap=document.createElement('figcaption');cap.textContent=chartQuestions[id-1];fig.append(cap);let svg=document.createElementNS(NS,'svg');svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('role','img');svg.setAttribute('aria-label',v.title+'; numerical data and assumptions below');svg.style.cssText='width:100%;height:auto;background:#fff;color:#183c34;border-radius:8px';let canvas=document.createElement('div');canvas.className='chartViewport';canvas.append(svg);fig.append(canvas);
function el(tag,a,t){let n=document.createElementNS(NS,tag);for(let [k,x] of Object.entries(a))n.setAttribute(k,x);if(t!==undefined)n.textContent=t;svg.append(n);return n}function line(x1,y1,x2,y2,c='#84958c',dash=''){el('line',{x1,y1,x2,y2,stroke:c,'stroke-dasharray':dash})}function txt(x,y,t,anchor='middle'){return el('text',{x,y,'text-anchor':anchor,fill:'#183c34','font-size':12},t)}function fmt(x){return Number(x.toPrecision(4)).toString()}
let pts=[], cats=[], mode=v.type, xl='',yl='',series=[];
if(mode==='hist'){pts=v.counts.map((y,i)=>({x:(v.edges[i]+v.edges[i+1])/2,y}));xl=v.unit;yl='Count'}else if(mode==='categorical'){cats=v.labels;pts=v.values.map((y,x)=>({x,y}));yl=v.unit}else if(mode==='groups'){cats=v.groups.map(g=>g.label);pts=v.groups.flatMap((g,x)=>g.values.map(y=>({x,y})));yl=v.unit;xl='Group (all observations)'}else if(mode==='lines'){pts=v.groups.flatMap(g=>g.values.map((y,i)=>({x:i+1,y,group:g.label})));xl='Year';yl=v.unit}else{pts=v.points;xl=v.labels?.[0]||'Forecast probability';yl=v.labels?.[1]||'Simulated frequency'}
let xs=pts.map(p=>p.x),ys=pts.map(p=>p.y),xmin=cats.length?-.5:mode==='hist'?v.edges[0]:mode==='cal'?0:Math.min(...xs),xmax=cats.length?cats.length-.5:mode==='hist'?v.edges.at(-1):mode==='cal'?1:Math.max(...xs),ymin=['hist','categorical'].includes(mode)?Math.min(0,...ys):mode==='cal'?0:Math.min(...ys),ymax=mode==='cal'?1:Math.max(...ys, ...(['hist','categorical'].includes(mode)?[0]:[]));if(xmin===xmax){xmin-=.5;xmax+=.5}if(ymin===ymax){ymin-=.5;ymax+=.5}let X=x=>L+(x-xmin)/(xmax-xmin)*(W-L-R),Y=y=>H-B-(y-ymin)/(ymax-ymin)*(H-T-B);
for(let i=0;i<=4;i++){let y=ymin+(ymax-ymin)*i/4;line(L,Y(y),W-R,Y(y),'#dbe4df');txt(L-7,Y(y)+4,fmt(y),'end')}line(L,T,L,H-B);line(L,H-B,W-R,H-B);if(ymin<0&&ymax>0)line(L,Y(0),W-R,Y(0),'#52645b');
if(cats.length){cats.forEach((c,i)=>{let t=txt(X(i),H-B+16,c.length>18?c.slice(0,16)+'…':c);el('title',{},c);if(cats.length>4)t.setAttribute('font-size','10')})}else for(let i=0;i<=4;i++){let x=xmin+(xmax-xmin)*i/4;txt(X(x),H-B+16,fmt(x))}txt((L+W-R)/2,H-12,xl);let ytext=txt(13,(T+H-B)/2,yl);ytext.setAttribute('transform',`rotate(-90 13 ${(T+H-B)/2})`);ytext.setAttribute('font-size','10');
if(mode==='cal')line(X(0),Y(0),X(1),Y(1),'#777','5 4');
if(mode==='hist'||mode==='categorical'){pts.forEach((p,i)=>{let left=mode==='hist'?X(v.edges[i]):X(i-.33),right=mode==='hist'?X(v.edges[i+1]):X(i+.33);let r=el('rect',{x:left,y:Math.min(Y(0),Y(p.y)),width:Math.max(1,right-left-1),height:Math.abs(Y(p.y)-Y(0)),fill:colors[0]});let t=document.createElementNS(NS,'title');t.textContent=(cats[i]||`${v.edges[i]} to ${v.edges[i+1]}`)+': '+p.y;r.append(t)})}else{series=[...new Set(pts.map(p=>p.group||''))];series.forEach((g,i)=>{let ps=pts.filter(p=>(p.group||'')===g);if(mode==='lines'||(mode==='xy'&&v.kind==='line'))el('polyline',{points:ps.map(p=>`${X(p.x)},${Y(p.y)}`).join(' '),fill:'none',stroke:colors[i%8],'stroke-width':2});ps.forEach(p=>{let c=el('circle',{cx:X(p.x),cy:Y(p.y),r:pts.length>100?2:4,fill:colors[i%8],opacity:pts.length>100?.35:.9});let t=document.createElementNS(NS,'title');t.textContent=`${g} ${p.x}, ${p.y}${p.n?' n='+p.n:''}`;c.append(t)})})}
if(series.some(Boolean)){let legend=document.createElement('p');series.forEach((g,i)=>{let span=document.createElement('span');span.style.cssText=`display:inline-block;margin:4px 12px 4px 0;color:${colors[i%8]}`;span.textContent='● '+g;legend.append(span)});fig.append(legend)}if(mode==='categorical'&&pts.every(p=>p.y>=0)){
 fig.className='measuredBars';
 let list=document.createElement('div');list.className='barList';
 let unit=document.createElement('strong');unit.textContent=v.unit;list.append(unit);
 const peak=Math.max(1,...pts.map(p=>p.y));
 pts.forEach((p,i)=>{
  const label=document.createElement('div'),line=document.createElement('div'),fill=document.createElement('div');
  label.textContent=cats[i]+' · '+p.y.toLocaleString('en-US',{maximumSignificantDigits:6});
  line.className='track';line.setAttribute('aria-hidden','true');
  fill.style.width=(100*p.y/peak)+'%';line.append(fill);list.append(label,line)
 });
 fig.append(list)
}else{
 canvas.setAttribute('role','region');canvas.setAttribute('aria-label','Chart for experiment '+id+'. Scroll horizontally for details.');canvas.tabIndex=0;
 let help=document.createElement('small');help.className='chartHelp';help.textContent='Scroll the chart sideways. Data and assumptions follow below.';fig.append(help)
}
let note=document.createElement('p');note.textContent='Simulation evidence · '+v.source+(mode==='groups'?' · Each dot is an original observation.':mode==='cal'?' · Dashed line indicates perfect calibration.':'');fig.append(note);return fig;
}

function findExperiment(q,id,title){
 if(!q)return true
 if(/^\d+$/.test(q))return Number(q)===id
 const tags={10:'time saved',12:'productivity delays',19:'family time friends connection loneliness relationships',25:'different effects',31:'study skills learning',34:'trade comparative advantage',51:'AI activities time automation',52:'fees cost price money'}
 const hay=[id,title,chartQuestions[id-1],tags[id]||''].join(' ').toLowerCase()
 return q.split(/\s+/).every(word=>hay.includes(word))
}
function revealResults(limit,advance){
 const cards=Array.from($('researchList').children), n=cards.length, more=$('moreStudies');
 const first=cards.find(c=>c.hidden);
 cards.forEach((c,i)=>c.hidden=i>=limit);
 $('researchCount').textContent=!n?'No matches. Try a number from 1 to 52 or a topic such as time or privacy.':n===1?'1 matching experiment':(limit<n?'Showing '+limit+' of '+n:n)+' experiments';
 more.hidden=n<=limit;
 more.textContent='Show '+Math.min(6,Math.max(0,n-limit))+' more ('+Math.max(0,n-limit)+' left)';
 more.onclick=()=>revealResults(limit+6,true);
 if(advance&&first){const heading=first.querySelector('h3');heading.tabIndex=-1;heading.focus({preventScroll:true});first.scrollIntoView({block:'start'})}
}
$('jumpToPeople').onclick=()=>{let s=$('population');s.focus({preventScroll:true});s.closest('article').scrollIntoView({block:'start'})};
let scienceReady=false;
function heldoutTable(v){
 const table=document.createElement('table');
 table.createCaption().textContent='Held-out Brier scores · 300 profiles · lower is better';
 for(const [label,x] of v.heldout){
   const tr=table.insertRow(),th=document.createElement('th');
   th.scope='row';th.textContent=label;tr.append(th);
   const cell=tr.insertCell();cell.textContent=x.toFixed(4);
   const bar=document.createElement('meter');bar.min=0;bar.max=1;bar.value=x;
   bar.setAttribute('aria-label',label+' Brier score');tr.insertCell().append(bar);
 }
 return table;
}
function renderResearch(){if(!scienceReady)return;let q=$('researchSearch').value.toLowerCase().trim(),only=$('embeddedOnly').checked,root=$('researchList');root.replaceChildren();let count=0;researchTitles.forEach((title,j)=>{let id=j+1,d=researchData[id];if((only&&!d)||!findExperiment(q,id,title))return;count++;let a=document.createElement('article');a.className='card';let h=document.createElement('h3');h.textContent=id+' · '+title;h.id='study-title-'+id;a.setAttribute('aria-labelledby',h.id);a.append(h);let p=document.createElement('p');p.textContent=d?(id===52?'Original model (v1) · Standard fees (1×) · Year 10':'Available simulation data'):'Loading the original results';a.append(p);
if(fullEvidence[id]?.review_note){
 const note=document.createElement('p');note.textContent=fullEvidence[id].review_note;a.append(note);
 if(fullEvidence[id].heldout)a.append(heldoutTable(fullEvidence[id]));
}
if(fullEvidence[id]){let chartDetail=document.createElement("details"),chartSummary=document.createElement("summary");chartSummary.textContent="View scientific chart";chartSummary.setAttribute("aria-label","View scientific chart for experiment "+id);chartDetail.append(chartSummary,evidenceChart(fullEvidence[id],id));a.append(chartDetail);}if(d){let detail=document.createElement('details'),sum=document.createElement('summary');sum.textContent='View data and assumptions';sum.setAttribute('aria-label','View data and assumptions for experiment '+id);detail.append(sum);let t=document.createElement('table');t.style.width='100%';let cap=t.createCaption();cap.textContent=d[2];d[0].forEach((label,i)=>{let r=t.insertRow();let th=document.createElement('th');th.scope='row';th.style.textAlign='left';th.textContent=label;r.append(th);r.insertCell().textContent=Number(d[1][i]).toLocaleString('en-US',{maximumSignificantDigits:5});});detail.append(t);let src=document.createElement('p');src.textContent=d[3];detail.append(src);a.append(detail);}if(fullEvidence[id]){let b=button('Download original observation JSON',()=>{let u=URL.createObjectURL(new Blob([JSON.stringify(fullEvidence[id],null,2)],{type:'application/json'}));let a=document.createElement('a');a.href=u;a.download='experiment-'+id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});b.setAttribute('aria-label','Download original observation JSON for experiment '+id);a.append(b);}let link=document.createElement('a');link.href='https://vincebraga.github.io/the-human-equation/research/#experiment-'+id;link.target='_blank';link.rel='noopener noreferrer';
if(id===34||id===51){let caution=document.createElement('p');caution.className='notice';caution.textContent=''+(id===34?'The chart counts 999 ordered matches. The simulation excluded one self-pair. Ties count under “Neither”.':'The chart compares time spent on four activities. The fastest approach can differ from the one that gives the best overall outcome.')+'';a.append(caution)}
link.textContent='Open experiment '+id+' in the dashboard (new tab)';a.append(link);root.append(a)});revealResults(6,false);$('clearResearch').hidden=!q;} let fullEvidence={};
const expectedDigest='1b1e52be208d5ae2c3e538d36231c775ca7c4a0f1b02385b2a9938c98daf2569';
async function verifiedImport(bytes){
  if(!globalThis.crypto?.subtle)throw Error('Use the embedded data here. File verification needs a secure browser context.');
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  if(hash!==expectedDigest)throw Error('This file differs from the reviewed dashboard file. The current data remain in place.');
  integrate(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)));
  $('evidenceStatus').textContent='Verified the file against the reviewed dashboard. All 52 experiments loaded.';
}
function integrate(o){let next={};for(let i=1;i<=52;i++){let v=o[i];if(!v||v.title!==researchTitles[i-1]||typeof v.source!=='string')throw Error('Missing or mismatched experiment '+i);let labels=[],values=[],unit=v.unit||'';if(v.type==='categorical'){labels=v.labels;values=v.values;}else if(v.type==='hist'){labels=v.counts.map((_,j)=>v.edges[j]+' to '+v.edges[j+1]);values=v.counts;unit='Count; bins in '+unit;}else if(v.type==='groups'){labels=v.groups.map(g=>g.label+' (n='+g.values.length+')');values=v.groups.map(g=>g.values.reduce((a,b)=>a+b,0)/g.values.length);unit='Group mean; '+unit;}else if(v.type==='lines'){for(let g of v.groups)g.values.forEach((y,j)=>{labels.push(g.label+' · year '+(j+1));values.push(y)});}else if(v.type==='xy'||v.type==='cal'){labels=v.points.map(p=>(p.group?p.group+' · ':'')+(v.labels?.[0]||'Forecast probability')+': '+p.x+(p.n?' (n='+p.n+')':''));values=v.points.map(p=>p.y);unit=v.labels?.[1]||'Simulated frequency';}else throw Error('Unsupported type '+v.type);if(!Array.isArray(labels)||!Array.isArray(values)||labels.length!==values.length||!values.every(Number.isFinite))throw Error('Invalid data '+i);next[i]=[labels,values,unit,v.source];}fullEvidence=o;researchData=next;scienceReady=true;renderResearch();$('evidenceStatus').textContent='52 original observation datasets loaded. Group tables show means; JSON exports preserve original records. Source: supplied repository archive.';}
$('importEvidence').onchange=async e=>{
 const f=e.target.files[0]; if(!f)return;
 e.target.value='';
 try{
   if(f.size!==205375)throw Error('File size differs from the reviewed observations file.');
   await verifiedImport(await f.arrayBuffer());
 }catch(err){$('evidenceStatus').textContent='Import failed. '+err.message;}
};
$('clearResearch').onclick=()=>{$('researchSearch').value='';renderResearch();$('researchSearch').focus()};
window.addEventListener('pageshow',e=>{if(e.persisted&&!$('researchList').children.length)renderResearch()});
$('researchSearch').oninput=renderResearch;$('embeddedOnly').onchange=renderResearch;renderResearch();

function restoreEvidence(){integrate(embeddedObservations);$('evidenceStatus').textContent='52 experiments from the original 1,000-person research project. Includes the supplementary scientific review.';}
$('loadEvidence').onclick=restoreEvidence;
function showProfile(){let p=populationRows.find(x=>x.person_id===$('population').value);let root=$('populationProfile');root.replaceChildren();let t=document.createElement('table');t.style.width='100%';for(const [k,v] of Object.entries(p)){let r=t.insertRow(),h=document.createElement('th');h.scope='row';h.style.textAlign='left';h.textContent=k.replaceAll('_',' ');r.append(h);r.insertCell().textContent=/\.\d{4,}/.test(v)?String(Number(Number(v).toFixed(3))):v;}root.append(t)}

// A failed late.js request must not leave already downloaded content unavailable.
function finishLoading(){
 if(document.documentElement.dataset.ready)return;
 fillArt();
 $('profileFrame').contentWindow?.fillArt?.();
 startScience();
 document.documentElement.dataset.ready='true';
}
document.addEventListener('DOMContentLoaded',finishLoading,{once:true});

function startScience(){
$('importEvidence').disabled=false;
if(typeof embeddedObservations!=='undefined'){
 $('loadEvidence').disabled=false;restoreEvidence();
}else{
 $('researchCount').textContent=$('evidenceStatus').textContent='Experiments did not load. Save My Story before you reload, or import the reviewed observations file.';
}
if(typeof populationRows!=='undefined'){
 for(const p of populationRows){let opt=document.createElement('option');opt.value=p.person_id;opt.textContent=p.person_id+' · age '+p.age;$('population').append(opt)}
 $('population').disabled=false;showProfile();
}else $('populationProfile').textContent='Fictional lives did not load. Save My Story before you reload.';
if(typeof populationCSV!=='undefined')$('populationExport').disabled=false;
else $('populationExport').textContent='CSV did not load. Save My Story before you reload.';
}
$('population').onchange=showProfile;$('populationExport').onclick=()=>{let u=URL.createObjectURL(new Blob([populationCSV],{type:'text/csv'}));let a=document.createElement('a');a.href=u;a.download='the-human-equation-fictional-people.csv';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};

function fillArt(root=document){
 root.querySelectorAll('[data-art]').forEach(image=>{const art=window.artFiles[image.dataset.art];if(art&&!image.getAttribute('src'))image.src='data:image/png;base64,'+art})
}
function myStory(){return $('profileFrame').contentWindow?.readStory?.()||null}
function choiceOf(k){return k===person?decision:decided[k]??null}
function noteOf(k){return (k===person?$('reflection').value:notes[k]||'').trim()}
function storySection(k=person){
 const p=people[k],c=p.choices[choiceOf(k)];
 return {kicker:'Explore Possibilities · A fictional choice',title:c?p.name+' · '+c[0]:p.name+'’s story',rows:[['The situation',p.story],['Priorities I explored',selected.join(', ')],['What this choice may strengthen',c&&c[1],'gain'],['What it may ask for in return',c&&c[2],'cost'],['Worth knowing',c&&c[3]],['How it fits my priorities',c&&selected.length?matchText(c[1].split(', '),c[2].split(', ')):''],['My reflection',noteOf(k)]]};
}
function allocationSection(k=person){
 const p=people[k],a=plan(k),left=limit(k)-a.reduce((x,y)=>x+y,0);
 return {kicker:'Explore Possibilities · A fictional plan',title:'How '+p.name+' could share '+amount(limit(k),k),rows:[...p.choices.map((c,i)=>[c[0],a[i]?amount(a[i],k)+'. '+c[3]:'']),['Left open',left?amount(left,k):''],['An assumption',extras[k]?'Includes '+amount(budgets[k][3],k)+' that AI might free up. This is a what-if, not a measured effect.':'']]};
}
function discoverySections(){
 const story=myStory(),lives=Object.keys(people);
 return [...(story?story.sections:[]),...checkin.summary(),...weekly.summary(),
  ...lives.filter(k=>choiceOf(k)!==null||noteOf(k)||(k===person&&selected.length)).map(k=>storySection(k)),
  ...lives.filter(k=>plan(k).some(Number)).map(k=>allocationSection(k))];
}
// Generate a snapshot of exactly the sections shown. No file leaves this page on opening the preview.
function openStorySave(asImage,sections,trigger){
 const box=$('storySave'),sheet=$('storySheet'),copy=$('storyCopy'),link=$('storyLink'),switcher=$('storySwitch');
 const picture=$('storyPicture'),scroll=$('storyScroll'),words=$('storyWords'),status=$('storyMessage'),hint=$('storySaveHint');
 if(box.open)return;
 let active=true,url=null,mode=0;
 function message(value){
  if(!active)return;
  status.textContent=value;
  requestAnimationFrame(()=>{if(active&&status.textContent===value)status.scrollIntoView({block:'nearest'})});
 }
 function reset(){
  mode++;
  picture.onerror=null;picture.removeAttribute('src');words.value='';
  link.removeAttribute('href');link.removeAttribute('download');
  sheet.onclick=copy.onclick=link.onclick=switcher.onclick=null;
  sheet.hidden=copy.hidden=link.hidden=switcher.hidden=words.hidden=scroll.hidden=true;
  sheet.disabled=copy.disabled=false;
  status.textContent='';
  if(url){
   const old=url;url=null;
   // Give an in-progress browser download time to read the file after the dialog closes.
   setTimeout(()=>URL.revokeObjectURL(old),60000);
  }
 }
 function cleanup(){
  if(!active)return;
  active=false;reset();
  window.removeEventListener('hashchange',close);
  document.removeEventListener('keydown',escape);
  $('storyClose').onclick=box.onclose=null;
  if(trigger?.isConnected&&!$('summary').hidden)trigger.focus({preventScroll:true});
 }
 function close(){
  if(typeof box.close==='function')box.close();
  else{box.removeAttribute('open');cleanup()}
 }
 function escape(e){if(e.key==='Escape'){e.preventDefault();close()}}
 function prepare(image){
  reset();
  const current=mode,valid=()=>active&&current===mode;
  const extension=image?'png':'txt',name='the-human-equation-my-story.'+extension;
  const fallback=image?'Press and hold the picture for save options.':'Copy the text into Notes or download the TXT file.';
  $('storySaveTitle').textContent=image?'Save as image':'Save as text';
  const useText=()=>{
   switcher.hidden=false;
   switcher.onclick=()=>{prepare(false);$('storyClose').focus({preventScroll:true});box.scrollTop=0};
  };
  let data;
  if(image){
   useText();
   try{
    data=brand.image('My story',sections);
    if(data.type!=='image/png'||!data.size)throw Error('Empty picture');
    url=URL.createObjectURL(data);
   }catch{
    hint.textContent='This browser couldn’t make the picture. Choose Use text instead to keep your full story.';
    return;
   }
   picture.onerror=()=>{
    if(!valid())return;
    scroll.hidden=true;
    hint.textContent='The picture preview couldn’t open. Try the PNG download or use text instead.';
   };
   picture.src=url;scroll.hidden=false;scroll.scrollTop=0;
  }else{
   const value=brand.text('My story',sections);
   words.value=value;words.hidden=false;words.scrollTop=0;
   copy.hidden=false;
   copy.onclick=async()=>{
    if(!valid()||copy.disabled)return;
    copy.disabled=true;
    try{
     await navigator.clipboard.writeText(value);
     if(valid())message('Copied. Paste your story into Notes or another app.');
    }catch{
     if(valid()){
      words.focus();words.select();words.setSelectionRange(0,words.value.length);
      message('Use Copy on the selected text, then paste it into Notes.');
     }
    }finally{if(valid())copy.disabled=false}
   };
   try{
    data=new Blob([value],{type:'text/plain'});
    url=URL.createObjectURL(data);
   }catch{
    hint.textContent='Use Copy text or select the text above and copy it into Notes.';
    return;
   }
  }
  link.href=url;link.download=name;link.hidden=false;
  link.textContent=image?'Download PNG':'Download TXT';
  link.onclick=()=>message('Download requested. Check Files or Downloads. '+fallback);
  let payload;
  try{
   payload={files:[new File([data],name,{type:data.type})]};
   sheet.hidden=typeof navigator.share!=='function'||(typeof navigator.canShare==='function'&&!navigator.canShare(payload));
  }catch{sheet.hidden=true}
  if(sheet.hidden){
   hint.textContent=image?'Press and hold the picture to save it, or download the PNG.':'Copy your story into Notes, or download the TXT file and check Files or Downloads.';
   return;
  }
  hint.textContent=image?'On iPhone, open the share sheet and choose Save Image to keep a copy in Photos.':'On iPhone, open the share sheet, choose Save to Files, then choose a folder and tap Save.';
  sheet.onclick=async()=>{
   if(!valid()||sheet.disabled)return;
   sheet.disabled=true;
   status.textContent='Opening the share sheet… If it doesn’t appear, '+(image?'press and hold the picture.':'use Copy text.');
   try{
    // Invoke Web Share on the tap itself. The file is already prepared.
    await navigator.share(payload);
    if(valid())message(image?'If you chose Save Image, check Photos for your story.':'If you chose Save to Files, check the folder you picked.');
   }catch(e){
    if(valid())message(e?.name==='AbortError'?'Sharing stopped. You can try again or use the options above.':'The share sheet couldn’t open. '+fallback);
   }finally{if(valid())sheet.disabled=false}
  };
 }
 box.onclose=cleanup;$('storyClose').onclick=close;
 window.addEventListener('hashchange',close);
 prepare(asImage);
 if(typeof box.showModal==='function')box.showModal();
 else{
  box.setAttribute('open','');box.setAttribute('role','dialog');
  document.addEventListener('keydown',escape);$('storyClose').focus();
 }
 box.scrollTop=0;
}

function showDiscovery(){
 const sections=discoverySections(),empty=!sections.length,story=myStory();
 $('summaryExport').onclick=()=>openStorySave(true,sections,$('summaryExport'));
 $('summaryText').onclick=()=>openStorySave(false,sections,$('summaryText'));
 brand.show($('discoverySummary'),sections);
 if(story){
  const figure=document.createElement('img');figure.dataset.art=story.card;figure.alt=story.caption+', illustrated card';figure.width=1080;figure.height=1350;figure.className='storyCard';
  const share=button('Share card',()=>openCardShare(story.card));
  share.className='primary storyShare';
  const tools=document.createElement('div');tools.className='storyPicture';tools.append(figure,share);
  $('discoverySummary').firstElementChild.prepend(tools);fillArt($('discoverySummary'));
 }
 $('summaryEmpty').hidden=!empty;$('summaryTools').hidden=empty;
 $('planStory').hidden=!story;if(story){$('planStory').textContent='Plan a week around '+story.picks[0]+' →';$('planStory').onclick=()=>startWeek(story.picks)}
}
$('finishDiscovery').onclick=()=>{location.hash='summary'};

// Browse without touching quiz answers, planner selections or the share route.
function setupProfileBrowser(){
 const strip=$('profileStrip'), reader=$('profileReader');
 // Keep the original five featured cards first. Art and quiz IDs never change.
 const featured=[...new Set([0,3,2,10,19,...heProfiles.keys()])];
 const guideOrder=[...heProfiles.keys()];
 let order=featured;
 const cards=featured.map((id,index)=>{
  const profile=heProfiles[id], card=button('',()=>{order=featured;read(index)});
  const image=document.createElement('img'), picks=document.createElement('small'), name=document.createElement('strong');
  image.dataset.art=id;image.width=1080;image.height=860;image.alt='';image.draggable=false;
  picks.textContent=profile.picks.join(' + ');name.textContent=profile.name;
  card.append(image,picks,name);
  card.setAttribute('aria-label',profile.name+', '+picks.textContent+', '+(index+1)+' of '+order.length);
  card.setAttribute('aria-haspopup','dialog');
  card.tabIndex=index===0?0:-1;
  strip.append(card);
  return card;
 });
 let current=0, tabStop=0;
 function setTabStop(index){
  cards[tabStop].tabIndex=-1;
  tabStop=index;
  cards[index].tabIndex=0;
 }
 function syncStrip(){
  if(!strip.clientWidth)return;
  $('peekBack').disabled=strip.scrollLeft<=1;
  $('peekNext').disabled=strip.scrollLeft+strip.clientWidth>=strip.scrollWidth-1;
  if(!strip.contains(document.activeElement)){
   const left=strip.getBoundingClientRect().left;
   const first=cards.findIndex(card=>card.getBoundingClientRect().left>=left-1);
   if(first>=0&&first!==tabStop)setTabStop(first);
  }
 }
 function move(direction){
  const step=cards[1].getBoundingClientRect().left-cards[0].getBoundingClientRect().left;
  strip.scrollBy({left:direction*step,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
 }
 $('peekBack').onclick=()=>move(-1);
 $('peekNext').onclick=()=>move(1);
 strip.addEventListener('scroll',syncStrip,{passive:true});
 if(window.ResizeObserver)new ResizeObserver(syncStrip).observe(strip);
 else window.addEventListener('resize',syncStrip);
 syncStrip();
 strip.addEventListener('keydown',event=>{
  const index=cards.indexOf(event.target);
  if(index<0)return;
  const next={ArrowLeft:index-1,ArrowRight:index+1,Home:0,End:cards.length-1}[event.key];
  if(!Number.isInteger(next))return;
  event.preventDefault();
  setTabStop(Math.max(0,Math.min(next,cards.length-1)));
  cards[tabStop].focus({preventScroll:true});
  cards[tabStop].scrollIntoView({block:'nearest',inline:'nearest'});
 });
 function read(index){
  current=(index+order.length)%order.length;
  const id=order[current], profile=heProfiles[id], image=$('readerImage');
  $('readerCount').textContent='Profile '+(current+1)+' of '+order.length;
  $('readerTitle').textContent=profile.name;
  $('readerPicks').textContent=profile.picks.join(' + ');
  $('readerStory').textContent=profile.story;
  $('readerQuestion').textContent=profile.reflect;
  image.alt=profile.name+'. '+profile.caption;
  image.removeAttribute('src');image.dataset.art=id;
  fillArt(reader);
  if(!reader.hasAttribute('open')){
   if(typeof reader.showModal==='function')reader.showModal();
   else{
    reader.setAttribute('open','');
    $('readerClose').focus();
   }
  }
  if(reader.contains(document.activeElement)&&!reader.querySelector('.readerTop').contains(document.activeElement)){
   $('readerClose').focus({preventScroll:true});
  }
  reader.scrollTop=0;
 }
 function restore(){
  if(order===guideOrder){
   if($('profiles').hidden)return;
   const target=document.querySelectorAll('.guideOpen')[current];
   target.focus({preventScroll:true});target.scrollIntoView({block:'nearest'});
   return;
  }
  if($('home').hidden)return;
  setTabStop(current);
  cards[current].focus({preventScroll:true});
  cards[current].scrollIntoView({block:'nearest',inline:'nearest'});
 }
 function close(){
  if(typeof reader.close==='function')reader.close();
  else{reader.removeAttribute('open');restore()}
 }
 $('readerJump').onclick=()=>{
  $('readerTitle').focus({preventScroll:true});
  reader.scrollTop+=$('readerText').getBoundingClientRect().top-reader.querySelector('.readerTop').getBoundingClientRect().bottom;
 };
 $('readerClose').onclick=close;
 reader.onclose=restore;
 $('readerBack').onclick=()=>read(current-1);
 $('readerNext').onclick=()=>read(current+1);
 reader.addEventListener('keydown',event=>{
  if(event.key==='ArrowLeft'||event.key==='ArrowRight'){
   event.preventDefault();read(current+(event.key==='ArrowRight'?1:-1));
  }else if(event.key==='Escape'&&!reader.close)close();
 });
 window.addEventListener('hashchange',()=>{if(reader.hasAttribute('open'))close()});
 return id=>{order=guideOrder;read(id)};
}
const openGuideProfile=setupProfileBrowser();

// Field guide: the same 28 profiles the quiz uses.
heProfiles.forEach((x,n)=>{
 const card=document.createElement('article');card.className='card pcard';
 card.innerHTML='<img width="1080" height="860" alt="" data-art="'+n+'"><small>'+x.picks.join(' + ')+'</small><h3><button type="button" class="guideOpen" aria-haspopup="dialog">'+x.name+'</button></h3><p>'+x.quote+'</p><details><summary>More<span class="sr"> about '+x.name+'</span></summary><p>'+x.story+'</p><p><strong>'+x.reflect+'</strong></p><dl><dt>Worth noticing</dt><dd>'+x.notice+'</dd><dt>Try this week</dt><dd>'+x.step+'</dd><dt>You &amp; AI</dt><dd>'+x.ai+'</dd></dl></details>';
 const plan=button('Plan a week around this →',()=>startWeek(x.picks)),save=button('Save card ↓',()=>{const text=save.firstChild;if(!saveCard(n)){text.textContent=document.documentElement.dataset.ready?'Card did not load. Save My Story before reloading.':'Still loading, try again';setTimeout(()=>text.textContent='Save card ↓',2500)}});
 const share=button('Share image',()=>openCardShare(n));
 plan.className='primary';for(const b of [plan,save,share]){const more=document.createElement('span');more.className='sr';more.textContent=' ('+x.name+')';b.append(more)}
 const row=document.createElement('div');row.className='row';row.append(plan,save,share);if(navigator.maxTouchPoints>0)save.hidden=true;card.querySelector('details').append(row);
 const details=card.querySelector('details');
 card.addEventListener('click',event=>{
  if(details.contains(event.target))return;
  openGuideProfile(n);
 });
 $(n<7?'gallerySeven':'galleryBlends').append(card);
});
function saveCard(n){
 if(navigator.maxTouchPoints>0){openCardShare(n);return true}
 const art=window.artFiles[n];if(!art)return false;
 brand.download(new Blob([Uint8Array.from(atob(art),c=>c.charCodeAt(0))],{type:'image/png'}),heProfiles[n].name.toLowerCase().replaceAll(' ','-')+'.png');return true;
}
window.saveCard=saveCard;

// Keep the dialog in the main page, even for a button inside the quiz frame.
// Make the native request directly on a fresh tap, with just one PNG.
function openCardShare(n){
 const dialog=$('cardShare'),image=$('sharePreview'),native=$('openSheet'),save=$('saveImage'),status=$('shareStatus');
 if(dialog.open||!heProfiles[n])return;
 const art=window.artFiles[n],name=heProfiles[n].name;
 const zoom=$('viewCard'),hint=$('photosHint'),hold=$('holdHelp');
 const manual='Press and hold the picture for save options, or download the PNG and check Files or Downloads.';
 const origin=document.activeElement;
 const trigger=origin===$('profileFrame')?origin.contentDocument.activeElement:origin;
 $('cardName').textContent=name;
 image.hidden=!art;image.removeAttribute('src');image.alt=name+' illustrated card';
 save.removeAttribute('href');zoom.hidden=!art;hint.hidden=hold.hidden=true;
 function enlarge(value){
  dialog.classList.toggle('largeCard',value);
  hold.hidden=!value;
  zoom.textContent=value?'Back to save options':'View larger picture';
  zoom.setAttribute('aria-expanded',String(value));
  if(value)dialog.insertBefore(zoom,image);else dialog.insertBefore(zoom,status);
  dialog.scrollTop=0;
 }
 enlarge(false);
 native.hidden=true;native.disabled=false;save.hidden=!art;
 status.textContent='';
 let active=true;
 function close(){
  if(typeof dialog.close==='function')dialog.close();
  else{dialog.removeAttribute('open');cleanup()}
 }
 function cleanup(){
  active=false;
  document.removeEventListener('keydown',escape);
  window.removeEventListener('hashchange',close);
  image.removeAttribute('src');
  enlarge(false);save.removeAttribute('href');save.removeAttribute('download');
  native.onclick=save.onclick=zoom.onclick=$('closeShare').onclick=dialog.onclose=null;
  if(trigger?.isConnected)trigger.focus({preventScroll:true});
 }
 function escape(e){if(e.key==='Escape'){e.preventDefault();close()}}
 $('closeShare').onclick=close;dialog.onclose=cleanup;
 window.addEventListener('hashchange',close);
 if(!art){
  status.textContent=document.documentElement.dataset.ready?'This card did not load. Save My Story before reloading.':'The card is still loading. Close this menu and try again in a moment.';
 }else{
  image.src='data:image/png;base64,'+art;
  // A user-activated link requests a file. Only the user can verify where it landed.
  save.download='the-human-equation-'+name.toLowerCase().replaceAll(' ','-')+'.png';
  // The hosted build provides normal same-origin PNGs for download managers.
  // The local single-file copy can always use the embedded picture.
  save.href=location.protocol.startsWith('http')&&navigator.onLine!==false
   ?'./cards/'+String(n+1).padStart(2,'0')+'.png':image.src;
  save.onclick=()=>{
   if(navigator.onLine===false)save.href=image.src;
   status.textContent='Download requested. Check Files or Downloads. If you can’t find it, press and hold the picture.';
   requestAnimationFrame(()=>{if(active)status.scrollIntoView({block:'nearest'})});
  };
  zoom.onclick=()=>{
   enlarge(zoom.getAttribute('aria-expanded')!=='true');
   zoom.focus({preventScroll:true});
  };
  try{
   const file=new File([Uint8Array.from(atob(art),c=>c.charCodeAt(0))],name.toLowerCase().replaceAll(' ','-')+'.png',{type:'image/png'});
   const payload={files:[file]};
   native.hidden=typeof navigator.share!=='function'||(typeof navigator.canShare==='function'&&!navigator.canShare(payload));
   native.onclick=async()=>{
    if(native.disabled||!active)return;
    native.disabled=true;
    status.textContent='Opening the share sheet… If it doesn’t appear, press and hold the picture.';
    try{
     await navigator.share(payload);
     if(active)status.textContent='Share sheet closed. If you chose Save Image, check Photos.';
    }catch(error){
     if(active)status.textContent=error?.name==='AbortError'?'Sharing stopped. You can try again or save the image.':'The share sheet couldn’t open. '+manual;
    }finally{if(active)native.disabled=false}
   };
  }catch{native.hidden=true}
  hint.hidden=native.hidden;
  if(native.hidden)status.textContent='This browser can’t share pictures directly. '+manual;
 }
 if(typeof dialog.showModal==='function')dialog.showModal();
 else{
  dialog.setAttribute('open','');dialog.setAttribute('role','dialog');
  document.addEventListener('keydown',escape);$('closeShare').focus();
 }
 dialog.scrollTop=0;
}
window.openCardShare=openCardShare;
render();renderAI();route();
