// Load each picture and the research data only when a visitor needs them.
// The hosted site has every card as its own file. A copy opened from disk, or built as
// one page, uses the bundled cards instead. app.js is a checksummed research input,
// so its loading is adjusted from here.
(()=>{
const root=document.documentElement;
const scripts=id=>[...$(id).content.querySelectorAll('script')];
const run=(id,ordered)=>Promise.all(scripts(id).map(source=>new Promise(done=>{
 const script=document.createElement('script');
 if(source.hasAttribute('src')){
  script.async=!ordered;script.onload=script.onerror=done;script.src=source.getAttribute('src');
 }else script.textContent=source.textContent;
 document.head.append(script);
 if(!source.hasAttribute('src'))done();
})));
document.removeEventListener('DOMContentLoaded',finishLoading);
const hosted=location.protocol.startsWith('http')&&scripts('cardScripts').every(s=>s.hasAttribute('src'));
if(!hosted){
 // Each bundle appends seven cards to one list, so keep their order.
 // Keep the original illustrations for the gallery. The share dialog, downloads
 // and native share all use the same expanded 5:7 PNG for each profile.
 // Raw file previews can be tapped before all local script tags finish.
 // Until the deck is available, never hand a gallery poster to the share sheet.
 const share=openCardShare, saveLocal=saveCard;
 let queued;
 window.openCardShare=openCardShare=n=>{queued={n,route:location.hash}};
 window.saveCard=saveCard=n=>{
  if(navigator.maxTouchPoints>0){openCardShare(n);return true}
  return false;
 };
 window.deckFiles=new Array(28);
 Promise.all([run('cardScripts',true),run('deckScripts',false),run('scienceScripts',false)]).then(()=>{
  window.posterFiles=window.artFiles;
  window.artFiles=window.deckFiles;
  fillArt=(scope=document)=>scope.querySelectorAll('[data-art]:not([src])').forEach(image=>{
   const poster=window.posterFiles[image.dataset.art];
   if(poster)image.src='data:image/png;base64,'+poster;
  });
  window.openCardShare=openCardShare=share;
  window.saveCard=saveCard=saveLocal;
  finishLoading();
  if(queued&&queued.route===location.hash&&!$('cardShare').hasAttribute('open'))share(queued.n);
 });
 return;
}

window.deckURL=n=>'./deck/'+String(Number(n)+1).padStart(2,'0')+'.png?v=3';
window.cardURL=n=>new URL('cards/'+String(Number(n)+1).padStart(2,'0')+'.png?v=3',location.href).href;
fillArt=(scope=document)=>scope.querySelectorAll('[data-art]:not([src])').forEach(image=>{
 image.loading='lazy';image.src=cardURL(image.dataset.art);
});

// Sharing and saving need the picture's bytes, not only its address.
const pending={};
window.needCard=n=>window.artFiles[n]?Promise.resolve(true):pending[n]??=new Promise(done=>{
 const request=new XMLHttpRequest(),fail=()=>{delete pending[n];done(false)};
 request.open('GET',deckURL(n));request.responseType='blob';request.timeout=15000;
 request.onerror=request.ontimeout=fail;
 request.onload=()=>{
  if(request.status!==200)return fail();
  const reader=new FileReader();
  reader.onerror=fail;
  reader.onload=()=>{window.artFiles[n]=reader.result.split(',')[1];done(true)};
  reader.readAsDataURL(request.response);
 };
 request.send();
});
const save=saveCard;
// A download can start a moment later. If the picture never arrives, the share window says so.
window.saveCard=saveCard=n=>{
 if(window.artFiles[n])return save(n);
 needCard(n).then(ok=>ok?save(n):openCardShare(n));
 return true;
};
$('profiles').addEventListener('toggle',e=>{
 const card=e.target.open&&e.target.closest('.pcard');
 if(card)needCard(card.querySelector('[data-art]').dataset.art);
},true);

let science;
function visit(){
 if(!$('science').hidden)science??=run('scienceScripts',false).then(()=>{startScience();root.dataset.science='true'});
}
addEventListener('hashchange',visit);
fillArt();$('profileFrame').contentWindow?.fillArt?.();visit();
root.dataset.ready='true';
// A direct card link can open the share window before this file runs. Open it again with its picture.
const direct=/^#card-(\d{1,2})$/.exec(location.hash);
if(direct&&$('cardShare').hasAttribute('open')){$('closeShare').click();openCardShare(Number(direct[1])-1)}
})();
