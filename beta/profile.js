// Seven choices, one profile, one blend. Content lives in profiles-data.js. Nothing leaves this tab.
const profiles=heProfiles.slice(0,7),blends=heProfiles.slice(7),artFiles=parent.artFiles
const questions=[
['Your evening plans just fell through. What’s your first thought?',[0,'Who’s free for a last-minute dinner?'],[1,'Great, I can put tonight’s budget toward my rainy-day fund.'],[3,'Time to try that recipe I saved ages ago.']],
['You can pick one perk at a new job. Which wins?',[2,'Choose my own hours.'],[4,'A shorter week so I can recharge.'],[1,'A little more in every paycheck.']],
['AI just turned a two-hour chore into ten minutes. Where does the time go?',[5,'Help a teammate who’s buried in work.'],[3,'Learn how the tool works so I can do more with it.'],[2,'Close the laptop. I’ll decide when I’m outside.']],
['It’s been a long week. What would make Friday feel good?',[4,'A hot shower, fresh sheets and an early night.'],[6,'An hour on the personal project I keep putting off.'],[3,'Finally getting the hang of something tricky.']],
['You’re moving out. What gets your last free hour?',[6,'Recording a few memories of this place before I go.'],[0,'One last coffee with my favorite neighbor.'],[5,'Putting together a handy guide for the next tenant.']],
['A friend offers you a spare ticket to a big weekend event. Your favorite option?',[1,'Take a paid shift nearby instead and top up my savings.'],[5,'Join the volunteer crew and help run the day.'],[6,'Go for the speaker whose work changed how I see things.']],
['You’ve got a day off in a town you’ve never visited. Where do you start?',[0,'Ask an old friend who lives nearby to show me around.'],[2,'Pick a street and follow whatever looks interesting.'],[4,'Find a quiet spot by the water and take it easy.']]
]
const logo='<svg class="logo" viewBox="0 0 44 44" aria-hidden="true" fill="none" stroke="#183C34" stroke-width="1.45"><circle cx="22" cy="22" r="20"/><circle cx="22" cy="13" r="4" fill="#183C34" stroke="none"/><path d="M2 20Q20 19 28 41M3 25Q15 24 22 42M6 33Q12 32 15 41M42 20Q30 19 22 29M41 26Q32 26 25 34M39 32Q31 33 28 40"/></svg>'
const main=document.querySelector('main'),answers=[]
let current=0,mode='home',last=0,saved='home'
let first=null,second=null,story=null
window.readStory=()=>story
function fillArt(){document.querySelectorAll('[data-art]').forEach(x=>{const art=artFiles[x.dataset.art];if(art&&!x.getAttribute('src'))x.src='data:image/png;base64,'+art})}
function draw(s){main.innerHTML=s;fillArt();let h=main.querySelector('h1');h.tabIndex=-1;if(frameElement&&frameElement.getBoundingClientRect().width&&!frameElement.closest('[hidden],[inert]')){h.focus({preventScroll:true});scrollTo(0,0);parent.scrollTo(0,0)}}
const picture=(n,cls='scene')=>`<img class="${cls}" width="1080" height="${cls==='scene'?860:1350}" alt="${cls==='scene'?'':heProfiles[n].name+', illustrated card. '+heProfiles[n].caption}" data-art="${n}">`
function home(){mode='home';draw(`<section><div><small>7 profiles · 21 blends</small><h1>What do you make time for?</h1><p>A free evening. A little extra cash. A day with no plans. Find out what you keep choosing when you can’t have it all.</p><button class=go onclick="quiz(0)">${answers.length?'Pick up where I left off':'Find my profile'} →</button></div>${picture(0)}</section><p>Seven choices. About two minutes. Go with what you’d really do, even if it’s staying in your pajamas.</p>`)}
// Changing an answer clears the old result. Looking back at an answer keeps it.
function pick(n,id){if(answers[n]!==undefined&&answers[n]!==id){second=null;if(!first&&story){story=null;parent.forgetProfile?.()}}answers[n]=id;n===6?finish():quiz(n+1)}
function quiz(n){mode='quiz';current=n;let [q,...opts]=questions[n];draw(`<article><small>${first?'Player two · ':''}Choice ${n+1} of 7</small><progress aria-label="Profile quiz progress" aria-valuetext="Question ${n+1} of 7" value="${n+1}" max="7"></progress><h1><span class="sr">Question ${n+1} of 7. </span>${q}</h1>${opts.map(([id,t],j)=>`<button class=option aria-pressed="${answers[n]===id}" onclick="pick(${n},${id})"><i aria-hidden="true">${'ABC'[j]}</i><span>${t}${answers[n]===id?'<span class="selected" aria-hidden="true">✓ Selected</span>':''}</span></button>`).join('')}<button class=plain onclick="${n?'quiz('+(n-1)+')':first?'handoff()':'home()'}">← Back</button></article>`)}
const tally=()=>profiles.map((_,i)=>answers.filter(x=>x===i).length)
function leaders(){let t=tally();return t.flatMap((v,i)=>v===Math.max(...t)?[i]:[])}
function runners(i){let t=tally().map((v,k)=>k===i?-1:v);return t.flatMap((v,k)=>v===Math.max(...t)?[k]:[])}
function finish(){let ids=leaders();if(ids.length===1)return result(ids[0]);mode='tie';draw(`<article><small>It’s a tie</small><h1>Which feels most like you today?</h1><p>${ids.length===7?'You gave every priority a turn.':'These priorities came up equally often.'} Pick the line you’d actually say.</p>${ids.map(i=>`<button class=option onclick="result(${i})">${profiles[i].quote}</button>`).join('')}<button class=plain onclick="quiz(6)">← Back</button></article>`)}
function comboIndex(a,b){let [x,y]=[a,b].sort((u,v)=>u-v);return x*(13-x)/2+y-x-1}
function cardID(i,j){return j===null?i:7+comboIndex(i,j)}
const label=(i,s)=>heProfiles[cardID(i,s)].name
const priorities=()=>[last,second].filter(x=>x!==null).map(x=>profiles[x].picks[0])
function remember(i){
 const x=profiles[i],n=cardID(i,second),b=second===null?null:heProfiles[n],now=b||x
 story={name:x.name,picks:priorities(),card:n,caption:now.name,sections:[{kicker:'My profile today',title:x.name,rows:[
  ['In a line',x.quote],['What it says',x.story],['My priority',x.picks[0]],
  ['My blend',b&&b.name+' ('+priorities().join(' + ')+')'],['How they meet',b&&b.story],
  ['Worth noticing',now.notice,'cost'],['Something to try',now.step,'gain'],['Where AI could help',now.ai]]}]}
}
function gallery(){if(mode==='gallery')return;mode='gallery';draw(`<nav><small>Field guide</small><button class=plain onclick="resume()">← Return</button></nav><h1>Meet the seven profiles</h1><div class=grid>${profiles.map((x,i)=>`<button class="illustrated" onclick="result(${i},true)">${picture(i)}<small>${x.picks[0]}</small><h2>${x.name}</h2>${x.quote}</button>`).join('')}</div><button class=go onclick="${answers.length?'resume()':'quiz(0)'}">${answers.length?'Pick up where I left off':'Find my profile →'}</button>`)}
document.querySelector('header button').addEventListener('click',()=>{if(mode!=='gallery'&&mode!=='preview')saved=mode},true)
function resume(){({compare,handoff,home,tie:finish,result:()=>result(last)}[saved]||(()=>quiz(current)))()}
const boxes=x=>`<div class=grid>${[['Worth noticing',x.notice],['Try this week',x.step],['You & AI',x.ai]].map(([k,t])=>`<div class=box><small>${k}</small><p>${t}</p></div>`).join('')}</div>`
function cardActions(n,extra=''){const touch=navigator.maxTouchPoints>0;return `<div class="actions"><button style="${touch?'display:none':''}" onclick="keepCard(${n})">Save card ↓</button><button onclick="parent.openCardShare(${n})">Share card</button>${extra}</div><p id="notice" role="status">${touch?'Tap Share card to save or share the picture.':'Sharing sends only the picture.'} Your answers stay here.</p>`}
function result(i,preview=false){
 if(!preview){last=i;mode='result';const ids=runners(i);if(!ids.includes(second))second=ids.length>1?null:ids[0]}else mode='preview'
 const x=profiles[i],n=preview?i:cardID(i,second),picks=answers.flatMap((v,j)=>v===i?[questions[j].slice(1).find(o=>o[0]===i)[1]]:[]),others=[...new Set(answers)].filter(v=>v!==i).map(v=>profiles[v].picks[0].toLowerCase())
 if(!preview&&!first)remember(i)
 draw(`<div class="printbrand">${logo}The Human Equation</div><section class="hero"><div><small>${preview?'Field guide':'Your profile today'} · ${x.picks[0]}</small><h1>${x.name}</h1><h2>${x.quote}</h2><p>${x.story}</p><p>This profile is for reflection only. It cannot diagnose you or predict your behavior.</p></div>${picture(n,'postcard')}</section>
${cardActions(n,n===i?'':'<button onclick="keepCard('+i+')">Save '+x.name+' instead</button>')}
${preview?boxes(x):`${first?'':'<div class="next"><button class=go onclick="parent.startWeek(priorities())">Plan one small change →</button><button onclick="parent.location.hash=&quot;summary&quot;">See my story</button><p>Your profile is in My Story until you refresh or clear the quiz.</p></div>'}
${blend(i)}
${boxes(heProfiles[n])}
<h2>What led you here?</h2><p>${x.picks[0]} came up in ${picks.length} of your seven choices.${leaders().length>1?' You picked it in the tie-break.':''}</p><ul>${picks.map(t=>'<li>'+t+'</li>').join('')}</ul><p>You also made room for ${new Intl.ListFormat('en').format(others)}.</p>
${toolsPanel()}`}
<nav>${preview?'<button onclick="gallery()">← All profiles</button><button class=go onclick="'+(answers.length?'resume()':'quiz(0)')+'">'+(answers.length?'Back to my quiz':'Find my profile')+' →</button>':'<button onclick="shareText()">Copy as text</button><button onclick="print()">Print / save PDF</button><button class=plain onclick="quiz(6)">Review choices</button><button class=plain onclick="resetAll()">Clear quiz &amp; restart</button>'}</nav><div id=message role=status></div><div class="printfoot"><strong>One life. A thousand possibilities.</strong>Explore, reflect and discover. Not a prediction of your future.</div>`)
}
function blend(i){let ids=runners(i),choice=ids.length>1
return `<div class="box mix${second===null?' unset':''}"><small>Your blend</small>${choice?`<h2>What else sounds like you?</h2><p>These came up equally often. Pick one to see how it goes with ${profiles[i].picks[0].toLowerCase()}.</p><div class="lines">${ids.map(j=>`<button aria-pressed="${j===second}" onclick="choose(${j})">${profiles[j].quote}</button>`).join('')}</div>`:''}${second===null?'':`<div id="reveal" tabindex="-1"><h2>${label(i,second)}</h2><small>${profiles[i].picks[0]} + ${profiles[second].picks[0]}</small><p>${heProfiles[cardID(i,second)].quote}</p><p>${heProfiles[cardID(i,second)].story}</p></div>`}</div>`}
function choose(j){second=j;result(last);const r=document.querySelector('#reveal');r.focus({preventScroll:true});r.scrollIntoView({block:'center'})}
async function shareText(){let x=heProfiles[cardID(last,second)],s='My Human Equation today: '+x.name+'. '+x.quote+' What would you make time for? https://vincebraga.github.io/the-human-equation/#profile';let m=document.querySelector('#message');try{await navigator.clipboard.writeText(s);m.textContent='Copied. '+s}catch{m.textContent='Copy this to share it. '+s}}
const waiting=()=>parent.document.documentElement.dataset.ready?'This card did not load. Save My Story before reloading the page.':'The card is still loading. Try again in a moment.'
function keepCard(n){if(!parent.saveCard?.(n))document.querySelector('#notice').textContent=waiting()}

function line(a,j){return questions[j].slice(1).find(o=>o[0]===a[j])[1]}
// Two people, one device. Player one's result stays in My Story and can be restored.
function saveFirst(){first={a:answers.slice(),i:last,s:second};answers.length=0;second=null;current=0;handoff()}
function restoreFirst(){answers.splice(0,7,...first.a);last=first.i;second=first.s;current=6;first=null;result(last)}
function handoff(){mode='handoff';draw(`<article><small>Player two · same device</small><h1>Your turn.</h1><p>Make seven choices of your own. You’ll see your result first. Then you can compare answers, or clear yours without showing them.</p><button class=go onclick="quiz(0)">Take my turn →</button> <button class=plain onclick="restoreFirst()">Back to player one</button> <button class=plain onclick="resetAll()">Clear both &amp; exit</button></article>`)}
function resetAll(){story=null;first=null;answers.length=0;current=0;second=null;saved='home';parent.forgetProfile?.();home()}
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
