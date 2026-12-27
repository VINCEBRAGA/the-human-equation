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
const often=[['Rarely',2],['Sometimes',4],['Often',7],['Nearly always',9]],more=[['No increase for now',0],['A bit more',2],['A lot more',4]];
const perHour=.5,box=$('lifeChartBody'),now={},want={},small=matchMedia('(max-width:600px)');let step=-1,hours=3,pick=null;
const today=v=>often[now[v]][1],goal=v=>Math.min(10,today(v)+more[want[v]][1]),gap=v=>goal(v)-today(v);
const done=()=>values.every(v=>now[v]!==undefined&&want[v]!==undefined);
const total=()=>values.reduce((sum,v)=>sum+gap(v),0);
const share=()=>total()?Math.min(1,hours*perHour/total()):0;
const gaps=()=>values.filter(v=>gap(v)>0).sort((a,b)=>gap(b)-gap(a));
// Every dimension that shares the largest gap. A tie is never reported as one winner.
const widest=()=>gaps().filter(v=>gap(v)===gap(gaps()[0]));
// The visitor decides where saved time goes. A single widest gap is only the starting suggestion.
const target=()=>pick!==null?pick:widest().length===1?widest()[0]:'';
const after=v=>today(v)+(target()?(target()===v?Math.min(gap(v),hours*perHour):0):gap(v)*share());
const list=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a[a.length-1];
function headline(){
 const w=widest();
 if(!w.length)return 'You chose no increase for now';
 return w.length===1?'Your widest gap is in '+w[0]:w.length<4?'Your widest gaps are in '+list(w):w.length+' areas share your widest gap';
}
const round=n=>String(Math.round(n*10)/10);
const point=(i,n)=>{const a=(i*360/7-90)*Math.PI/180;const r=small.matches?9.5:12.2;return [220+Math.cos(a)*r*n,172+Math.sin(a)*r*n]};
const shape=f=>values.map((v,i)=>point(i,f(v)).map(n=>n.toFixed(1)).join()).join(' ');
function drawing(){
 const axes=values.map((v,i)=>{const [x,y]=point(i,10),[tx,ty]=point(i,11.2),side=Math.abs(tx-220)<5?'middle':tx>220?'start':'end';
  return `<line x1="220" y1="172" x2="${x}" y2="${y}"/><text x="${tx}" y="${ty}" dominant-baseline="central" text-anchor="${side}">${v}</text>`}).join('');
 return `<svg viewBox="${small.matches?'0 48 440 240':'0 0 440 325'}" role="img" aria-label="Spider chart with seven dimensions, each from 0 to 10. The scores are listed below the chart."><g class="web">${[2.5,5,7.5,10].map(n=>`<polygon points="${shape(()=>n)}"/>`).join('')}${axes}</g>${gaps().length?`<polygon class="saved" points="${shape(after)}"/>`:''}<polygon class="today" points="${shape(today)}"/><polygon class="goal" points="${shape(goal)}"/></svg>`;
}
function words(){
 const v=target(),n=hours===1?'1 saved hour':hours+' saved hours';
 if(!gaps().length)return 'Your goals match your current ratings in all seven areas. The lines overlap because the numbers are the same. Only you know how that feels.';
 if(!hours)return 'No saved time right now, and that’s fine. Your chart still shows where you’d like more.';
 if(v){
  const left=hours-gap(v)/perHour;
  return `${n} a week could move ${v} from ${today(v)} to ${round(after(v))}. Your goal is ${goal(v)}.`+(left>0?` That leaves ${round(left)} ${left===1?'hour':'hours'} for something else.`:'');
 }
 return `Shared across every gap, ${n} a week could close about ${Math.round(share()*100)}% of the distance to your goals.`;
}
function refresh(){
 const v=target();
 $('lifeChartPicture').innerHTML=drawing();$('lifeChartWords').textContent=words();
 $('lifeChartTip').textContent=!gaps().length?'Is there anything about today that you’d like to keep?':v?`AI doesn’t have to be part of ${v} to help it. It could shorten a routine task and leave you more room for ${items[v][1]}.`:'Which part of your week would you still want to do yourself, even if AI could do it?';
 box.querySelectorAll('[data-pick]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pick===v)));
 if($('lifeChartPlan'))$('lifeChartPlan').textContent=v?'Plan a week around '+v+' →':'Open the week planner →';
 $('lifeChartScores').innerHTML=values.map(v=>`<li><strong>${v}</strong> today ${today(v)}${gaps().length?`, with saved time ${round(after(v))}`:''}, goal ${goal(v)}</li>`).join('');
}
function show(focus){
 if(step<0)box.innerHTML='<button type="button" class="primary" id="lifeChartStart">Draw my spider chart →</button>';
 else if(step<7){
  const v=values[step],group=(name,label,list,store)=>`<fieldset><legend>${label}</legend><div class="row">${list.map((x,i)=>`<button type="button" data-set="${name}" data-n="${i}" aria-pressed="${store[v]===i}">${x[0]}</button>`).join('')}</div></fieldset>`;
  box.innerHTML=`<p class="muted">${step+1} of 7 · ${v}</p><h3 id="lifeChartStep" tabindex="-1">“${items[v][0]}”</h3>${group('now','How often is this true lately?',often,now)}${group('want','Would you like more of this?',more,want)}<p id="lifeChartError" role="alert"></p><div class="row"><button type="button" class="primary" id="lifeChartNext">${step===6?'See my chart →':'Next →'}</button><button type="button" id="lifeChartBack">← Back</button></div>`;
 }else{
  const w=gaps();
  box.innerHTML=`<h3 id="lifeChartStep" tabindex="-1">${headline()}</h3><div id="lifeChartPicture"></div>
  <p class="chartKey"><span class="k1">Today</span>${w.length?'<span class="k2">With saved time</span>':''}<span class="k3">Goal</span></p>
  ${w.length?`<fieldset><legend>Where would you like your saved time to go?</legend><div class="row">${[...w,''].map(v=>`<button type="button" data-pick="${v}">${v||'Share it out'}</button>`).join('')}</div></fieldset>`:''}
  ${w.length?`<p>Try a time example. Each extra hour a week adds half a point, up to your goal. This is an assumption, not a prediction.</p>
  <label for="lifeChartHours">Hours free each week after checking AI’s work <output id="lifeChartOut" for="lifeChartHours">${hours}</output></label><input type="range" id="lifeChartHours" min="0" max="10" step="1" value="${hours}">`:''}
  <p id="lifeChartWords" role="status"></p>
  <p id="lifeChartTip"></p>
  <div class="row">${w.length?'<button type="button" class="primary" id="lifeChartPlan"></button>':''}<button type="button" id="lifeChartEdit">Change my answers</button><button type="button" id="lifeChartClear">Clear chart</button></div>
  <details><summary>See the scores</summary><ul id="lifeChartScores"></ul></details>
  <details><summary>How this chart works</summary><p>Scores show your choices, not how happy you are. “No increase for now” keeps your goal at today’s score. Your answers become points out of 10. Rarely is 2, Sometimes 4, Often 7 and Nearly always 9. “A bit more” sets a goal 2 points higher and “A lot more” sets it 4 higher, up to 10. Each weekly hour adds half a point to the area you choose, up to your goal. If you share it out, hours are split across your gaps by size.</p><p>These values are assumptions chosen for illustration. They haven’t been tested and can’t predict what will happen. Count hours after the time you spend checking AI’s work. This chart doesn’t use your quiz answers or the research simulations.</p></details>`;
  refresh();
 }
 if(focus)$('lifeChartStep')?.focus({preventScroll:true}),$('lifeChart').scrollIntoView({block:'start'});
}
box.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.set){
  (b.dataset.set==='now'?now:want)[values[step]]=+b.dataset.n;
  b.parentElement.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  $('lifeChartError').textContent='';return;
 }
 if(b.dataset.pick!==undefined){pick=b.dataset.pick;refresh();return}
 const v=values[step];
 if(b.id==='lifeChartStart'||b.id==='lifeChartEdit'){step=0;pick=null;show(true)}
 if(b.id==='lifeChartBack'){step--;show(step>=0);if(step<0)$('lifeChartStart').focus()}
 if(b.id==='lifeChartNext'){
  if(now[v]===undefined||want[v]===undefined){$('lifeChartError').textContent='Pick one answer for each question.';
   box.querySelector(now[v]===undefined?'[data-set=now]':'[data-set=want]').focus();
   return}
  step++;show(true);
 }
 if(b.id==='lifeChartPlan'){if(target())startWeek([target()]);else location.hash='ai'}
 if(b.id==='lifeChartClear'){values.forEach(x=>{delete now[x];delete want[x]});hours=3;pick=null;step=-1;show();$('lifeChartStart').focus()}
});
box.addEventListener('input',e=>{if(e.target.id==='lifeChartHours'){hours=+e.target.value;$('lifeChartOut').textContent=hours;refresh()}});
small.addEventListener('change',()=>{if(step===7)refresh()});
show();
return {
 open(){$('lifeChart').scrollIntoView({block:'start'});$('lifeChartTitle').focus({preventScroll:true})},
 summary(){
  if(step!==7||!done())return [];
  return [{kicker:'My spider chart',title:gaps().length?'Where I am and where I want to be':'I chose no increase for now',rows:[...values.map(v=>[v,`Today ${today(v)}, goal ${goal(v)} out of 10`]),...(gaps().length&&hours?[['With saved time',words()]]:[]),['Keep in mind','An illustration based on my answers and untested assumptions, not a prediction.']]}];
 }
};
})();
// app.js is a checksummed research input, so My Story is extended here.
// The quiz sections stay first because My Story attaches the profile card to them.
const storySections=discoverySections;
discoverySections=()=>{
 const all=storySections();
 all.splice(myStory()?.sections.length||0,0,...lifeChart.summary());
 return all;
};
