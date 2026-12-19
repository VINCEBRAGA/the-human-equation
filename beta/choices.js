people.work.choices.forEach((c,i)=>{
let b=button(c[0],()=>{
$('people').querySelector('button').click();
$('decisions').querySelectorAll('input')[i].click();
location.hash='life';
window.addEventListener('hashchange',()=>{$('resultTitle').tabIndex=-1;$('resultTitle').focus({preventScroll:true});$('decisions').scrollIntoView({block:'center'})},{once:true})
});let num=document.createElement('span');num.textContent='0'+(i+1);b.prepend(num);$('quick').append(b)
})

document.querySelectorAll('[data-art]').forEach(image => {
  image.src = 'data:image/png;base64,' + window.artFiles[image.dataset.art];
});

const menuButton = $('menu');
function setMenu(open) {
  menuButton.setAttribute('aria-expanded', String(open));
  $('links').classList.toggle('open', open);
}
menuButton.onclick = () => setMenu(menuButton.getAttribute('aria-expanded') !== 'true');
document.querySelector('nav').addEventListener('click', event => {
  if (event.target.closest('a')) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && $('links').classList.contains('open')) {
    setMenu(false);
    menuButton.focus();
  }
});
