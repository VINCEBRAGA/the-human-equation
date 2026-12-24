people.work.choices.forEach((c,i)=>{
let b=button(c[0],()=>{
$('people').querySelector('button').click();
$('decisions').querySelectorAll('input')[i].click();
location.hash='life';
window.addEventListener('hashchange',()=>{$('resultTitle').tabIndex=-1;$('resultTitle').focus({preventScroll:true});$('result').scrollIntoView({block:'start'})},{once:true})
});let num=document.createElement('span');num.setAttribute('aria-hidden','true');num.textContent='0'+(i+1);b.prepend(num);$('quick').append(b)
})

const menuButton = $('menu');
function setMenu(open) {
  menuButton.setAttribute('aria-expanded', String(open));
  $('links').classList.toggle('open', open);
}
menuButton.onclick = () => setMenu(menuButton.getAttribute('aria-expanded') !== 'true');
document.querySelector('nav').addEventListener('click', event => {
  const link=event.target.closest('a');
  if(link){
    setMenu(false);
    if(link.hash===location.hash || (!location.hash && link.hash==='#home')){
      event.preventDefault();route(event)
    }
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && $('links').classList.contains('open')) {
    setMenu(false);
    menuButton.focus();
  }
});

window.addEventListener('hashchange',()=>setMenu(false));
window.matchMedia('(max-width:1080px)').addEventListener('change',()=>setMenu(false));

function showAlex(){
  $('alexChoice').focus({preventScroll:true});
  $('alexChoice').scrollIntoView({block:'start'});
}
document.querySelector('.begin').onclick=e=>{e.preventDefault();showAlex()};
$('changeChoice').onclick=()=>{
 const pick=$('decisions').querySelector('input:checked') || $('decisions').querySelector('input');
 pick.focus({preventScroll:true});
 $('decisions').scrollIntoView({block:'center'});
};
if(location.hash==='#alexChoice')requestAnimationFrame(showAlex);

// Measure actual text rather than guessing the device size or platform.
const textProbe=document.createElement('span');
textProbe.setAttribute('aria-hidden','true');
textProbe.className='textProbe';
textProbe.textContent='0000000000';
document.body.appendChild(textProbe);
const sizeLayout=()=>document.documentElement.classList.toggle('largePrint',textProbe.getBoundingClientRect().width>129);
sizeLayout();
new ResizeObserver(sizeLayout).observe(textProbe);

