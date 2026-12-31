"""Exercise all 28 homepage and field-guide readings offline with Playwright."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BETA = Path(__file__).resolve().parents[1] / "beta"


def check(browser, engine, width, touch):
    page = browser.new_page(viewport={"width": width, "height": 844},
                            has_touch=touch, service_workers="block", reduced_motion="reduce")
    page.set_default_timeout(8000)
    failures = []
    page.on("pageerror", lambda err: failures.append(str(err)))

    def local(route):
        url = urlsplit(route.request.url)
        path = (BETA / (url.path.lstrip("/") or "index.html")).resolve()
        if (url.netloc != "fixture.test" or route.request.method != "GET"
                or BETA not in path.parents or not path.is_file()):
            failures.append("Unexpected request " + url.path)
            return route.abort()
        route.fulfill(path=path)

    page.route("**/*", local)
    page.goto("https://fixture.test/")
    page.wait_for_selector("html[data-ready]", state="attached")
    rail = page.locator("#profileStrip")
    reader = page.locator("#profileReader")
    cards = rail.locator("button")

    def activate(control):
        if touch:
            control.tap()
        else:
            control.click()

    data = page.evaluate("heProfiles")
    assert len(data) == cards.count() == 28
    assert len(set(x["reflect"] for x in data)) == 28
    assert rail.evaluate("e => getComputedStyle(e).overflowX === 'auto' && e.scrollWidth > e.clientWidth")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#peekBack")).to_be_disabled()
    rail.evaluate("e=>e.scrollIntoView({block:'center'})")
    if engine == "chromium" and not touch:
        rail.hover()
        # Wait for scroll snap to settle before reversing the wheel gesture.
        rail.evaluate("""e=>e.addEventListener('scrollend',()=>{
            e.dataset.stopped=String(e.scrollLeft)
        },{once:true})""")
        page.mouse.wheel(440, 0)
        page.wait_for_function("Number(document.getElementById('profileStrip').dataset.stopped) > 1")
        expect(reader).to_be_hidden()
        page.mouse.wheel(-1200, 0)
        page.wait_for_function("document.getElementById('profileStrip').scrollLeft <= 1")
        expect(page.locator("#peekBack")).to_be_disabled()
    activate(page.locator("#peekNext"))
    expect(page.locator("#peekBack")).to_be_enabled()
    activate(page.locator("#peekBack"))
    expect(page.locator("#peekBack")).to_be_disabled()

    # Test one real touch/click path, native keyboard controls and a short screen.
    activate(cards.first)
    expect(reader).to_be_visible()
    expect(reader.locator("#readerTitle")).to_have_text(data[0]["name"])
    page.wait_for_function("document.getElementById('readerImage').naturalHeight === 1350")
    page.set_viewport_size({"width": 740, "height": 340})
    expect(reader.locator("img")).to_be_visible()
    expect(reader.locator("img")).to_have_css("object-fit", "contain")
    activate(page.locator("#readerJump"))
    expect(page.locator("#readerTitle")).to_be_in_viewport()
    expect(page.locator("#readerStory")).to_be_in_viewport()
    reader.evaluate("d=>d.scrollTop=d.scrollHeight")
    expect(page.locator("#readerQuestion")).to_be_in_viewport()
    assert reader.evaluate("d=>d.scrollTop>0 && d.scrollWidth<=d.clientWidth+1")
    activate(page.locator("#readerNext"))
    expect(page.locator("#readerCount")).to_have_text("Profile 2 of 28")
    assert reader.evaluate("d=>d.scrollTop<1")
    page.keyboard.press("ArrowLeft")
    expect(page.locator("#readerCount")).to_have_text("Profile 1 of 28")
    page.keyboard.press("Escape")
    expect(cards.first).to_be_focused()
    page.set_viewport_size({"width": width, "height": 844})
    page.keyboard.press("End")
    expect(cards.last).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#readerCount")).to_have_text("Profile 28 of 28")
    activate(page.locator("#readerNext"))
    expect(page.locator("#readerCount")).to_have_text("Profile 1 of 28")
    activate(page.locator("#readerClose"))
    expect(cards.first).to_be_focused()
    assert not page.evaluate("myStory()")

    # Exhaustive matching on the rendered page, including the focus return path.
    for selector in ["#profileStrip button", ".pcard"]:
        if selector == ".pcard":
            activate(page.locator('.peek a[href="#profiles"]'))
            page.locator("#profiles").wait_for()
            activate(page.locator(".pcard img").first)
            expect(reader).to_be_visible()
            activate(page.locator("#readerClose"))
            expect(page.locator(".guideOpen").first).to_be_focused()
        seen = page.evaluate("""async selector=>{
          const reader=document.getElementById('profileReader'), ids=[];
          for(const card of document.querySelectorAll(selector)){
            const id=Number(card.querySelector('img').dataset.art), data=heProfiles[id];
            const target=card.querySelector('.guideOpen') || card;
            target.click();
            if(!reader.open || reader.querySelector('h2').textContent!==data.name ||
               reader.querySelector('#readerPicks').textContent!==data.picks.join(' + ') ||
               reader.querySelector('#readerStory').textContent!==data.story ||
               reader.querySelector('#readerReading').textContent!==data.reading ||
               reader.querySelector('#readerQuestion').textContent!==data.reflect ||
               reader.querySelector('img').src!==new URL('cards/'+String(id+1).padStart(2,'0')+'.png?v=3',location.origin).href ||
               reader.scrollWidth>reader.clientWidth+1) throw Error('Profile mismatch '+id);
            const sources=reader.querySelector('.profileSources');
            if(!reader.querySelector('#readerAlternative').textContent.includes(data.alternative))
              throw Error('Missing alternative '+id);
            if(!sources || sources.open || !data.picks.every(name=>sources.textContent.includes(name))
               || !sources.querySelector('a')) throw Error('Research mismatch '+id);
            const closed=new Promise(resolve=>reader.addEventListener('close',resolve,{once:true}));
            reader.querySelector('#readerClose').click();
            await closed;
            if(document.activeElement!==target) throw Error('Focus mismatch '+id);
            ids.push(id);
          }
          return ids;
        }""", selector)
        assert sorted(seen) == list(range(28))
    activate(page.locator(".pcard summary").first)
    expect(page.locator(".pcard details p").first).to_have_text(data[0]["story"])
    assert not page.evaluate("myStory()")
    # Follow an actual quiz path and select a tied blend using the visible controls.
    page.evaluate("location.hash='profile'")
    page.locator("#profile").wait_for()
    quiz = page.frame_locator("#profileFrame")
    for letter in "BCCBCAA":
        activate(quiz.locator(".option").nth("ABC".index(letter)))
    expect(quiz.locator("h1")).to_have_text("You get one free Saturday this month. What goes in first?")
    expect(quiz.locator(".option")).to_have_count(2)
    activate(quiz.locator(".option").first)
    expect(quiz.locator("h1")).to_have_text("The Getaway Fund")
    expect(quiz.locator(".led")).to_have_text("Led by Money, with Freedom")
    expect(quiz.locator(".chose")).to_contain_text("take a bigger paycheck")
    expect(quiz.locator(".why .reason")).to_contain_text("Money came up in 3 of your seven choices. Freedom came next, with 2 of your seven choices and your tie-breaker.")
    activate(quiz.locator(".fold > summary", has_text="Read more about my result"))
    activate(quiz.locator(".trail summary").last)
    expect(quiz.locator(".trail li")).to_have_count(7)
    frame = page.locator("#profileFrame").element_handle().content_frame()
    assert frame.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    assert page.evaluate("myStory().card === 13")
    activate(quiz.locator(".profileSources summary"))
    expect(quiz.locator(".profileSources a")).to_have_count(6)
    expect(quiz.locator(".profileSources")).to_contain_text("Schwartz")
    assert frame.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    activate(quiz.locator(".openLibrary"))
    expect(page.locator("#profileLibrary details[open]")).to_be_visible()
    links = page.locator("#profileLibrary a")
    expect(links).to_have_count(48)
    groups = page.locator("#profileLibrary .researchGroup")
    expect(groups).to_have_count(11)
    for group in groups.all():
        summary = group.locator("summary")
        summary.press("Enter")
        expect(group.locator("a").first).to_be_visible()
        assert group.locator("a").count() == group.locator(".scope").count()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
        summary.press("Enter")
    assert links.evaluate_all("""links=>new Set(links.map(a=>a.href)).size===48 &&
        links.every(a=>a.protocol==='https:' && a.target==='_blank' &&
        a.relList.contains('noreferrer') && a.relList.contains('noopener') && !a.search)""")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    page.evaluate("location.hash='profile'")
    page.locator("#profile").wait_for()
    assert page.evaluate("myStory().card === 13")
    activate(quiz.get_by_text("Clear quiz & restart", exact=True))
    assert not page.evaluate("myStory()")
    if width == 428:
        paths = frame.evaluate(PATH_CHECK)
        assert paths == {"tied": 1200, "results": 9261, "profiles": 28}, paths
        print("PASS", engine, "2187 quiz paths and 9261 possible result states", flush=True)
    assert not failures, failures
    page.close()
    print("PASS", engine, width, "touch" if touch else "mouse", "all 28 in both views", flush=True)


PATH_CHECK = """() => {
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const primaries=new Set(), pairs=new Set(), seen=new Set(), possible=new Map();
  let tied=0, results=0;
  const pairKeys=new Set();
  for(let col=1;col<=3;col++)check(new Set(questions.map(q=>q[col][0])).size===7,'Position imbalance');
  for(const q of questions)for(const i of [1,2])for(let j=i+1;j<=3;j++)
    pairKeys.add([q[i][0],q[j][0]].sort().join('-'));
  check(pairKeys.size===21,'Pair imbalance');
  check(answers.length===0 && !story,'Expected a blank quiz');
  for(let n=0;n<2187;n++){
    const picks=questions.map((q,k)=>q[1+Math.floor(n/3**k)%3][0]);
    answers.splice(0,7,...picks);
    const count=profiles.map((_,id)=>picks.filter(d=>d===id).length);
    const best=count.map((v,i)=>v===Math.max(...count)?i:-1).filter(i=>i>=0);
    if(best.length>1)tied++;
    check(best.join()===leaders().join(),'Lead changed');
    for(const i of best){
      primaries.add(i);
      const max=Math.max(...count.filter((_,id)=>id!==i));
      const next=count.map((v,k)=>v===max&&k!==i?k:-1).filter(k=>k>=0);
      check(next.join()===runners(i).join(),'Blend changed');
      for(const j of next.length>1?[null,...next]:next){
        const r=explainChoices(i,j), card=cardID(i,j), d=heProfiles[card];
        results++;
        check(r.scores.join()===count.join(),'Counts changed');
        if(j!==null){
          pairs.add(card);
          check([dimension(i),dimension(j)].sort().join()===d.picks.slice().sort().join(),'Wrong blend');
        }
        check(r.rows.length===7 && r.rows.every((row,k)=>row.id===picks[k] && row.answer===questions[k].slice(1).find(([id])=>id===row.id)[1] && row.why.includes(dimension(row.id))),'Answer explanation mismatch');
        check(r.focus.id===i||r.focus.id===j,'Unrelated spotlight');
        const direct=j!==null&&r.rows.some(x=>(x.id===i&&x.alternatives.includes(j))||(x.id===j&&x.alternatives.includes(i)));
        check(!!r.across===(j!==null&&!direct),'False comparison');
        for(const row of r.rows){
          seen.add(row.q+'-'+row.id);
          check(r.lead.includes(row.action)===(row.id===i),'Incorrect primary example');
          check(r.companion.includes(row.action)===(row.id===j),'Incorrect blend example');
        }
        if(!possible.has(card))possible.set(card,{i,j,picks});
      }
    }
  }
  check(primaries.size===7 && pairs.size===21 && seen.size===21 && possible.size===28,'Insufficient coverage');
  for(const [id,{i,j,picks}] of possible){
    // Tie-break points settle a result without changing the seven answers.
    answers.splice(0,7,...picks);extra.splice(0,extra.length,...(j===null?[]:[i,i,j]));
    second=null;result(i);
    check(second===j,'Blend not settled');
    const profile=heProfiles[id], r=explainChoices(i,j);
    check(story.card===id && main.querySelector('h1').textContent===profile.name && story.name===profile.name && main.querySelector('.personal').textContent===profile.story && main.querySelector('.chose').textContent===(r.lead+' '+r.companion),'Wrong primary');
    check(main.querySelectorAll('.trail li').length===7 && main.querySelectorAll('.trail dt').length===7,'Incomplete breakdown');
    check(main.querySelector('.interpret .reflection').textContent===profile.reflect,'Wrong prompt');
    check(main.querySelector('.interpret').textContent.includes(profile.reading),'Wrong long reading');
    const sources=main.querySelector('.profileSources');
    check(main.textContent.includes(profile.alternative),'Missing alternative');
    check(profile.picks.every(k=>sources.textContent.includes(k)),'Missing research');
    check(!r.rows.some(row=>sources.textContent.includes(row.answer)),'Answer in citations');
    check(!main.innerHTML.includes('undefined'),'Undefined content');
    check(!r.rows.some(row=>JSON.stringify(story).includes(row.answer)),'Raw answer in story');
    const savedStory=story;
    result((i+1)%7,true);
    check(story===savedStory && !main.querySelector('.moment') && !main.querySelector('.trail'),'Preview changed my story');
  }
  // Every close result must settle within three questions, with one lead and one blend.
  let most=0;const reached=new Set();
  for(let n=0;n<2187;n++){
    const picks=questions.map((q,k)=>q[1+Math.floor(n/3**k)%3][0]);
    answers.splice(0,7,...picks);
    const walk=()=>{
      const ids=contenders();
      if(!ids.length){
        const lead=leaders(),next=runners(lead[0]);
        check(lead.length===1 && (solo() || next.length===1),'Unsettled result');
        check(tally()[lead[0]]>0 && (solo() || tally()[next[0]]>0),'Profile without an answer');
        reached.add(cardID(lead[0],solo()?null:next[0]));
        check(Math.max(...tally())>2 || extra.length>0,'Close result skipped its tie-break');
        most=Math.max(most,extra.length);return;
      }
      check(extra.length<deciders.length && ids.length>1,'Too many tie-breaks');
      for(const id of ids){extra.push(id);walk();extra.pop()}
    };
    extra.length=0;walk();
  }
  check(most===3,'Unexpected tie-break depth');
  check(reached.size===28,'A profile can no longer be reached');
  resetAll();
  check(!story && !answers.length && second===null,'Quiz did not clear');
  return {tied,results,profiles:possible.size};
}
"""


if __name__ == "__main__":
    with sync_playwright() as pw:
        for engine in os.getenv("HE_BROWSER", "chromium firefox webkit").split():
            binary = os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE") if engine == "chromium" else None
            browser = getattr(pw, engine).launch(executable_path=binary)
            for width in (320, 428, 1440):
                check(browser, engine, width, width < 1000)
            browser.close()
