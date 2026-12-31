// Seven choices, one profile, one blend. Content lives in profiles-data.js. Answers stay in this tab.
const profiles=heProfiles.slice(0,7),blends=heProfiles.slice(7),artFiles=parent.artFiles
const questions=[
['Your evening plans just fell through. What’s your first thought?',[3,'Time to try that recipe I saved ages ago.'],[1,'Great, I can put tonight’s budget toward my rainy-day fund.'],[0,'Who’s free for a last-minute dinner?']],
['You can pick one perk at a new job. Which wins?',[6,'Work on something I believe in.'],[2,'Choose my own hours.'],[1,'A little more in every paycheck.']],
['AI just turned a two-hour chore into ten minutes. Where does the time go?',[5,'Help a teammate who’s buried in work.'],[3,'Learn how the tool works so I can do more with it.'],[2,'Close the laptop. I’ll decide when I’m outside.']],
['It’s been a long week. What would make Friday feel good?',[4,'A hot shower, fresh sheets and an early night.'],[6,'An hour on the personal project I keep putting off.'],[3,'Finally getting the hang of something tricky.']],
['You’re moving out. What gets your last free hour?',[0,'One last coffee with my favorite neighbor.'],[5,'Putting together a handy guide for the next tenant.'],[6,'Recording a few memories of this place before I go.']],
['A friend offers you a spare ticket to a big weekend event. Your favorite option?',[1,'Skip it and put the travel money into savings.'],[4,'Pass it on and have a slow weekend at home.'],[5,'Join the volunteer crew and help run the day.']],
['You’ve got a day off in a town you’ve never visited. Where do you start?',[2,'Pick a street and follow whatever looks interesting.'],[0,'Ask an old friend who lives nearby to show me around.'],[4,'Find a quiet spot by the water and take it easy.']]
]
const logo='<svg class="logo" viewBox="0 0 44 44" aria-hidden="true" fill="none" stroke="#183C34" stroke-width="1.45"><circle cx="22" cy="22" r="20"/><circle cx="22" cy="13" r="4" fill="#183C34" stroke="none"/><path d="M2 20Q20 19 28 41M3 25Q15 24 22 42M6 33Q12 32 15 41M42 20Q30 19 22 29M41 26Q32 26 25 34M39 32Q31 33 28 40"/></svg>'
const main=document.querySelector('main'),answers=[]
let current=0,mode='home',last=0,saved='home'
let first=null,second=null,story=null
// Points from the tie-break questions. They count toward the lead and the blend, never toward the seven answers.
const extra=[]
window.readStory=()=>{
 if(!story)return null;
 const a=window.current?.(), on=a&&parent.heReturn?.dateFor(a.answers,a.extra);
 if(!on)return story;
 const [section,...rest]=story.sections;
 return {...story,sections:[{...section,rows:[...section.rows,['My chosen day',dateLabel(on)]]},...rest]};
}
function fillArt(){document.querySelectorAll('[data-art]').forEach(x=>{if(x.getAttribute('src'))return;
 const n=x.dataset.art,art=(parent.posterFiles||artFiles)[n];
 if(parent.cardURL){if(x.className==='scene')x.loading='lazy';x.src=parent.cardURL(n)}
 else if(art)x.src='data:image/png;base64,'+art;
})}
// A shared link opens on the first question, so that screen says what the quiz is and has no way out but forward.
function draw(s){
 const arriving=mode==='quiz'&&current===0&&!first;
 document.querySelector('header .welcome').hidden=!arriving;
 for(const e of document.querySelectorAll('header b,header button'))e.hidden=arriving;
 main.innerHTML=s;fillArt();let h=main.querySelector('h1');h.tabIndex=-1;if(frameElement&&frameElement.getBoundingClientRect().width&&!frameElement.closest('[hidden],[inert]')){h.focus({preventScroll:true});scrollTo(0,0);parent.scrollTo(0,0)}}
const picture=(n,cls='scene')=>`<img class="${cls}" width="1080" height="${cls==='scene'?860:1350}" alt="${cls==='scene'?'':heProfiles[n].name+', illustrated card. '+heProfiles[n].caption}" data-art="${n}">`
function home(){mode='home';draw(`<section><div><small>7 profiles · 21 blends</small><h1>Being better at being human.</h1><p>A free evening. A little extra cash. A day with no plans. Find out what you keep choosing when you can’t have it all.</p><button class=go onclick="quiz(0)">${answers.length?'Pick up where I left off':'Find my profile'} →</button></div>${picture(0)}</section><p>Seven choices, plus up to three more if it’s close. About two minutes. Go with what you’d really do, even if it’s staying in your pajamas.</p>`)}
// Changing an answer clears the old result. Looking back at an answer keeps it.
function pick(n,id){if(answers[n]!==undefined&&answers[n]!==id){second=null;extra.length=0;if(!first&&story){story=null;parent.forgetProfile?.()}}if(n===0 && !first && answers[n]===undefined)parent.heMilestone?.('profile-start');answers[n]=id;n===6?finish():quiz(n+1)}
function quiz(n){mode='quiz';current=n;let [q,...opts]=questions[n];draw(`<article><small>${first?'Player two · ':''}Choice ${n+1} of 7</small><progress aria-label="Profile quiz progress" aria-valuetext="Question ${n+1} of 7" value="${n+1}" max="7"></progress><h1><span class="sr">Question ${n+1} of 7. </span>${q}</h1>${opts.map(([id,t],j)=>`<button class=option aria-pressed="${answers[n]===id}" onclick="pick(${n},${id})"><i aria-hidden="true">${'ABC'[j]}</i><span>${t}${answers[n]===id?'<span class="selected" aria-hidden="true">✓ Selected</span>':''}</span></button>`).join('')}${n||first?`<button class=plain onclick="${n?'quiz('+(n-1)+')':'handoff()'}">← Back</button>`:''}</article>`)}
const tally=()=>profiles.map((_,i)=>answers.filter(x=>x===i).length)
// An answer that picks the lead adds one. An answer that only picks the blend adds a half,
// so choosing a runner-up can never reopen the question of who leads.
function totals(){
 const t=tally();
 extra.forEach((id,n)=>{
  const max=Math.max(...t),settled=max>=3||n>0;
  t[id]+=settled&&t.filter(v=>v===max).length===1?.5:1;
 });
 return t;
}
function leaders(){let t=totals();return t.flatMap((v,i)=>v===Math.max(...t)?[i]:[])}
function runners(i){let t=totals().map((v,k)=>k===i?-1:v);return t.flatMap((v,k)=>v===Math.max(...t)?[k]:[])}
// Two of seven answers is thin evidence. A close result earns up to three extra questions,
// offering only the priorities still in contention, in the order of the profiles list.
const deciders=[
['You get one free Saturday this month. What goes in first?',['Lunch with someone I miss.','Sorting out my bills, or a paid shift.','Nothing. I want to wake up and decide.','A few hours learning something new.','Sleep, a walk and no alarms.','Helping someone move, fix or finish something.','Something that matters to me, even if no one sees it.']],
['You can protect one hour a week for a whole year. What is it for?',['A standing call with someone I love.','Getting ahead with my money.','Keeping it open, so I can choose each time.','Getting better at one skill.','Real rest.','Being useful to someone who needs a hand.','Something I’ll be proud to look back on.']],
['Someone describes your week in one line. Which would please you most?',['“They made time for their people.”','“They’ve put something aside.”','“They did it their own way.”','“They tried something new.”','“They looked after themselves.”','“They made someone’s day easier.”','“They spent it on what they believe in.”']]
]
// One priority stands alone when it has three or more points and nothing else came up twice.
// That gives one of the seven single profiles. Every other result is a blend.
function solo(){const t=totals().sort((a,b)=>b-a);return t[0]>=3&&t[1]<=1}
function contenders(){
 if(solo())return [];
 const base=tally();
 if(!extra.length&&Math.max(...base)<3)return base.flatMap((v,i)=>v?[i]:[]);
 const top=leaders();
 if(top.length>1)return top;
 const next=runners(top[0]);
 return next.length>1?next:[];
}
function finish(){
 const ids=contenders();
 if(!ids.length)return result(leaders()[0]);
 mode='tie';
 const [q,lines]=deciders[extra.length];
 draw(`<article><small>${first?'Player two · ':''}Tie-breaker ${extra.length+1}</small><h1>${q}</h1><p>${extra.length?'Nearly there. One more to separate what’s left.':'It’s close. This helps us tell your top priorities apart.'}</p>${ids.map((i,k)=>`<button class=option onclick="settle(${i})"><i aria-hidden="true">${'ABCDEFG'[k]}</i><span>${lines[i]}</span></button>`).join('')}<button class=plain onclick="unsettle()">← Back</button></article>`);
}
function settle(i){extra.push(i);finish()}
function unsettle(){if(extra.length){extra.pop();finish()}else quiz(6)}
function comboIndex(a,b){let [x,y]=[a,b].sort((u,v)=>u-v);return x*(13-x)/2+y-x-1}
function cardID(i,j){return j===null?i:7+comboIndex(i,j)}
const label=(i,s)=>heProfiles[cardID(i,s)].name
const priorities=()=>[last,second].filter(x=>x!==null).map(x=>profiles[x].picks[0])
// Plain-language descriptions of the 21 answer options. Question and dimension
// IDs identify a choice independently of option order. Points come only from tally().
const moments = [
  ['A free evening', {
    0: ['find someone to have dinner with', 'The first thing you looked for was someone to share the evening with. That’s why we counted Connection.', 'Would you still want company if it meant a quiet meal at home?'],
    1: ['put the evening’s budget into savings', 'We counted Money because the canceled plan became a chance to build a reserve.', 'Was the appeal having money for later, or did you simply want a night in?'],
    3: ['try the recipe you saved', 'We counted Growth because the free time gave you an opening to try something you’d been saving for later.', 'Was it the chance to try something new or the pleasure of making that particular dish?']
  }],
  ['A new job', {
    2: ['set your own working hours', 'We counted Freedom because this perk puts the timing of your work in your hands.', 'What would you use the flexibility for if the number of working hours stayed the same?'],
    6: ['work on something you believe in', 'We counted Meaning because this perk is about what the work is for.', 'What would the work need to stand for to be worth it?'],
    1: ['take a bigger paycheck', 'We counted Money because this perk changes what you take home each payday.', 'If your regular costs were already covered, would you still pick the extra pay?']
  }],
  ['Time saved by AI', {
    5: ['help a teammate with the time AI freed up', 'We counted Contribution because the time you saved went toward someone else’s workload.', 'If your teammate had less on their plate, would you still spend the extra time helping?'],
    3: ['learn how the AI tool works', 'We counted Growth because you used time saved by the tool to understand it better.', 'Would you still want to understand the tool if it saved you no more time?'],
    2: ['leave your next move open after closing the laptop', 'We counted Freedom because you left the next decision open, even after closing the laptop.', 'Would the time feel as good if someone else chose how you spent it?']
  }],
  ['Friday night', {
    4: ['turn in early after a long week', 'An early night makes space for recovery at the end of the week. We counted that as Wellbeing.', 'What would a good night’s rest make possible tomorrow?'],
    6: ['spend an hour on a project you’d put off', 'We counted Meaning because you returned to a project of your own. Learning something could be part of it too.', 'What makes this project worth returning to, even after a long week?'],
    3: ['get the hang of something tricky on Friday', 'We counted Growth because the reward in this option is mastering a difficult step.', 'Which part appealed more, the challenge or the satisfaction of finally getting it?']
  }],
  ['Moving day', {
    6: ['record memories of the place you were leaving', 'We counted Meaning because you chose to keep a memory of a place before leaving it.', 'Which memory would you still want to keep if no one else ever saw it?'],
    0: ['have one last coffee with your neighbor', 'We counted Connection because you used the last hour to be with someone nearby.', 'Was it a chance to say goodbye, or a friendship you’d like to keep going?'],
    5: ['leave a guide for the next tenant', 'We counted Contribution because the guide could help someone who comes after you.', 'What do you wish someone had told you when you first arrived?']
  }],
  ['A weekend event', {
    1: ['skip the event and save the travel money', 'We counted Money because what you’d have spent on the day goes into savings.', 'Would you do the same if getting there cost nothing?'],
    5: ['join the volunteer crew at the event', 'We counted Contribution because joining the crew gives you a role in making the event happen.', 'Was it the chance to lend a hand, the company of the crew, or a little of both?'],
    4: ['have a slow weekend at home', 'We counted Wellbeing because you chose rest over a busy weekend.', 'Would you choose the same if you’d had a quiet week?']
  }],
  ['A new town', {
    0: ['ask an old friend to show you around', 'We counted Connection because exploring the town also gave you a chance to spend time with an old friend.', 'Would you still meet up if your friend knew as little about the town as you did?'],
    2: ['explore a new town without a route', 'We counted Freedom because you left yourself room to change direction along the way.', 'Was the appeal discovering a new place or being able to change your mind at any turn?'],
    4: ['rest somewhere quiet by the water', 'We counted Wellbeing because this option puts a quiet pause at the start of your day off.', 'Would you still choose the quiet spot if you arrived feeling refreshed?']
  }]
];
const listOf = items => new Intl.ListFormat('en', {style:'long', type:'conjunction'}).format(items);
const dimension = i => profiles[i].picks[0];

function explainChoices(i,j) {
  const scores = tally();
  const rows = answers.map((id,q) => {
    const [context,options] = moments[q], [action,why,prompt] = options[id];
    const alternatives = questions[q].slice(1).filter(o => o[0] !== id);
    return {q, id, context, action, why, prompt, question:questions[q][0], answer:line(answers,q),
      alternatives:alternatives.map(o => o[0])};
  });
  const selected = id => rows.filter(r => r.id === id);
  const actions = id => listOf(selected(id).map(r => r.action));
  const name = dimension(i);
  const lead = 'You chose to ' + actions(i) + '.';
  const times = id => scores[id] + ' of your seven choices' + (extra.includes(id)
    ? (extra.length === 1 ? ' and your tie-breaker' : ' and ' + extra.filter(x => x === id).length + ' of your ' + extra.length + ' tie-breakers') : '');
  const reason = name + ' came up in ' + times(i) + '.';
  const companion = j === null ? '' : 'You also chose to ' + actions(j) + '.';
  const pairing = j === null ? '' : dimension(j) + ' came next, with ' + times(j) + '.';
  // Prefer a real head-to-head choice. Some pairs never share a question.
  const joint = j === null ? [] : rows.filter(r => [i,j].includes(r.id) &&
    r.alternatives.includes(r.id === i ? j : i));
  // When there is no direct comparison, feature an answer whose alternative
  // actually came up elsewhere. This changes the example, never the score.
  const pool=joint.length ? joint : selected(j===null?i:j);
  const focus=pool.find(r=>r.alternatives.some(id=>scores[id]>0)) || pool[0];
  const met = rows.some(r=>r.alternatives.includes(i) && r.alternatives.includes(j));
  const across = j !== null && !joint.length
    ? 'Your picks for ' + name + ' and ' + dimension(j) + ' came in separate situations. ' +
      (met ? 'When both appeared together, you chose something else.' : 'No question offered both together.') : '';
  return {lead, reason, companion, pairing, rows, focus, across, scores};
}

function explore(profile) {
 return `<div class="further"><p>${profile.reading}</p>
   <p class="alternate"><strong>Another possibility</strong> · ${profile.alternative}</p>
   <small>Explore your possibilities</small><p class="reflection">${profile.reflect}</p></div>`;
}

function choiceDetails(r) {
 const definitions=[
   'Time with people who help you feel you belong.',
   'What you earn, save or set aside for the unexpected.',
   'Room to choose how you spend your time.',
   'Trying something new or getting better with practice.',
   'Making time for rest and recovery.',
   'Making something easier for another person.',
   'A link to a memory, a purpose or something you care about.'
 ];
 return `<details class="trail"><summary>Your seven dimensions</summary>
  <p>Each priority appeared in three questions and met each other priority once. A single changed answer can change which priority leads. Each answer counted once. Tie-break answers are shown separately. They only separate priorities that are tied or close. A zero means you chose something else each time this option appeared.</p>
  <dl>${r.scores.map((n,id)=>`<div><dt>${dimension(id)} · ${n} of 3${extra.includes(id)?' + '+extra.filter(x=>x===id).length+' tie-break':''}</dt><dd>${definitions[id]}</dd></div>`).join('')}</dl></details>
 <details class="trail"><summary>See all seven answers</summary>
  <p>Here’s how we counted each answer. You know best why you chose it.</p>
  <ol>${r.rows.map(row=>`<li><strong>${row.context} · ${dimension(row.id)}</strong><p>${row.question}</p>
   <p class="answer">“${row.answer}”</p><p>${row.why}</p></li>`).join('')}</ol></details>`;
}

function spotlight(r) {
 const row=r.focus;
 const alternatives=questions[row.q].slice(1).filter(([id])=>id!==row.id);
 const options=alternatives.map(([id])=>moments[row.q][1][id][0]).join(' or ');
 return `<div class="moment"><small>A choice to revisit · ${row.context}</small>
    <h2>${row.question}</h2><p class="answer">“${row.answer}”</p>
    <p>${row.why} You could also have chosen to ${options}.</p>
    ${r.across?'<p>'+r.across+'</p>':''}<p class="reflection">${row.prompt}</p></div>`;
}

// One name everywhere: the blend when there is one, otherwise the single profile.
function remember(i,r){
 const x=profiles[i],n=cardID(i,second),b=second===null?null:profiles[second],me=heProfiles[n];
 story={name:me.name,picks:priorities(),card:n,caption:me.name,sections:[{kicker:'My profile today',title:me.name,rows:[
  ['In a line',me.quote],['What I chose',[r.lead,r.companion].filter(Boolean).join(' ')],['How it was decided',[r.reason,r.pairing].filter(Boolean).join(' ')],['One way this could look',me.story],['Another possibility',me.alternative],
  ['My priority',x.picks[0]],['What came next',b&&b.picks[0]],
  ['Explore your possibilities',me.reflect],['Worth noticing',me.notice,'cost'],['Something to try',me.step,'gain'],['Where AI could help',me.ai],['Keep in mind','A few choices can’t tell us your reasons or predict what you’ll do.']]}]}
}
function gallery(){if(mode==='gallery')return;mode='gallery';draw(`<nav><small>Field guide</small><button class=plain onclick="resume()">← Return</button></nav><h1>Meet the seven profiles</h1><div class=grid>${profiles.map((x,i)=>`<button class="illustrated" onclick="result(${i},true)">${picture(i)}<small>${x.picks[0]}</small><h2>${x.name}</h2>${x.quote}</button>`).join('')}</div><button class=go onclick="${answers.length?'resume()':'quiz(0)'}">${answers.length?'Pick up where I left off':'Find my profile →'}</button>`)}
document.querySelector('header button').addEventListener('click',()=>{if(mode!=='gallery'&&mode!=='preview')saved=mode},true)
function resume(){({compare,handoff,home,tie:finish,result:()=>result(last)}[saved]||(()=>quiz(current)))()}
const boxes=(x,own)=>`<div class=grid>${[['Worth noticing',x.notice],...(own?[]:[['Try this week',x.step]]),['You & AI',x.ai]].map(([k,t])=>`<div class=box><small>${k}</small><p>${t}</p></div>`).join('')}</div>`
function cardActions(n){const touch=navigator.maxTouchPoints>0;return `<div class="actions"><button style="${touch?'display:none':''}" onclick="keepCard(${n})">Save card ↓</button><button onclick="parent.openCardShare(${n})">Share card</button></div><p id="notice" role="status">${touch?'Tap Share card to save or share the picture.':'Sharing sends the picture, its name and a link to the quiz.'} Your answers stay here.</p>`}
function result(i,preview=false){
 const justFinished=!preview && !first && (mode==='tie'||(mode==='quiz' && current===6));
 if(!preview){
  if(last!==i)second=null;
  last=i;mode='result';
  const ids=runners(i);
  second=solo()||ids.length>1?null:ids[0];
 }else mode='preview';
 const x=profiles[i],n=preview?i:cardID(i,second);
 const r=preview?null:explainChoices(i,second);
 if(!preview&&!first)remember(i,r);
 if(justFinished)parent.heMilestone?.('profile-complete');
 const nav=preview?'<button onclick="gallery()">← All profiles</button><button class=go onclick="'+(answers.length?'resume()':'quiz(0)')+'">'+(answers.length?'Back to my quiz':'Find my profile')+' →</button>':'<button class=plain onclick="quiz(6)">Review choices</button><button class=plain onclick="resetAll()">Clear quiz &amp; restart</button>';
 const me=heProfiles[n];
 const hero=`<section class="hero"><div><small>${preview?'Field guide · '+dimension(i):'Your profile today'}</small>
   <h1>${me.name}</h1>${preview?'':'<p class="led">Led by '+dimension(i)+(second===null?'':', with '+dimension(second))+'</p>'}<h2>${me.quote}</h2><p class="personal">${preview?x.story:me.story}</p>
   ${preview?'':'<button class="go share" onclick="parent.openCardShare('+n+')">Share card</button>'}</div>
   <figure>${picture(n,'postcard')}</figure></section>`;
 const research=window.profileResearch?.panel(preview?x.picks:priorities(),!preview) || '';
 if(preview)return draw(hero+`<div class="interpret">${explore(x)}</div>${research}
  <p class="limits">This profile is for reflection only.</p>${cardActions(n)}${boxes(x)}<nav>${nav}</nav>`);
 const past=first?null:parent.heReturn?.previous(answers,extra);
 // Two things to do: share the card, or try one small change. Everything else is a tap away.
 draw(`<div class="printbrand">${logo}Lifny · My Life with AI</div>${hero}
  ${past?'<p class="past">'+past+'</p>':''}
  <div class="box week"><small>One small change</small><h2>${heProfiles[n].step}</h2>${first?'':'<div id="keep" tabindex="-1"></div>'}</div>
  ${first?toolsPanel():''}
  <div class="box why"><small>Why this profile</small><p class="chose">${r.lead} ${r.companion}</p><p class="reason">${r.reason} ${second===null?'Nothing else came up more than once.':r.pairing}</p></div>
  <details class="fold"><summary>Read more about my result</summary>
   <div class="interpret">${explore(me)}</div>
   ${second===null?'':'<div class="moment behind"><small>The two priorities behind it</small>'+[i,second].map(k=>'<h2>'+dimension(k)+'</h2><p>'+profiles[k].reading+'</p>').join('')+'</div>'}
   ${spotlight(r)}${boxes(heProfiles[n],true)}${choiceDetails(r)}${research}</details>
  ${first?'':`<details class="fold ways"><summary>More ways to use my result</summary>
   <div class="actions"><button style="${navigator.maxTouchPoints>0?'display:none':''}" onclick="keepCard(${n})">Save card ↓</button><button onclick="parent.location.hash=&quot;summary&quot;">See my story</button><button onclick="parent.startWeek(priorities())">Plan my week →</button><button onclick="parent.lifeChart.open()">Draw my spider chart ↓</button><button onclick="shareText()">Copy as text</button><button onclick="print()">Print / save PDF with personal choices</button></div>
   <p id="notice" role="status">Sharing sends the picture, its name and a link to the quiz. Your answers stay here.</p><div id=message role=status></div>${toolsPanel()}</details>`}
  <div class="printanswers"><h2>My seven answers</h2><ol>${r.rows.map(row=>'<li>'+row.question+' “'+row.answer+'” ('+dimension(row.id)+')</li>').join('')}</ol>${extra.length?'<p>Tie-breakers: '+listOf(extra.map(dimension))+'.</p>':''}<p>Related research is listed at www.lifny.com under The Science. It does not validate this profile.</p></div>
  <p class="limits">This profile is for reflection only. A few choices can’t tell us your reasons or predict what you’ll do.</p>
  <nav>${nav}</nav><div class="printfoot"><strong>Being better at being human.</strong>For reflection, not prediction.</div>`);
 if(!first)keepPanel(n);
 // Have the picture ready before someone taps Share card.
 parent.needCard?.(n);
}
// Opt-in only. Nothing is kept until the visitor presses the button.
// Local dates keep their meaning across daylight-saving changes.
const weekDate=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const dateLabel=iso=>new Date(iso+'T12:00:00').toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'short'});
// Each line corresponds to a card in profiles-data.js. Messages are editable drafts,
// separate from profile sharing. No personal notes or answers are interpolated.
const invitations=[
 'Dinner together? You choose the place this time.',
 'Can we swap one idea for making everyday expenses easier to manage?',
 'Coffee together? Let’s keep the rest of the day open.',
 'Want to spend twenty minutes trying something new together?',
 'I’d love to join you for the first half hour. Would that work?',
 'I have an hour to lend a hand. What would help?',
 'What’s something you love doing just for yourself?',
 'Supper at mine? I’ll make the main dish. Could you bring a side?',
 'Lunch at noon? Let’s leave the afternoon open.',
 'Want to learn something together and compare notes?',
 'A quiet evening at home together? I’ll put the kettle on.',
 'I’m running errands. Is there anything I could pick up for you?',
 'Is there a family story you’d like to tell me over tea?',
 'How about a short outing close to home? Let’s keep it simple.',
 'Can I ask how you learned to do a small repair yourself?',
 'Want to take a break together? A short walk would be lovely.',
 'I’ve got a little time to spare. Would a lift be useful?',
 'I’m bringing out a favorite old keepsake. Want to show me one of yours?',
 'Want to explore somewhere new for an hour and see what we discover?',
 'Shall we head out for a walk and pick the route as we go?',
 'I can help with one thing. Can we agree on a finish time?',
 'Want to visit a place that means something to us? We can leave the rest open.',
 'Want to try a beginner session with me? We can go at our own pace.',
 'Can I show you something I just learned? Then you can have a go.',
 'I’ve been looking into something interesting. Could I share a short note with you?',
 'Shall we take a proper tea break together?',
 'Would you like to join me for ten quiet minutes?',
 'Want to spend a little time fixing up something in our neighborhood?'
];
function addWeekTools(n,keep,box){
 const saved=keep.dateFor(answers,extra), date=box.querySelector('#tryDate');
 const next=new Date();next.setHours(12,0,0,0);
 for(let i=0;i<7;i++){
  const iso=weekDate(next);
  if(keep.withinWeek(answers,extra,iso))date.add(new Option(dateLabel(iso),iso));
  next.setDate(next.getDate()+1);
 }
 if(saved && !Array.from(date.options).some(o=>o.value===saved))date.add(new Option(dateLabel(saved),saved));
 date.value=saved;
 const edit=box.querySelector('#saveDate'), message=box.querySelector('#inviteText'),status=box.querySelector('#inviteStatus');
 const draft=()=>date.value&&n===8?'Lunch at noon on '+dateLabel(date.value)+'? Let’s leave the afternoon open.':
  invitations[n]+(date.value?' Would '+dateLabel(date.value)+' work for you?':'');
 const reset=()=>{message.value=draft();message.dataset.edited='';status.textContent=''};
 reset();
 date.onchange=()=>{
  if(edit)edit.hidden=date.value===saved;
  if(!message.dataset.edited)reset();
  else status.textContent='Check the day in your edited message before copying.';
 };
 if(edit)edit.onclick=()=>{
  if(!keep.changeDate(answers,extra,date.value))box.querySelector('#dateStatus').textContent='Couldn’t update this browser. Please try again.';
  else {const s=box.querySelector('#dateStatus');s.textContent='Day updated.';s.focus()}
 };
 box.querySelector('#resetInvite').onclick=()=>{reset();message.focus()};
 message.oninput=()=>{message.dataset.edited='yes';status.textContent=''};
 box.querySelector('#copyInvite').onclick=async()=>{
  const words=message.value.trim();
  if(!words){status.textContent='Write a message first.';message.focus();return}
  try{await navigator.clipboard.writeText(words);status.textContent='Invitation copied. Paste it into a chat when you’re ready.'}
  catch{message.focus();message.select();status.textContent='The message is selected. Use Copy on your device.'}
 };
}
const datePicker=kept=>`<div class="dateRow"><label for="tryDate">When could you try it?</label>
<select id="tryDate"><option value="">I’ll decide later</option></select>
${kept?'<button id="saveDate" hidden>Update day</button>':''}</div><p class="fine" tabindex="-1" id="dateStatus" role="status"></p>`;
const extraTools=`<div class="weekTools"><button class="planTime" onclick="parent.startWeek(priorities())">Find time with or without AI →</button>
<details class="friendDraft"><summary>Invite a friend</summary>
<label for="inviteText">Your message</label><textarea id="inviteText" rows="4" maxlength="400" autocomplete="off" aria-describedby="inviteHelp"></textarea>
<p id="inviteHelp" class="fine">Only this message is copied. Nothing is sent. Your draft stays in this tab.</p>
<div class="actions"><button id="copyInvite">Copy invitation</button><button id="resetInvite" class="plain">Reset message</button></div>
<p id="inviteStatus" class="fine" role="status"></p></details></div>`;

function keepPanel(n,focus){
 const box=document.querySelector('#keep'),keep=parent.heReturn;
 if(!box||!keep)return;
 const due=keep.dueFor(answers,extra);
 const custom=box.querySelector('#inviteText'), wasOpen=box.querySelector('.friendDraft')?.open;
 document.querySelector('.week h2').textContent=keep.stepFor(answers,extra)||heProfiles[n].step;
 box.innerHTML=datePicker(!!due)+(due?`<p role="status"><strong>Kept in this browser.</strong> Come back on ${due} to check in.</p><div class="actions"><button class=go onclick="parent.heReturn.calendar()">Add a calendar reminder ↓</button><button class=plain onclick="parent.heReturn.forget();keepPanel(${n},true)">Forget this</button></div><p class="fine">This reminder is for your check-in seven days after saving. It includes your small change and leaves out your answers.</p>`
  :`<button class=go onclick="tryWeek(${n})">Try this for a week →</button><p class="fine" id="keepNote">Keep your profile, answers and chosen day in this browser for a check-in next week. Anyone using this browser can see them. You can forget them at any time.</p>`)+extraTools;
 addWeekTools(n,keep,box);
 if(due&&wasOpen)box.querySelector('.friendDraft').open=true;
 if(due&&custom?.dataset.edited){
  const input=box.querySelector('#inviteText');
  input.value=custom.value;input.dataset.edited='yes';
  box.querySelector('.friendDraft').open=wasOpen;
 }
 if(focus)box.focus({preventScroll:true});
}
function tryWeek(n){
 if(parent.heReturn.save(answers,extra,last,n,{on:document.querySelector("#tryDate").value}))keepPanel(n,true);
 else document.querySelector('#keepNote').textContent='This browser can’t keep your result. Share or save your card instead.';
}
// Called from the home page for a returning visitor.
// The planner in AI & Me keeps and updates the same weekly record as this page.
window.draftDay=()=>mode==="result"&&!first?document.querySelector("#tryDate")?.value||"":"";
window.current=()=>{
 if(!story)return null;
 const a=first||{a:answers,x:extra,i:last,s:second};
 return {answers:[...a.a],extra:[...a.x],lead:a.i,card:cardID(a.i,a.s)};
}
window.refreshKeep=()=>{if(mode==='result'&&!first)keepPanel(cardID(last,second))}
window.openSaved=(a,x)=>{mode='home';first=null;story=null;second=null;answers.splice(0,answers.length,...a);extra.splice(0,extra.length,...x);current=6;result(leaders()[0])}
window.retake=()=>{first=null;story=null;second=null;answers.length=extra.length=0;parent.forgetProfile?.();quiz(0)}
// A printed copy includes the folded reading.
addEventListener('beforeprint',()=>document.querySelectorAll('.fold:not(.ways):not([open])').forEach(d=>{d.open=true;d.dataset.shut=''}))
addEventListener('afterprint',()=>document.querySelectorAll('[data-shut]').forEach(d=>{d.open=false;delete d.dataset.shut}))
async function shareText(){let x=heProfiles[cardID(last,second)],s='My Lifny profile today: '+x.name+'. '+x.quote+' My Life with AI. Being better at being human. https://www.lifny.com/#profile';let m=document.querySelector('#message');try{await navigator.clipboard.writeText(s);m.textContent='Copied. '+s}catch{m.textContent='Copy this to share it. '+s}}
const waiting=()=>parent.document.documentElement.dataset.ready?'This card did not load. Save My Story before reloading the page.':'The card is still loading. Try again in a moment.'
function keepCard(n){if(!parent.saveCard?.(n))document.querySelector('#notice').textContent=waiting()}

function line(a,j){return questions[j].slice(1).find(o=>o[0]===a[j])[1]}
// Two people, one device. Player one's result stays in My Story and can be restored.
function saveFirst(){first={a:answers.slice(),x:extra.slice(),i:last,s:second};answers.length=extra.length=0;second=null;current=0;handoff()}
function restoreFirst(){answers.splice(0,7,...first.a);extra.splice(0,extra.length,...first.x);last=first.i;second=first.s;current=6;first=null;result(last)}
function handoff(){mode='handoff';draw(`<article><small>Player two · same device</small><h1>Your turn.</h1><p>Make your own choices. You’ll see your result first. Then you can compare answers, or clear yours without showing them.</p><button class=go onclick="quiz(0)">Take my turn →</button> <button class=plain onclick="restoreFirst()">Back to player one</button> <button class=plain onclick="resetAll()">Clear both &amp; exit</button></article>`)}
function resetAll(){story=null;first=null;answers.length=extra.length=0;parent.heReturn?.forget();current=0;second=null;saved='home';parent.forgetProfile?.();home()}
function toolsPanel(){return first?`<div class="box duo"><small>Player two</small><h2>Ready to swap answers?</h2><p>With both of you here, see all your answers side by side.</p><button class=go onclick="compare()">Compare our answers →</button> <button class=plain onclick="restoreFirst()">Clear mine, back to player one</button></div>`:`<div class="grid tools"><div class="box"><small>Explore Possibilities</small><h2>Would you choose the same for Alex?</h2><p>Alex has five free hours. Try the decision with ${priorities().join(' and ')} in mind.</p><button onclick="parent.applyPriorities(priorities())">Use my priorities →</button></div><div class="box"><small>For two people</small><h2>Think you know each other?</h2><p>Your friend can open My Story and read your notes on this device. Compare only if you both want to show all seven answers.</p><button onclick="saveFirst()">Pass to a friend →</button></div></div>`}
function compare(){mode='compare';let same=answers.filter((v,j)=>v===first.a[j]).length
draw(`<article><small>Two people · seven choices</small><h1>${same===7?'Seven for seven!':same===0?'Different every time!':same+' of 7 in common'}</h1><h2>${label(first.i,first.s)} &amp; ${label(last,second)}</h2><p>${same===7?'Which choice was easy for one of you and a toss-up for the other?':'Pick one difference. Before you explain your own answer, try guessing what made the other person choose theirs.'}</p>
${answers.map((v,j)=>`<div class="box pairrow"><small>${v===first.a[j]?'Same pick':'Different picks'} · ${j+1}</small><h2>${questions[j][0]}</h2>${v===first.a[j]?line(answers,j):`<b>Player one</b><p>${line(first.a,j)}</p><b>Player two</b><p>${line(answers,j)}</p>`}</div>`).join('')}<nav><button onclick="result(last)">Player two’s result</button><button class=go onclick="restoreFirst()">Finish, back to player one</button><button class=plain onclick="resetAll()">Clear both</button></nav></article>`)}
quiz(0)
// Resize the containing frame on the next paint, outside the observer's delivery cycle.
new ResizeObserver(()=>requestAnimationFrame(()=>{
 if(!document.body.offsetWidth)return
 const height=(document.body.offsetHeight+10)+'px'
 if(frameElement.style.height!==height)frameElement.style.height=height
})).observe(document.body)
