// Life chart: today, goal and a what-if for saved hours, on seven axes.
// Uses the seven dimensions in app.js. Answers stay in memory and are never sent.
window.lifeChart=(()=>{
const items={
 Meaning:['What I do most days fits what I believe in.','something that matters to you'],
 Money:['The money I have coming in covers the life I need.','your next step with work or money'],
 Wellbeing:['The places where I live and work leave me rested, not drained.','rest and a calmer space'],
 Connection:['I show up well for the people in my life, and they show up for me.','time with people you care about'],
 Growth:['I’m getting better at something I care about.','learning and practice'],
 Freedom:['I have a say in how my day goes.','time you control'],
 Contribution:['I do things that make life easier for someone else.','helping someone']
};
const often=['Rarely','Sometimes','Often','Nearly always'];
const more=['No increase for now','A bit more','A lot more'];
const current=[2,4,7,9], increment=[0,2,4], rate=0.5;
const box=$('lifeChartBody'), demo=box.hasAttribute('data-offline');
const jump=$('lcShortcut');
const fmt=x=>String(Math.round(x*100)/100);
const list=a=>a.length<3?a.join(' and '):a.slice(0,-1).join(', ')+', and '+a.at(-1);
const names=rows=>list(rows.map(r=>r.name));
const units=n=>fmt(n)+(n===1?' hour':' hours');
// All allocations and comparisons use unrounded numbers. A blank focus means proportional.
function model(pairs,hours=0,focus=''){
 if(!Array.isArray(pairs)||pairs.length!==7||!Number.isInteger(hours)||hours<0||hours>10)
  throw RangeError('Seven complete answers and 0–10 whole hours required.');
 const rows=values.map((name,i)=>{
  const pair=pairs[i];
  if(!Array.isArray(pair)||pair.length!==2||!pair.every(Number.isInteger))throw RangeError('Incomplete answer');
  const [a,b]=pair, today=current[a], request=increment[b];
  if(today===undefined||request===undefined)throw RangeError('Unknown response');
  const goal=Math.min(10,today+request);
  return {name,a,b,today,request,goal,gap:goal-today,capped:today+request>10};
 });
 const open=rows.filter(r=>r.gap>0),total=rows.reduce((t,r)=>t+r.gap,0);
 const biggest=Math.max(...rows.map(r=>r.gap)),wide=open.filter(r=>r.gap===biggest);
 const chosen=open.find(r=>r.name===focus);
 if(focus&&!chosen)throw RangeError('Choose an area with a positive gap.');
 const pool=chosen?chosen.gap:total,used=Math.min(hours,pool/rate);
 for(const r of rows){
  r.hours=chosen?(r===chosen?used:0):total?used*r.gap/total:0;
  r.after=Math.min(r.goal,r.today+rate*r.hours);
 }
 return {rows,open,total,wide,biggest,focus,hours,used,left:hours-used,share:total?used*rate/total:0};
}
let step=-1,hours=0,focus='',pairs=empty(),example=false;
function empty(){return values.map(()=>[null,null])}
function headline(m){
 if(!m.total)return 'You chose no increase for now';
 if(m.wide.length===1)return 'Your widest chart gap is in '+names(m.wide);
 if(m.wide.length<4)return 'Your widest chart gaps are in '+names(m.wide);
 return m.wide.length+' areas share your widest chart gap';
}
function insight(m){
 if(!m.total){
  const groups=often.map((o,i)=>{let n=m.rows.filter(r=>r.a===i).length;return n?'“'+o+'” in '+(n===7?'all seven areas':n+(n===1?' area':' areas')):''}).filter(Boolean);
  return 'You chose '+list(groups)+'. Your goals match your current ratings, so the lines overlap. Only you know how that feels.';
 }
 return (m.wide.length>=4?names(m.wide)+' each show ':m.wide.length===1?'That gap is ':'Each gap is ')+m.biggest+(m.biggest===1?' point.':' points.')+' You decide what matters most.';
}
function words(m){
 if(!m.total)return 'What, if anything, would you like to keep as it is this week?';
 if(!m.hours)return 'No hours allocated. The chart shows today and your goal.';
 const extra=m.left?' '+units(m.left)+(m.left===1?' remains':' remain')+' unallocated.':'';
 if(m.focus){
  const r=m.open.find(x=>x.name===m.focus);
  return 'With '+units(m.used)+' for '+r.name+', the example goes from '+r.today+' to '+fmt(r.after)+' out of 10. The goal is '+r.goal+'.'+extra;
 }
 return (m.open.length===1?'Using '+units(m.used)+' for '+m.open[0].name:'Sharing '+units(m.used)+' by gap size')+' fills '+fmt(100*m.share)+(m.open.length===1?'% of that chart gap.':'% of the combined chart gap.')+extra;
}
function rowText(r,showTime){
 return often[r.a]+' · '+more[r.b]+'. Today '+r.today+', goal '+r.goal+(r.capped?' (capped at 10)':'')+', gap '+r.gap+(showTime?', example '+fmt(r.after)+' · '+fmt(r.hours)+' h.':'.');
}
function point(i,n){
 const a=2*Math.PI*i/7-Math.PI/2;
 return [220+113*Math.cos(a)*n/10,190+113*Math.sin(a)*n/10].map(x=>x.toFixed(2));
}
function drawing(m){
 const shape=f=>m.rows.map((r,i)=>point(i,f(r)).join(',')).join(' ');
 const poly=(c,f)=>'<polygon class="'+c+'" points="'+shape(f)+'"/>';
 const labels=[[220,22],[344,55],[350,312],[308,357],[132,357],[90,312],[96,55]];
 const axes=m.rows.map((r,i)=>{
  let [x,y]=point(i,10),[tx,ty]=labels[i];
  return '<line x1="220" y1="190" x2="'+x+'" y2="'+y+'"/><text x="'+tx+'" y="'+ty+'" dominant-baseline="central" text-anchor="middle">'+r.name+'</text>';
 }).join('');
 const dots=m.rows.map((r,i)=>{let [x,y]=point(i,r.today);return '<circle cx="'+x+'" cy="'+y+'" r="4"/>'}).join('');
 const marks=m.rows.map((r,i)=>{let [x,y]=point(i,r.after);return '<rect x="'+(x-5)+'" y="'+(y-5)+'" width="10" height="10"/>'}).join('');
 return '<svg viewBox="0 0 440 384" role="img" aria-label="Seven axes from zero at the centre to ten at the edge. '+headline(m)+'. All values follow in the score list."><g class="lcweb">'+[2.5,5,7.5,10].map(n=>poly('',()=>n)).join('')+axes+'</g>'+poly('lctoday',r=>r.today)+
 (m.total?poly('lcgoal',r=>r.goal):'')+(m.used?poly('lcsaved',r=>r.after)+'<g class="lcmarks">'+marks+'</g>':'')+'<g class="lcdots">'+dots+'</g></svg>';
}
function plannerChoice(m){
 return m.open.length===1?m.open[0].name:m.focus;
}
function update(){
 const m=model(pairs,hours,focus);
 $('lifeChartPicture').innerHTML=drawing(m);
 $('lifeChartWords').textContent=words(m);
 $('lifeChartScores').innerHTML=m.rows.map(r=>'<li><strong>'+r.name+'</strong><span>'+rowText(r,m.used>0)+'</span></li>').join('');
 if(!m.total)return;
 $('lifeChartOut').textContent=units(hours)+' per week';
 $('lifeChartHours').setAttribute('aria-valuetext',units(hours)+' per week');
 $('lcKey').hidden=!m.used;
 const choice=plannerChoice(m);
 $('lifeChartPlan').textContent=demo?'Sketch my week':choice?'Plan a week around '+choice+' →':'Open the week planner →';
 $('lifeChartTip').textContent=focus?'What might you make room for? Maybe '+items[focus][1]+'.':'What part of your week would you like to keep doing yourself?';
 if(demo&&$('lcTimePlan'))$('lcTimePlan').innerHTML=planText(m);
}
function radios(key,label,options,selected){
 return '<fieldset><legend>'+label+'</legend><div class="lcchoices">'+options.map((s,i)=>
  '<label><input type="radio" name="lc'+key+'" '+(key==='pick'?'data-pick="'+s+'"':'data-set="'+key+'" data-n="'+i+'"')+(selected===i?' checked':'')+'><span>'+(s||'Share by gap size')+'</span></label>').join('')+'</div></fieldset>';
}
function methods(){
 return '<details><summary>How the numbers work</summary><p>Rarely = 2, Sometimes = 4, Often = 7 and Nearly always = 9. These are positions on a drawing. The distances between answers are choices we made. They don’t measure happiness or the importance of an area.</p><p>No increase adds 0, a bit adds 2 and a lot adds 4. Goal = today + your choice, capped at 10. Gap = goal − today. At 9, both increases lead to 10. Your original answer stays beside the score.</p><p>For illustration, one net hour adds 0.5 points, up to the goal. A single focus gets at most twice its gap in hours. Sharing divides usable hours in proportion to each gap. A gap of 1 and a gap of 4 split 3 hours into 0.6 and 2.4 hours. Unused time stays yours.</p><p>Figures are rounded to two decimals for display only. Rounded shares may not add up exactly. Shape area has no score. These assumptions are untested. The chart uses neither your quiz answers nor research simulations.</p></details>';
}
function results(){
 const m=model(pairs,hours,focus),options=['',...m.open.map(r=>r.name)];
 const caps=m.rows.filter(r=>r.capped);
 return '<div class="lcresult"><div><h3 id="lifeChartStep" tabindex="-1">'+(example?'Fictional example · ':'')+headline(m)+'</h3><p>'+insight(m)+'</p>'+
 '<div id="lifeChartPicture"></div><div class="lckey"><span>● Today'+(!m.total?' and goal':'')+'</span>'+(m.total?'<span>┄ Goal</span><span id="lcKey">□ Example</span>':'')+'</div><p class="lcfine">Centre 0 · Rings 2.5, 5, 7.5 and 10</p></div>'+
 '<div class="lcpanel">'+(m.total?'':'<h4>A moment to reflect</h4>')+
 (m.total?'<p><span id="lcAssumption">Try extra time. This example assumes ½ point per hour.</span></p><label for="lifeChartHours"><strong id="lifeChartOut"></strong></label><input aria-label="Free hours per week" aria-describedby="lcAssumption lcCost" type="range" id="lifeChartHours" min="0" max="10" step="1" value="'+hours+'"><div class="lcends" aria-hidden="true"><span>0</span><span>10</span></div><p class="lcfine" id="lcCost">This cannot predict results. If you use AI, subtract setup and checking time first.</p>'+(m.open.length===1?'<p><strong>'+m.open[0].name+'</strong> is the only area where you chose an increase.</p>':radios('pick','Where would you put that time?',options,options.indexOf(focus))):'<p>You can leave your answers here or come back to a question.</p>')+
 '<p id="lifeChartWords" role="status" aria-atomic="true"></p>'+
 (m.total?'<p id="lifeChartTip"></p><button type="button" class="lcprimary" id="lifeChartPlan"></button>'+(demo?'<div id="lcWeek" hidden></div>':'<p class="lcfine">The planner uses its own time estimates. A named area carries over when you choose its plan.</p>'):'')+
 '</div></div><div class="lcactions"><button id="lifeChartEdit">Change my answers</button><button id="lifeChartClear">'+(example?'Start my own chart':'Clear chart')+'</button></div>'+
 '<h4 id="lcScoresTitle">Your answers and chart points</h4><p>Gap = goal − today. Scores show your choices. They don’t measure happiness.</p>'+
 (caps.length?'<p class="lcnote">The goal stops at 10 for '+names(caps)+'. A small gap can still mean you asked for a lot more.</p>':'')+
 '<ul id="lifeChartScores" aria-labelledby="lcScoresTitle"></ul>'+methods()+
 (demo?'<details><summary>My Story · chart summary</summary><p>'+summary()[0].title+'</p><div id="lcStory"></div></details>':'');
}
function alignChart(){
 const top=$('lifeChart').getBoundingClientRect().top;
 window.scrollBy({top:top-8,behavior:'instant'});
}
function show(move=true){
 if(jump)jump.textContent=step<0?'Go straight to my spider chart ↓':step<7?'Continue my spider chart ↓':'View my spider chart ↓';
 const title=$('lifeChartTitle');
 if(!title.dataset.initial)title.dataset.initial=title.textContent;
 title.textContent=step<0?title.dataset.initial:'My spider chart';
 $('lifeChart').classList.toggle('lcactive',step>=0);
 if(step<0){
  box.innerHTML='<button class="lcprimary" id="lifeChartStart">Draw my spider chart →</button>'+
   (demo?'<div class="lcdemos"><p>Prefer to look around first?</p><button data-case="low">Try a no-increase example</button><button data-case="mix">Try a saved-time example</button></div>':'');
 }else if(step<7){
  const v=values[step];
  box.innerHTML='<div class="lcsteps" aria-hidden="true">'+values.map((_,i)=>'<i class="'+(i<=step?'lcfilled':'')+'"></i>').join('')+'</div>'+
   '<h3 id="lifeChartStep" tabindex="-1"><span class="lclabel">'+(example?'Example · ':'')+(step+1)+' of 7 · '+v+'</span>'+items[v][0]+'</h3>'+
   radios('now','How often is this true lately?',often,pairs[step][0])+radios('want','Would you like more of this?',more,pairs[step][1])+
   '<p id="lifeChartError" role="alert"></p><div class="lcactions"><button id="lifeChartBack">← Back</button><button class="lcprimary" id="lifeChartNext">'+(step===6?'See my chart →':'Next →')+'</button></div>';
 }else{box.innerHTML=results();update();storyPreview()}
 if(move){const el=$(step<0?'lifeChartStart':'lifeChartStep');el.focus({preventScroll:true});if(step<0)el.scrollIntoView({block:'center'});else alignChart()}
}
function summary(){
 if(step!==7)return [];
 const m=model(pairs,hours,focus);
 return [{kicker:'My spider chart',title:(example?'Fictional example · ':'')+(m.total?headline(m):'I chose no increase for now'),rows:[
  ...m.rows.map(r=>[r.name,rowText(r,m.used>0)]),...(m.used?[['Time illustration',units(m.hours)+' available per week. '+words(m)]]:[]),
  ['Keep in mind','Chart points reflect answers and untested assumptions. They cannot predict outcomes or measure happiness.']]}];
}
function storyPreview(){
 if(demo&&$('lcStory'))$('lcStory').innerHTML=summary()[0].rows.map(([k,v])=>'<p><b>'+k+'</b> · '+v+'</p>').join('');
}
function planText(m){
 return m.used?m.rows.filter(r=>r.hours).map(r=>r.name+' · '+fmt(r.hours)+' h').join('<br>'):'You can make a plan without extra time.';
}
function week(){
 const m=model(pairs,hours,focus),el=$('lcWeek');
 if(!el.hidden){$('lcWeekTitle').focus();return}
 el.hidden=false;
 el.innerHTML='<h4 tabindex="-1" id="lcWeekTitle">A week to try</h4><p id="lcTimePlan">'+planText(m)+'</p><label for="lcAction">One thing I’d like to try</label><textarea id="lcAction" rows="2" autocomplete="off"></textarea><label for="lcWhen">When might it fit?</label><input type="text" id="lcWhen" autocomplete="off"><p class="lcfine">Editing or clearing answers, reloading or closing the page clears this sketch.</p>';
 $('lcWeekTitle').focus();
}
box.addEventListener('change',e=>{
 const d=e.target.dataset;
 if(d.set){
  pairs[step][d.set==='now'?0:1]=Number(d.n);
  $('lifeChartError').textContent='';
 }else if(d.pick!==undefined){focus=d.pick;update();storyPreview()}
});
box.addEventListener('input',e=>{
 if(e.target.id==='lifeChartHours'){hours=Number(e.target.value);update();storyPreview()}
});
box.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.case){
  example=true;step=7;focus='';hours=b.dataset.case==='mix'?3:0;
  pairs=hours?[[3,2],[1,0],[1,2],[2,0],[3,0],[1,0],[2,0]]:values.map(()=>[0,0]);
 }else if(b.id==='lifeChartClear'){pairs=empty();hours=0;focus='';step=-1;example=false}
 else if(b.id==='lifeChartStart'||b.id==='lifeChartEdit'){step=0;focus='';hours=0}
 else if(b.id==='lifeChartBack'){step--;if(step<0&&example){example=false;pairs=empty()}}
 else if(b.id==='lifeChartNext'){
  const missing=pairs[step].indexOf(null);
  if(missing!==-1){
   $('lifeChartError').textContent='Choose an answer for each question before continuing.';
   box.querySelector('[data-set="'+(missing?'want':'now')+'"]').focus();return;
  }
  step++;
 }else if(b.id==='lifeChartPlan'){
  const choice=plannerChoice(model(pairs,hours,focus));
  if(demo)week();else if(choice)startWeek([choice]);else location.hash='ai';
  return;
 }else return;
 show();
});
if(jump)jump.addEventListener('click',()=>{
 if(step<0){step=0;show()}else{
  $('lifeChartStep').focus({preventScroll:true});
  alignChart();
 }
});
show(false);
return {model,summary,open(){$('lifeChartTitle').focus();$('lifeChart').scrollIntoView({block:'start'})}};
})();
// app.js is a checksummed research input, so My Story is extended here.
// The quiz sections stay first because My Story attaches the profile card to them.
const storySections=discoverySections;
discoverySections=()=>{
 const all=storySections();
 all.splice(myStory()?.sections.length||0,0,...lifeChart.summary());
 return all;
};
