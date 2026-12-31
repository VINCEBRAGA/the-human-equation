// Share the card with a link a friend can tap. app.js is a checksummed research input,
// so its share window is extended here. The link has no answers, names or tracking codes.
(()=>{
const link='https://www.lifny.com/#profile', open=openCardShare, copy=$('copyLink');
// Editorial source for the downloadable deck and screen readers. Same order as heProfiles.
const deckStories=[
  ["The Table Maker", "It’s Sunday. A friend you’ve missed is at your kitchen table because you turned “sometime” into “noon.” You love making people feel wanted. Some weeks you’d love to be asked, too.", "If someone set a place for you this week, whose table would you hope it was?"],
  ["The Cushion Builder", "The washer stops mid-cycle. There’s enough set aside to fix it, and you can breathe again. At the kitchen table that night, you’re still wondering if the weekend away can wait.", "What would tell you it’s okay to spend some of what you’ve saved?"],
  ["The Spare Key", "At the station on Saturday, you could board either train. You like having a choice right up to the whistle. A friend down the line is waiting to hear if you’ll be there for lunch.", "What could you promise someone and still leave part of the day open?"],
  ["The Happy Beginner", "At your first pottery class, your bowl comes off the wheel looking like a hat. You laugh. By the fifth class you want a straight rim. Somewhere along the way, you’ve stopped laughing.", "What would you try next if you could be proud of a crooked bowl?"],
  ["The Slow Sunday", "You wake before the alarm. The house is quiet and, for once, nobody needs you. From under the covers you can already see a basket of laundry and a dozen ways to spend the morning.", "If the laundry were done, what would you want these quiet minutes for?"],
  ["The Extra Pair of Hands", "The moving van arrives at nine. You’ve brought tape and labelled every box before anyone asks. By lunch, your own Saturday plans have slipped away. Nobody knew you had any.", "What would you still love to help with if your afternoon were spoken for?"],
  ["The Story Keeper", "Clearing a drawer, you find a shopping list in a familiar hand. Two words bring back a whole birthday. “And cake.” The drawer is full of little things that can do that.", "If you told someone the story, what would you still want to keep?"],
  ["The Sunday Supper Club", "A friend says dinner out is a stretch this month. By Sunday there’s soup on your stove and a place for everyone. When the stories start, you’re still in the kitchen washing up.", "What could someone else bring so you get to hear the first story, too?"],
  ["The Open Invitation", "“I’ll be in the garden after lunch.” You’d be glad of ten minutes together or an afternoon. At four, a friend texts to ask if you really meant today. You’d been hoping they’d come.", "What would make a friend feel expected and still free to leave early?"],
  ["The Two-Person Book Club", "At the café, you both admit you’ve barely started the book. Your friend reads a line you skipped. An hour later you’re still on page twelve. You’ve never enjoyed a book club more.", "Where else might slowing down for someone show you something you missed?"],
  ["The Sofa Social Club", "You pause the film to talk. An hour later you’re still on the sofa, glad you stayed in together. A new friend keeps asking you out. You’d like to see them and still be home by nine.", "Who might be waiting for an invitation as simple as an evening on your sofa?"],
  ["The Good Neighbor", "You go next door to help unpack. By teatime you’re on the floor swapping stories. A week later you need a hand with a shelf. Somehow it’s harder to knock this time.", "What might your neighbor enjoy about being the one who comes over to help?"],
  ["The Family Archivist", "After supper, you ask how they met. You know the ending. Tonight, when you ask if you can record it, they exchange a look. That little smile is the part you came for.", "What would you want someone at this table to remember about tonight?"],
  ["The Getaway Fund", "At the station you get a text about a weekend away. You know the fare by heart. You’ve saved for the freedom to say yes. Now the money’s there and every Saturday is booked.", "What would you put on the calendar if you saved time the way you save money?"],
  ["The Practical Apprentice", "By Saturday afternoon the kitchen tap has stopped dripping. The tools cost almost as much as a plumber. Then a friend calls about a leak, and you know just what to ask.", "How would you count the value of knowing what to do next time?"],
  ["The Quiet Payday", "You might measure wealth in bills paid on time and mornings without alarms. An extra shift could ease the worry about money. It could also cost you your one slow Tuesday in bed.", "If you earned a little more, would you buy something you want or buy back some time?"],
  ["The Quiet Sponsor", "At the box office, a friend checks the price twice. You could cover both tickets. You’d love to go together, and you remember how hard it can be to say no to a gift.", "How could you make it easier for your friend to come and just as easy to decline?"],
  ["The Careful Collector", "You save for the blue vase you keep seeing in the shop window. You picture it on your table, full of flowers. A year later the flowers are in a jam jar. The vase is safe in its box.", "What ordinary occasion would feel special if you took the vase out today?"],
  ["The Curious Wanderer", "A turn down a side street leads you to a potter’s studio. An hour later there’s clay under your nails. On the way back for a second lesson, you hear music through another open door.", "What makes you curious enough to go back when there’s a new door to open?"],
  ["The Off-Duty Explorer", "You set out for the hilltop. Halfway up, the shade looks inviting. You spend an hour there watching the trees move. You’ll miss the view from the top, and the breeze is lovely here.", "If you let yourself choose again halfway through the day, what might change?"],
  ["The Friendly Free Agent", "You’re happy to paint a friend’s kitchen on Saturday. Then someone asks if you could come every weekend. You put down the roller. A good day’s work has started to feel like a promise.", "What kind of help would you be glad to offer a second time?"],
  ["The Scenic Route", "On the way home you turn down the street where you grew up. The bakery is gone. You can still smell the bread. It’s ten minutes out of your way, and the first time all day you’ve slowed down.", "Which place would you take someone to if you wanted them to know you better?"],
  ["The Gentle Rookie", "Last week at the pool you stopped halfway. Today you touch the far wall. There’s time for another lap, and you’d love to take this feeling home with you.", "How do you know when you’ve done enough to want to come back tomorrow?"],
  ["The Kitchen Table Coach", "Last night it took you six tries to fold a paper crane. Today a friend pulls up a chair at your table. You know the tricky fold. Your hands reach for the paper just as theirs do.", "What might your friend discover if you left the next fold to them?"],
  ["The Deep Diver", "One name on an old photo sends you to the library. By closing time you know where the family lived. Now you wonder why they left. Someone at home has been waiting to hear what you found.", "Which part of the unfinished story would you most like to tell tonight?"],
  ["The Tea Break Hero", "When the same argument starts up again, you put the kettle on. By the time everyone sits down, there’s room to listen. You’re still on your feet. Your own tea has gone cold.", "What would make this a break for you as well as everyone else?"],
  ["The Morning Ritual", "Before the house wakes up, you sit by the window with your cup. Those ten minutes make the day feel like yours. Today the house woke first. It’s noon and the cup is still empty.", "What part of that quiet morning could come with you into a busy afternoon?"],
  ["The Local Legend", "On Saturday you mend the bench under the tree your neighbor planted. Someone you’ll never meet will sit in its shade. Lately, you’re the only one who brings tools.", "Who might care about this bench for a reason you’ve never heard?"]
];
const words=n=>(myStory()?.card===n?'I got '+heProfiles[n].name+'.':'Meet '+heProfiles[n].name+', one of 28 profiles.')+' Try Lifny’s My Life with AI quiz. '+link;
const show=n=>{
 if($('cardShare').hasAttribute('open'))return;
 open(n);
 $('shareDone').textContent='';
 const dialog=$('cardShare'),native=$('openSheet'),status=$('shareDone'),art=window.artFiles[n],profile=heProfiles[n];
 if(!profile||!dialog.hasAttribute('open'))return;
 if(art){
  const [title,story,question]=deckStories[n];
  if(title===profile.name)$('sharePreview').alt=[title,profile.picks.join(' + '),'“'+profile.caption+'”',story,'A question worth asking. '+question,'Lifny · My Life with AI','Being better at being human.','For reflection'].join(' · ');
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
