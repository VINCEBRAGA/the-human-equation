// Share the card with a link a friend can tap. app.js is a checksummed research input,
// so its share window is extended here. The link has no answers, names or tracking codes.
(()=>{
const link='https://www.lifny.com/#profile', open=openCardShare, copy=$('copyLink');
const words=n=>(myStory()?.card===n?'I got '+heProfiles[n].name+'.':'Meet '+heProfiles[n].name+', one of 28 profiles.')+' What will you make time for this week? Try Lifny. '+link;
const show=n=>{
 open(n);
 $('shareDone').textContent='';
 const dialog=$('cardShare'),native=$('openSheet'),status=$('shareDone'),art=window.artFiles[n],profile=heProfiles[n];
 if(!profile||!dialog.hasAttribute('open'))return;
 copy.onclick=async()=>{
  try{await navigator.clipboard.writeText(link);status.textContent='Link copied. Paste it next to the picture.'}
  catch{status.textContent='Copy this link. '+link}
 };
 if(native.hidden||!art){
  if(art){$('shareStatus').textContent='';status.textContent='Download the picture and paste the link next to it.'}
  return;
 }
 const file=new File([Uint8Array.from(atob(art),c=>c.charCodeAt(0))],profile.name.toLowerCase().replaceAll(' ','-')+'.png',{type:'image/png'});
 // Put the link inside the message. Several apps drop a separate address when a picture is attached.
 const full={files:[file],text:words(n)};
 const payload=typeof navigator.canShare!=='function'||navigator.canShare(full)?full:{files:[file]};
 native.onclick=async()=>{
  if(native.disabled)return;
  native.disabled=true;status.textContent='Opening the share sheet…';
  try{
   await navigator.share(payload);
   status.textContent='All set. Need the link again? Tap Copy quiz link.';
  }catch(error){
   status.textContent=error?.name==='AbortError'?'Sharing stopped. You can try again.':'The share sheet couldn’t open. Download the picture and copy the link instead.';
  }finally{native.disabled=false}
 };
};
openCardShare=n=>{
 if(window.artFiles[n]||!heProfiles[n]||!window.needCard)return show(n);
 const page=location.hash;
 needCard(n).then(()=>{if(location.hash===page&&!$('cardShare').hasAttribute('open'))show(n)});
};
window.openCardShare=openCardShare;
})();
