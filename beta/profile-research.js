'use strict';
// Static reading list shared by the quiz, field guide and Science section.
// Only local dimension names select entries. No answer text goes into a URL.
window.profileResearch = (() => {
  const sources = {
    needs: ['Ryan & Deci (2000)', 'Self-determination theory and the facilitation of intrinsic motivation, social development, and well-being', 'American Psychologist', 'https://pubmed.ncbi.nlm.nih.gov/11392867/'],
    money: ['Netemeyer et al. (2018)', 'How Am I Doing? Perceived Financial Well-Being, Its Potential Antecedents, and Its Relation to Overall Well-Being', 'Journal of Consumer Research', 'https://doi.org/10.1093/jcr/ucx109'],
    bureau: ['Consumer Financial Protection Bureau', 'Why financial well-being?', 'Public agency framework', 'https://www.consumerfinance.gov/consumer-tools/financial-well-being/about/'],
    rest: ['Sonnentag & Fritz (2007)', 'The Recovery Experience Questionnaire', 'Journal of Occupational Health Psychology', 'https://pubmed.ncbi.nlm.nih.gov/17638488/'],
    helping: ['Hui et al. (2020)', 'Rewards of kindness? A meta-analysis of the link between prosociality and well-being', 'Psychological Bulletin', 'https://pubmed.ncbi.nlm.nih.gov/32881540/'],
    purpose: ['Martela & Steger (2016)', 'The three meanings of meaning in life', 'The Journal of Positive Psychology', 'https://doi.org/10.1080/17439760.2015.1137623'],
    values: ['Schwartz (2012)', 'An overview of the Schwartz theory of basic values', 'Online Readings in Psychology and Culture', 'https://doi.org/10.9707/2307-0919.1116']
  };
  const topics = {
    Meaning: ['Researchers distinguish having a purpose, making sense of your experiences and feeling that your life matters. Keeping a memory and returning to a project can speak to different parts of meaning.', 'purpose'],
    Money: ['Research separates the stress of managing money today from the security you expect in the future. The CFPB framework also asks how much room you have to handle a surprise expense.', 'money', 'bureau'],
    Wellbeing: ['Studies of recovery after work distinguish relaxing from mentally leaving work behind. You might sit down for a break and still be thinking about the last task.', 'rest'],
    Connection: ['Self-determination theory calls the feeling of belonging “relatedness.” A short coffee with a neighbor can offer a chance to feel close to someone.', 'needs'],
    Growth: ['In self-determination theory, competence means feeling capable. The moment a difficult step finally makes sense is one example of what that can feel like.', 'needs'],
    Freedom: ['Self-determination theory describes autonomy as feeling that a choice is your own. A carefully planned day can still feel free if you chose the plan.', 'needs'],
    Contribution: ['A review of 201 studies found a small average link between helping others and wellbeing. Results varied, so helping someone does not guarantee that you will feel better.', 'helping'],
    'Trade-offs': ['Schwartz describes how values can support each other or compete. The seven dimensions and 21 blends here are our own way of exploring those tensions.', 'values']
  };
  const limits = 'These sources explain related ideas. They do not validate the 28 profiles or tell us why you chose an answer.';
  function reference(key) {
    const [author,title,publication,url] = sources[key];
    return `<li><a href="${url}" target="_blank" rel="noopener noreferrer">${author}<span class="sr"> (opens in a new tab)</span></a> · ${title}. <em>${publication}</em></li>`;
  }
  function reading(names) {
    const keys = new Set();
    const paragraphs = names.map(name => {
      const [text,...refs] = topics[name];
      refs.forEach(k=>keys.add(k));
      return `<p><strong>${name}</strong> · ${text}</p>`;
    });
    return paragraphs.join('') + '<ul>' + [...keys].map(reference).join('') + '</ul>';
  }
  function panel(picks,personal=false,inline=false) {
    const names = picks.length===2 ? [...picks,'Trade-offs'] : picks;
    const title = personal ? 'Research on your priorities' : 'Research on these dimensions';
    const body = `<p>${limits}</p>${reading(names)}<button type="button" class="openLibrary">View all sources in The Science</button>`;
    return inline
      ? `<div class="profileSources"><strong>${title}</strong>${body}</div>`
      : `<details class="profileSources"><summary>${title}</summary>${body}</details>`;
  }
  function library() {
    const groups = [['Meaning'],['Money'],['Wellbeing'],['Connection','Growth','Freedom'],['Contribution'],['Trade-offs']];
    return `<details class="profileSources"><summary>Research &amp; Evidence Library</summary>
      <p>Explore the ideas behind the quiz. These publications are separate from the 52 computer simulations. ${limits}</p>
      <p>Each answer adds one point to one dimension. A tie lets you choose a card without adding a point. The examples on your card are illustrations.</p>
      ${groups.map(group=>'<div class="researchGroup">'+reading(group)+'</div>').join('')}
      <p>Links open in a new tab. Some publishers offer only the abstract for free.</p></details>`;
  }
  // The quiz is a same-origin srcdoc. Leave the user's result in that tab.
  document.addEventListener('click',event=>{
    if(!event.target.closest('.openLibrary'))return;
    const host = document.getElementById('profileLibrary') ? window : window.parent;
    const container = host.document.getElementById('profileLibrary');
    if(container && !container.querySelector('details'))container.innerHTML = library();
    const list = host.document.querySelector('#profileLibrary details');
    if(!list)return;
    const reader = host.document.getElementById('profileReader');
    if(reader.hasAttribute('open'))host.document.getElementById('readerClose').click();
    const show = () => {
      list.open=true;
      list.querySelector('summary').focus({preventScroll:true});
      list.scrollIntoView({block:'start'});
    };
    if(host.location.hash==='#science')show();
    else {
      host.addEventListener('hashchange',()=>host.requestAnimationFrame(show),{once:true});
      host.location.hash='science';
    }
  });
  return {panel,library};
})();
