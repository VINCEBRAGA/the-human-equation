'use strict';
(() => {
// Browse without touching quiz answers, planner selections or the share route.
if(window.profileResearch) $('profileLibrary').innerHTML=window.profileResearch.library();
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
  card.append(image,picks,' ',name);
  card.setAttribute('aria-label',picks.textContent+' '+profile.name+', '+(index+1)+' of '+order.length);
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
  $('readerReading').textContent=profile.reading;
  $('readerAlternative').textContent='Another possibility · '+profile.alternative;
  $('readerQuestion').textContent=profile.reflect;
  $('readerSources').innerHTML=window.profileResearch?.panel(profile.picks) || '';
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
  if(!reader.querySelector('.readerTop').contains(document.activeElement)){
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
  else reader.removeAttribute('open');
  // Restore immediately. A queued close event could undo the next key press.
  restore();
 }
 $('readerJump').onclick=()=>{
  $('readerTitle').focus({preventScroll:true});
  reader.scrollTop+=$('readerText').getBoundingClientRect().top-reader.querySelector('.readerTop').getBoundingClientRect().bottom;
 };
 $('readerClose').onclick=close;
 reader.addEventListener('cancel',event=>{event.preventDefault();close()});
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

// Add the same reader to the field guide. Keep More, Share and Plan independent.
document.querySelectorAll('#profiles .pcard').forEach(card=>{
 const id=Number(card.querySelector('img[data-art]').dataset.art);
 const profile=heProfiles[id], details=card.querySelector('details');
 const title=document.createElement('button');
 title.type='button';title.className='guideOpen';title.textContent=profile.name;
 title.setAttribute('aria-haspopup','dialog');
 card.querySelector('h3').replaceChildren(title);
 const question=document.createElement('p'), label=document.createElement('strong');
 label.textContent=profile.reflect;question.append(label);
 const reading=document.createElement('p');
 reading.textContent=profile.reading;
 const alternative=document.createElement('p');
 alternative.className='alternate';
 alternative.textContent='Another possibility · '+profile.alternative;
 details.querySelector('p').after(reading,alternative,question);
 if(window.profileResearch) question.insertAdjacentHTML('afterend',window.profileResearch.panel(profile.picks,false,true));
 card.addEventListener('click',event=>{
  if(!details.contains(event.target))openGuideProfile(id);
 });
});
document.querySelector('.peek').hidden=false;
})();
