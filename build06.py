from pathlib import Path
s=Path('production/index.html').read_text()
def change(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
change('Prototype 05.2','Prototype 06')
change('/the-human-equation/research/', 'https://vincebraga.github.io/the-human-equation/research/')
change('</head>','''<style>
body{background:#faf7ee}main{max-width:1180px}header{padding:12px 5vw}nav{max-width:1132px;margin:auto}nav strong{font: bold 19px Georgia;letter-spacing:.02em}
h1,h2,#people strong{font-family:Georgia,serif;font-weight:normal}h1{margin:.4em 0;font-size:clamp(38px,5vw,64px)}h2{letter-spacing:-.03em}
.hero{display:grid;grid-template-columns:1.3fr 1fr;align-items:center;padding:0;overflow:hidden;background:#113833}.intro{padding:clamp(22px,3vw,46px)}.hero svg{width:100%;align-self:end}.hero p{max-width:46ch}.hero .btn{border:none;border-radius:40px;background:#f1c680;margin:4px 0 10px}.hero small{display:block;color:#e2ebdd}.gold{color:#f1c680}
#quick,#people,#decisions{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
#quick button,#people button,#decisions label{border-radius:14px;border:1px solid #b5c8bb;padding:16px;text-align:left;cursor:pointer;font-weight:600}
#quick span{display:block;color:#976034;font:italic 21px Georgia;margin-bottom:6px}
#people svg{display:block;width:66px;margin-bottom:10px}#people strong{display:block;font-size:24px}#people small{color:inherit;font-weight:400}
#decisions label:has(:checked),#trade p:nth-child(2){background:#dceae1}#trade p:nth-child(3){background:#fae4d8}#trade p:is(:nth-child(2),:nth-child(3)){padding:14px;border-radius:10px;font-weight:600}
#policies{grid-template-columns:repeat(4,1fr)}#policies article:last-child{grid-column:1/-1;background:#e1ecdf}#policies h3{margin:.35em 0}
button:hover,.btn:hover,#decisions label:hover{box-shadow:0 0 0 2px #c18446}#home h2{margin:28px 0 18px}
@media(max-width:850px){.hero{grid-template-columns:1fr}.hero svg{max-width:340px;justify-self:center;margin-top:-16px}#quick,#people,#decisions,#policies{grid-template-columns:repeat(2,minmax(0,1fr))}nav{gap:3px;justify-content:center}nav strong{width:100%;text-align:center}nav a{font-size:14px;padding:8px 5px}main{padding:14px}#people button,#decisions label,#quick button{padding:10px;font-size:15px}fieldset{padding:12px}.card{padding:14px}select{max-width:100%}}
@media(max-width:510px){#policies{grid-template-columns:1fr}.hero svg{max-width:230px}header{padding:10px}#people strong{font-size:19px}}
#profile table{table-layout:fixed;overflow-wrap:anywhere;font-size:15px}#profile th{width:58%;padding-right:6px}
@media(max-width:850px){.hero{position:relative;display:block}.hero svg{position:absolute;right:0;bottom:0;width:34%}.intro{padding:22px}.hero p{max-width:62%}.hero small{max-width:62%}.hero .btn{font-size:15px;padding:10px 12px}.hero h1{font-size:clamp(30px,7vw,46px)}.hero .eyebrow{font-size:10px}.hero h1 br{display:none}.hero h1 em:before{content:' '}}
@media(max-width:510px){.intro{padding:16px}.hero p{max-width:100%;margin:10px 0;font-size:15px}.hero svg{width:32%}.hero .btn{font-size:14px;padding:10px}.hero small{font-size:12px}#home h2{font-size:23px;margin:18px 0 12px}#quick button{padding:9px}#quick span{display:none}nav a{min-height:44px}#main{padding-top:10px}}
@media(max-width:365px){.hero svg{width:27%}.hero .btn{font-size:13px}.hero .eyebrow{letter-spacing:.05em}.hero h1{font-size:28px}}
main:focus{outline:none}main:focus-visible{box-shadow:inset 0 3px #c18c44}
@media(max-width:510px){nav{display:grid;grid-template-columns:repeat(6,1fr);text-align:center;gap:0}nav strong{grid-column:span 6}nav a{grid-column:span 2;padding:10px 0;font-size:13px}nav a:nth-last-child(-n+2){grid-column:span 3}nav a[aria-current]{border:0;text-decoration:underline;text-decoration-color:#f1c680;text-underline-offset:6px}.hero h1 br{display:initial}.hero h1 em:before{content:none}#quick button{text-align:center;font-size:14px;padding:6px}}
</style></head>''')
i=s.index('<div class="hero">')
j=s.index('<h2>Choose your discovery',i)
s=s[:i]+'''<div class="hero"><div class="intro"><div class="eyebrow gold">One life. A thousand possibilities.</div><h1>What makes a good life<br><em class="gold">in the age of AI?</em></h1><p>Try a fictional decision. See what you might gain and what you might give up.</p><a class="btn" href="#life">Meet the people →</a><small>Fictional scenarios, not personal predictions.</small></div>
<svg viewBox="0 0 460 395" aria-hidden="true">
<defs><clipPath id="arch06"><path d="M20 395V221a210 210 0 0 1 420 0V395Z"/></clipPath></defs>
<g clip-path="url(#arch06)"><path fill="#f3dca9" d="M0 0h460v395H0z"/><circle cx="288" cy="125" r="77" fill="#ed995c"/>
<path fill="#acbe9c" d="M0 240Q110 96 290 220T480 154V410H0"/>
<path fill="#528577" d="M0 287Q100 300 260 224T460 244V400H0"/>
<path fill="#f6e3ae" d="M328 221Q460 247 313 281T420 395H248Q135 320 297 273T328 221"/>
<path fill="#1c5149" d="M0 244Q220 296 248 400H0"/>
<path fill="#ae5230" d="M96 388Q92 273 134 230L192 225Q228 233 239 292L302 317L280 355L233 340L249 400H96"/>
<path fill="#c47849" d="M150 175L138 234Q157 259 189 231L187 202Q210 211 211 183L222 181L207 159L202 127L151 138Z"/>
<path fill="#102f30" d="M205 143Q189 141 183 165Q169 152 168 168L178 181L149 210Q119 194 120 156C92 168 71 133 94 111Q124 88 135 128Q159 102 195 117Q220 122 205 143"/>
<circle cx="175" cy="178" r="6" fill="#ffdc80"/><circle cx="201" cy="162" r="2.5"/>
<path fill="#ffda87" d="M278 307L257 258L309 269L359 245L332 309L300 326Z"/>
<path fill="#ca8051" d="M273 311L306 291Q320 297 305 304L322 304Q331 326 293 338Z"/>
<path stroke="#793e2a" stroke-width="3" fill="none" d="M172 274L192 326L270 354M309 269L306 287"/>
<path stroke="#103833" fill="none" stroke-width="3" d="M244 74q10-4 18 6q4-12 17-14M302 95q10-6 19 4q4-11 15-12"/>
</g></svg></div>
<h2>Alex has five free hours. How would you spend them?</h2><div id="quick"></div><p>Pick one to see the trade-offs. You can change your mind.</p>'''+s[j:]
change("$('people').append(b)",'''let n=Object.keys(people).indexOf(k),skin=['#c47b4d','#8a5038','#e4a47d','#ad6845'][n];
b.innerHTML=`<svg aria-hidden="true" viewBox="0 0 80 80"><circle cx="40" cy="40" r="39" fill="#f5dba6"/><circle cx="40" cy="33" r="${[23,21,25,22][n]}" fill="${n===1?'#676457':'#183636'}"/><path fill="${['#ba5736','#386365','#754876','#245944'][n]}" d="M12 66Q40 33 68 66Q40 92 12 66"/><ellipse cx="40" cy="37" rx="17" ry="20" fill="${skin}"/><path fill="${n===1?'#676457':'#183636'}" d="M21 34Q21 7 45 13Q61 15 58 34L${[45,34,54,28][n]} 23Z"/><path stroke="#232727" stroke-width="3" d="M34 35v3m12-3v3"/><path stroke="#522e28" fill="none" d="M36 45q4 4 9 0"/></svg><strong>${x.name}, ${x.story.split(', ')[1]}</strong><small>${['Career or family time?','Care or paid work?','Study or work shifts?','Is AI worth the cost?'][n]}</small>`;
$('people').append(b)''')
change("h.textContent=p;t.textContent",'''let tag=document.createElement('small');tag.textContent=p;a.append(tag);h.textContent=['I do it myself','AI helps me','AI starts, I review','AI handles the routine','I choose what to delegate'][i];t.textContent''')
change('Potentially supported: ','What you may strengthen — ')
change('Potential opportunity cost: ','What you may give up — ')
change('</body>',"""<script>
people.work.choices.forEach((c,i)=>{
let b=button(c[0],()=>{
$('people').querySelector('button').click();
$('decisions').querySelectorAll('input')[i].click();
location.hash='life';
window.addEventListener('hashchange',()=>{$('resultTitle').tabIndex=-1;$('resultTitle').focus({preventScroll:true});$('decisions').scrollIntoView({block:'center'})},{once:true})
});let num=document.createElement('span');num.textContent='0'+(i+1);b.prepend(num);$('quick').append(b)
})
</script></body>""")
Path('prototype06').mkdir(exist_ok=True)
Path('prototype06/index.html').write_text(s)
