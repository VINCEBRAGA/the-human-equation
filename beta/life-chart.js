// Life chart: today, goal and a what-if for saved hours, on seven axes.
// Uses the seven dimensions in app.js. Answers stay in memory and are never sent.
window.lifeChart=(()=>{
const items={
 Meaning:['What I do most days fits what I believe in.','something that matters to you'],
 Money:['My work pays for the life I need.','work that pays'],
 Wellbeing:['The places where I live and work leave me rested, not drained.','rest and a calmer space'],
 Connection:['I show up well for the people in my life, and they show up for me.','time with people you care about'],
 Growth:['I’m getting better at something I care about.','learning and practice'],
 Freedom:['I have a say in how my day goes.','time you control'],
 Contribution:['I do things that make life easier for someone else.','helping someone']
};
const often=[['Rarely',2],['Sometimes',4],['Often',7],['Nearly always',9]],more=[['I’m happy as is',0],['A bit more',2],['A lot more',4]];
const perHour=.5,box=$('lifeChartBody'),now={},want={};let step=-1,hours=3;
const today=v=>often[now[v]][1],goal=v=>Math.min(10,today(v)+more[want[v]][1]),gap=v=>goal(v)-today(v);
const done=()=>values.every(v=>now[v]!==undefined&&want[v]!==undefined);
const total=()=>values.reduce((sum,v)=>sum+gap(v),0);
const share=()=>total()?Math.min(1,hours*perHour/total()):0;
const after=v=>today(v)+gap(v)*share();
const widest=()=>values.filter(v=>gap(v)>0).sort((a,b)=>gap(b)-gap(a)).slice(0,2);
const round=n=>String(Math.round(n*10)/10);
const point=(i,n)=>{const a=(i*360/7-90)*Math.PI/180;return [220+Math.cos(a)*12.2*n,172+Math.sin(a)*12.2*n]};
const shape=f=>values.map((v,i)=>point(i,f(v)).map(n=>n.toFixed(1)).join()).join(' ');
function drawing(){
 const axes=values.map((v,i)=>{const [x,y]=point(i,10),[tx,ty]=point(i,11.2),side=Math.abs(tx-220)<5?'middle':tx>220?'start':'end';
  return `<line x1="220" y1="172" x2="${x}" y2="${y}"/><text x="${tx}" y="${ty}" dominant-baseline="central" text-anchor="${side}">${v}</text>`}).join('');
 return `<svg viewBox="0 0 440 325" role="img" aria-label="Spider chart with seven dimensions, each from 0 to 10. The scores are listed below the chart."><g class="web">${[2.5,5,7.5,10].map(n=>`<polygon points="${shape(()=>n)}"/>`).join('')}${axes}</g><polygon class="saved" points="${shape(after)}"/><polygon class="today" points="${shape(today)}"/><polygon class="goal" points="${shape(goal)}"/></svg>`;
}
function words(){
 const w=widest();
 if(!w.length)return 'You’re happy with all seven as they are.';
 if(!hours)return 'Your widest gap is in '+w[0]+'. Move the slider to see what saved time could do.';
 return `${hours} saved ${hours===1?'hour':'hours'} a week could close about ${Math.round(share()*100)}% of the distance to your goals.`;
}
function refresh(){
 $('lifeChartPicture').innerHTML=drawing();$('lifeChartWords').textContent=words();
 $('lifeChartScores').innerHTML=values.map(v=>`<li><strong>${v}</strong> today ${today(v)}, with saved time ${round(after(v))}, goal ${goal(v)}</li>`).join('');
}
function show(focus){
 if(step<0)box.innerHTML='<button type="button" class="primary" id="lifeChartStart">Draw my spider chart →</button>';
 else if(step<7){
  const v=values[step],group=(name,label,list,store)=>`<fieldset><legend>${label}</legend><div class="row">${list.map((x,i)=>`<button type="button" data-set="${name}" data-n="${i}" aria-pressed="${store[v]===i}">${x[0]}</button>`).join('')}</div></fieldset>`;
  box.innerHTML=`<p class="muted">${step+1} of 7 · ${v}</p><h3 id="lifeChartStep" tabindex="-1">“${items[v][0]}”</h3>${group('now','How often is this true lately?',often,now)}${group('want','Would you like more of this?',more,want)}<p id="lifeChartError" role="alert"></p><div class="row"><button type="button" class="primary" id="lifeChartNext">${step===6?'See my chart →':'Next →'}</button><button type="button" id="lifeChartBack">← Back</button></div>`;
 }else{
  const w=widest();
  box.innerHTML=`<h3 id="lifeChartStep" tabindex="-1">${w.length?'Your widest gap is in '+w[0]:'You’re happy where you are'}</h3><div id="lifeChartPicture"></div>
  <p class="chartKey"><span class="k1">Today</span><span class="k2">With saved time</span><span class="k3">Goal</span></p>
  <label for="lifeChartHours">Hours AI could free up each week: <output id="lifeChartOut" for="lifeChartHours">${hours}</output></label><input type="range" id="lifeChartHours" min="0" max="10" step="1" value="${hours}">
  <p id="lifeChartWords" role="status"></p>
  <p>${w.length?`AI doesn’t have to be part of ${w[0]} to help it. It could shorten a routine task and leave you more room for ${items[w[0]][1]}.`:'Which part of your week would you still want to do yourself, even if AI could do it?'}</p>
  <div class="row">${w.length?'<button type="button" class="primary" id="lifeChartPlan">Plan a week around '+w.join(' and ')+' →</button>':''}<button type="button" id="lifeChartEdit">Change my answers</button><button type="button" id="lifeChartClear">Clear chart</button></div>
  <details><summary>See the scores</summary><ul id="lifeChartScores"></ul></details>
  <details><summary>How this chart works</summary><p>Your answers become points out of 10. Rarely is 2, Sometimes 4, Often 7 and Nearly always 9. “A bit more” sets a goal 2 points higher and “A lot more” sets it 4 higher, up to 10. Saved hours are shared across your gaps by size, and each weekly hour adds half a point.</p><p>These values are assumptions chosen for illustration. They haven’t been tested and can’t predict what will happen. Count hours after the time you spend checking AI’s work. This chart doesn’t use your quiz answers or the research simulations.</p></details>`;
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
 const v=values[step];
 if(b.id==='lifeChartStart'||b.id==='lifeChartEdit'){step=0;show(true)}
 if(b.id==='lifeChartBack'){step--;show(step>=0);if(step<0)$('lifeChartStart').focus()}
 if(b.id==='lifeChartNext'){
  if(now[v]===undefined||want[v]===undefined){$('lifeChartError').textContent='Pick one answer for each question.';return}
  step++;show(true);
 }
 if(b.id==='lifeChartPlan')startWeek(widest());
 if(b.id==='lifeChartClear'){values.forEach(x=>{delete now[x];delete want[x]});hours=3;step=-1;show();$('lifeChartStart').focus()}
});
box.addEventListener('input',e=>{if(e.target.id==='lifeChartHours'){hours=+e.target.value;$('lifeChartOut').textContent=hours;refresh()}});
show();
return {
 open(){$('lifeChart').scrollIntoView({block:'start'});$('lifeChartTitle').focus({preventScroll:true})},
 summary(){
  if(!done())return [];
  return [{kicker:'My spider chart',title:'Where I am and where I want to be',rows:[...values.map(v=>[v,`Today ${today(v)}, goal ${goal(v)} out of 10`]),['With saved time',words()],['Keep in mind','An illustration based on my answers and untested assumptions, not a prediction.']]}];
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
