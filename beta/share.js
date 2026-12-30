// Share the card with a link a friend can tap. app.js is a checksummed research input,
// so its share window is extended here. The link has no answers, names or tracking codes.
(()=>{
const link='https://www.lifny.com/#profile', open=openCardShare, copy=$('copyLink');
// Editorial source for the downloadable deck and screen readers. Same order as heProfiles.
const deckStories=[
  ["The Table Maker", "On Sunday you call the friend who’s been saying “soon” since March. By noon you’re both at the kitchen table. You can turn “soon” into lunch. Sometimes you’d love to be the one who gets the call.", "Ask that friend to choose the next place. Let yourself be the guest."],
  ["The Cushion Builder", "When the washer stops mid-cycle, you’re already working out what can wait until payday. A little money tucked away can buy you time to think. It can be hard to tell when you’ve tucked away enough.", "Name the surprise you most want covered. What would feel like enough for that one?"],
  ["The Spare Key", "At the station on Saturday, you like having two trains to choose from. Part of the pleasure is deciding at the last minute. A friend waiting at the other end might like a little more warning.", "Agree on a time to meet. Leave the rest of the afternoon open."],
  ["The Happy Beginner", "On your first night in the studio, your bowl comes off the wheel looking like a hat. You’re delighted. A first try gives you permission to play. The fifth can feel more like an exam.", "Keep the first attempt. Try again and look for one tiny thing that got easier."],
  ["The Slow Sunday", "You wake up before the alarm and listen to the house. Nobody needs you yet. Those few minutes can be the best part of the day. Then you remember all the things you meant to get done.", "Give one small chore a later start. What would you do with the first ten minutes?"],
  ["The Extra Pair of Hands", "By the time the moving van arrives, you’ve found the tape and packed the mugs. You spot the job that will make someone’s day easier. A few little jobs can quietly take your whole Saturday.", "Offer one specific favor and say when you’ll need to head home."],
  ["The Story Keeper", "Clearing a drawer, you find an old shopping list in a familiar hand. Anyone else might bin it. You can almost hear the voice that added “and cake.” How do you decide what deserves a place?", "Choose one small thing you’ve kept. Write down the detail only you remember."],
  ["The Sunday Supper Club", "On Friday you hear a friend might skip dinner because money’s tight. By Sunday there’s a pot of soup on your stove and bread on the way. You want everyone at the table. That includes you.", "Ask a guest to take care of one part of supper so you can sit down too."],
  ["The Open Invitation", "“I’ll be in the garden after lunch.” You’re happy if a friend stays ten minutes or all afternoon. Room to come and go makes it easier to say yes. Some friends still need a time to aim for.", "Offer a start time and an easy way out. “Pancakes at ten? Leave whenever.”"],
  ["The Two-Person Book Club", "At the café, a friend reads out the sentence you skipped. Now it’s the only line you want to talk about. You like discovering what someone else sees. Keeping pace can be the tricky part.", "Pick one page to read together. Which words did each of you underline?"],
  ["The Sofa Social Club", "Halfway through the film, you hit pause. An hour later you’re still talking. You like the kind of company that lets you put your feet up. A late night out can feel like the price of catching up.", "Invite someone over for one episode. Tell them what time you’ll be in pajamas."],
  ["The Good Neighbor", "You go next door to lend a hand with the boxes. By teatime you’re sitting on the floor swapping stories. Helping gives you a way to get close. Asking for help yourself can feel strangely hard.", "Let a neighbor return the favor. What small job would be nicer with two?"],
  ["The Family Archivist", "After dinner at the kitchen table, you ask how they met. You know the ending. You want to remember the smile before the first line. Some of the best parts never make it into the family album.", "Ask someone, “What do you remember about that day that I’ve never heard?”"],
  ["The Getaway Fund", "At the station you get a text about a weekend away. You know the fare by heart. You’ve saved for the freedom to say yes. Now the money’s there and every Saturday on the calendar is full.", "Find a date for one outing you can already afford. Keep it free of other plans."],
  ["The Practical Apprentice", "Under the kitchen sink on Saturday, you finally see how the tap fits together. You wanted to save a repair bill. Now you want to know what else you can fix. The tools alone could cost a bit.", "Pick one small repair. Compare the cost of learning with the cost of getting help."],
  ["The Quiet Payday", "You know what an extra shift pays. You also know what it costs. Say yes, and there goes your one slow Tuesday morning in bed. Part of what you’re saving for is the freedom to rest.", "Before payday, let the laundry wait ten minutes. Put your feet up and leave the clock alone."],
  ["The Quiet Sponsor", "At the ticket counter, you notice a friend checking the price twice. You’d love them to come, and you’d rather spare them the awkward conversation. Your own budget deserves a quiet word too.", "Offer a choice you can afford. “I’ve got the tickets, or we could take a walk.”"],
  ["The Careful Collector", "You walk past a shelf of bargains to visit the same blue vase again. You can see it on your table, full of a friend’s flowers. Once you bring it home, will it feel too precious to use?", "Take one thing you love out of the cupboard. Give it an ordinary Tuesday."],
  ["The Curious Wanderer", "On the way home you turn down a side street. A potter waves you in. An hour later there’s clay under your nails. You learn by following a hunch. Tomorrow a different street might call.", "Go back to one place that caught your eye. Ask the question you took home."],
  ["The Off-Duty Explorer", "You set out for the hilltop. Halfway up, you find a patch of shade and spend an hour there. Being able to change your mind is part of the rest. Some days, getting out the door is the hard bit.", "Choose a short route with a lovely place to stop. Decide the rest when you get there."],
  ["The Friendly Free Agent", "Your friend needs the kitchen painted. You’re happy to turn up on Saturday with a roller. It’s the thought of losing every weekend that makes you hesitate. A clear finish helps you say yes.", "Try a small, clear offer. “I can do the first coat from nine to eleven.”"],
  ["The Scenic Route", "On the way home you take a turn past the street where you grew up. You’ve got time today. The shop has gone, but you still remember the smell of warm bread. Some roads tell you where you’ve been.", "Take a familiar detour. What do you notice now that you missed the first time?"],
  ["The Gentle Rookie", "Last week at the pool you stopped halfway. Today you reach the far wall and climb out smiling. You want to get better and still feel like coming back. Another lap could go either way.", "Choose a stopping point before you start. How do you want to feel at the end?"],
  ["The Kitchen Table Coach", "Last night it took six tries to fold a paper crane. Today a friend pulls up a chair at your table. You know which fold will give them trouble. Can you wait while they try?", "Show the first step, then hand it over. Ask what they’d like to figure out alone."],
  ["The Deep Diver", "A name on an old photo sends you to the library. By closing time you know where the family lived. Now you wonder why they left. For you, a good answer opens another door.", "Write down one discovery to share and one question you can leave until tomorrow."],
  ["The Tea Break Hero", "When the same argument starts up again, you put the kettle on. By the time everyone sits down, there’s room to listen. You can tell when others need a break. Did you get to take one too?", "Ask someone else to pour. Sit down while your own cup is still hot."],
  ["The Morning Ritual", "Before the house wakes up, you sit by the window with your cup. For a few minutes you can hear yourself think. It feels like your day again. Then one rushed morning breaks the rhythm.", "Find the smallest version of your ritual. Would one quiet sip still count?"],
  ["The Local Legend", "On Saturday you sand the old bench in the park. You remember who used to sit there. Someone you’ll never meet will sit there next. Caring for a place can feel like a promise you made alone.", "Invite someone to help with one small job. Tell them why this place matters to you."]
];
const words=n=>(myStory()?.card===n?'I got '+heProfiles[n].name+'.':'Meet '+heProfiles[n].name+', one of 28 profiles.')+' What will you make time for this week? Try Lifny. '+link;
const show=n=>{
 if($('cardShare').hasAttribute('open'))return;
 open(n);
 $('shareDone').textContent='';
 const dialog=$('cardShare'),native=$('openSheet'),status=$('shareDone'),art=window.artFiles[n],profile=heProfiles[n];
 if(!profile||!dialog.hasAttribute('open'))return;
 if(art){
  const [title,story,action]=deckStories[n];
  if(title===profile.name)$('sharePreview').alt=[title,profile.picks.join(' + '),'“'+profile.caption+'”',story,'Try this week. '+action,'For reflection'].join(' · ');
  const enlarge=$('viewCard'),toggle=enlarge.onclick;
  const label=()=>{if(enlarge.getAttribute('aria-expanded')==='false')enlarge.textContent='Read the full card'};
  enlarge.onclick=()=>{toggle();label()};label();
  // Local and single-file previews use their embedded bytes.
  $('saveImage').href=window.deckURL&&navigator.onLine!==false?deckURL(n):$('sharePreview').src;
 }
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
