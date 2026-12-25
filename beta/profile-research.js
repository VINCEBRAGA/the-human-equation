'use strict';
// Static reading list shared by the quiz, field guide and Science section.
// Only local dimension names select entries. No answer text goes into a URL.
window.profileResearch = (() => {
  const records = [
  {
    "id": "values",
    "topic": "Trade-offs",
    "author": "Schwartz (2012)",
    "title": "An overview of the Schwartz theory of basic values",
    "journal": "Online Readings in Psychology and Culture",
    "url": "https://doi.org/10.9707/2307-0919.1116",
    "design": "Theory review.",
    "finding": "Some values have compatible aims while others can compete.",
    "limit": "The ten values in this framework differ from our seven priorities."
  },
  {
    "id": "purpose",
    "topic": "Meaning",
    "author": "Martela & Steger (2016)",
    "title": "The three meanings of meaning in life: Distinguishing coherence, purpose, and significance",
    "journal": "The Journal of Positive Psychology",
    "url": "https://doi.org/10.1080/17439760.2015.1137623",
    "design": "Conceptual analysis.",
    "finding": "Meaning can involve purpose, making sense of experience and feeling that life matters.",
    "limit": "Recording memories is our illustration. It may have other explanations."
  },
  {
    "id": "helping",
    "topic": "Contribution",
    "author": "Hui et al. (2020)",
    "title": "Rewards of kindness? A meta-analysis of the link between prosociality and well-being",
    "journal": "Psychological Bulletin",
    "url": "https://pubmed.ncbi.nlm.nih.gov/32881540/",
    "design": "Meta-analysis of 201 independent samples with 198,213 participants.",
    "finding": "The average correlation between helping and wellbeing was small (r = 0.13, 95% confidence interval 0.12 to 0.15).",
    "limit": "Results varied across studies. A correlation cannot show that helping caused the difference."
  },
  {
    "id": "rest",
    "topic": "Wellbeing",
    "author": "Sonnentag & Fritz (2007)",
    "title": "The Recovery Experience Questionnaire: Development and validation of a measure for assessing recuperation and unwinding from work",
    "journal": "Journal of Occupational Health Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/17638488/",
    "design": "Questionnaire development and testing with 930 people in two samples.",
    "finding": "Relaxing and switching off mentally after work were distinguishable experiences.",
    "limit": "Our rest options cover only a small part of wellbeing."
  },
  {
    "id": "money",
    "topic": "Money",
    "author": "Netemeyer et al. (2018)",
    "title": "How Am I Doing? Perceived Financial Well-Being, Its Potential Antecedents, and Its Relation to Overall Well-Being",
    "journal": "Journal of Consumer Research",
    "url": "https://doi.org/10.1093/jcr/ucx109",
    "design": "Consumer narratives and surveys plus two experiments.",
    "finding": "Stress over current expenses and a sense of future security can differ.",
    "limit": "Choosing extra pay tells us neither your income nor your financial stress."
  },
  {
    "id": "bureau",
    "topic": "Money",
    "author": "Consumer Financial Protection Bureau",
    "title": "Why financial well-being?",
    "journal": "Public agency framework",
    "url": "https://www.consumerfinance.gov/consumer-tools/financial-well-being/about/",
    "design": "Public agency framework.",
    "finding": "The ability to absorb an unexpected expense is one aspect of financial wellbeing.",
    "limit": "Our quiz does not administer the CFPB questionnaire."
  },
  {
    "id": "needs",
    "topic": "Shared needs",
    "author": "Ryan & Deci (2000)",
    "title": "Self-determination theory and the facilitation of intrinsic motivation, social development, and well-being",
    "journal": "American Psychologist",
    "url": "https://pubmed.ncbi.nlm.nih.gov/11392867/",
    "design": "Theory and research review.",
    "finding": "Self-determination theory distinguishes relatedness, competence and autonomy. These inform Connection, Growth and Freedom.",
    "limit": "Approaching a new activity can involve all three needs at once."
  },
  {
    "topic": "Meaning",
    "author": "Steger et al. (2006)",
    "title": "The Meaning in Life Questionnaire: Assessing the presence of and search for meaning in life",
    "journal": "Journal of Counseling Psychology",
    "url": "https://doi.org/10.1037/0022-0167.53.1.80",
    "design": "Questionnaire development across three studies.",
    "finding": "Feeling a sense of meaning and looking for it can be assessed separately.",
    "limit": "Choosing a project does not distinguish these experiences.",
    "id": "meaning-1"
  },
  {
    "topic": "Meaning",
    "author": "George & Park (2017)",
    "title": "The Multidimensional Existential Meaning Scale: A tripartite approach to measuring meaning in life",
    "journal": "The Journal of Positive Psychology",
    "url": "https://doi.org/10.1080/17439760.2016.1209546",
    "design": "Scale development.",
    "finding": "Understanding life, having direction and feeling that you matter can be examined separately.",
    "limit": "One answer about a memory cannot measure all three.",
    "id": "meaning-2"
  },
  {
    "topic": "Meaning",
    "author": "Martela & Steger (2023)",
    "title": "The role of significance relative to the other dimensions of meaning in life – an examination utilizing the three dimensional meaning in life scale (3DM)",
    "journal": "The Journal of Positive Psychology",
    "url": "https://doi.org/10.1080/17439760.2022.2070528",
    "design": "Questionnaire studies.",
    "finding": "Significance, purpose and coherence were closely related but could be measured separately.",
    "limit": "These relationships do not tell us why a particular memory matters to you.",
    "id": "meaning-3"
  },
  {
    "topic": "Meaning",
    "author": "King et al. (2006)",
    "title": "Positive affect and the experience of meaning in life",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://doi.org/10.1037/0022-3514.90.1.179",
    "design": "Six studies including experiments.",
    "finding": "Positive mood can influence whether life feels meaningful in the moment.",
    "limit": "A single response may depend on the day.",
    "id": "meaning-4"
  },
  {
    "topic": "Money",
    "author": "Brüggen et al. (2017)",
    "title": "Financial well-being: A conceptualization and research agenda",
    "journal": "Journal of Business Research",
    "url": "https://doi.org/10.1016/j.jbusres.2017.03.013",
    "design": "Conceptual review.",
    "finding": "The authors connect financial wellbeing to perceived security and the ability to sustain a desired lifestyle.",
    "limit": "This framework does not set a universal savings goal.",
    "id": "money-1"
  },
  {
    "topic": "Money",
    "author": "Kahneman & Deaton (2010)",
    "title": "High income improves evaluation of life but not emotional well-being",
    "journal": "PNAS",
    "url": "https://doi.org/10.1073/pnas.1011492107",
    "design": "US survey analysis.",
    "finding": "Life evaluation and daily feelings showed different relationships with income.",
    "limit": "Later work revisited the apparent plateau. Avoid treating it as a universal threshold.",
    "id": "money-2"
  },
  {
    "topic": "Money",
    "author": "Killingsworth et al. (2023)",
    "title": "Income and emotional well-being: A conflict resolved",
    "journal": "PNAS",
    "url": "https://doi.org/10.1073/pnas.2208661120",
    "design": "Reanalysis of repeated reports of daily experience.",
    "finding": "The association between income and emotional wellbeing differed across levels of happiness.",
    "limit": "The analysis cannot predict the effect of a raise for one person.",
    "id": "money-3"
  },
  {
    "topic": "Money",
    "author": "Killingsworth (2021)",
    "title": "Experienced well-being rises with income, even above $75,000 per year",
    "journal": "PNAS",
    "url": "https://doi.org/10.1073/pnas.2016976118",
    "design": "Repeated reports from employed US adults.",
    "finding": "Average daily emotional wellbeing rose across the income range studied.",
    "limit": "See the 2023 reanalysis of how this varied across people.",
    "id": "money-4"
  },
  {
    "topic": "Wellbeing",
    "author": "Diener et al. (1985)",
    "title": "The Satisfaction With Life Scale",
    "journal": "Journal of Personality Assessment",
    "url": "https://doi.org/10.1207/s15327752jpa4901_13",
    "design": "Scale development.",
    "finding": "People can evaluate their life as a whole separately from reporting their feelings.",
    "limit": "Choosing rest tells us little about overall life satisfaction.",
    "id": "wellbeing-1"
  },
  {
    "topic": "Wellbeing",
    "author": "Topp et al. (2015)",
    "title": "The WHO-5 Well-Being Index: A systematic review of the literature",
    "journal": "Psychotherapy and Psychosomatics",
    "url": "https://doi.org/10.1159/000376585",
    "design": "Systematic review.",
    "finding": "Across 213 articles, a five-question scale was a valid short measure of wellbeing and a sensitive screen for depression.",
    "limit": "This quiz does not use or score that instrument.",
    "id": "wellbeing-2"
  },
  {
    "topic": "Wellbeing",
    "author": "Scott et al. (2021)",
    "title": "Improving sleep quality leads to better mental health: A meta-analysis of randomised controlled trials",
    "journal": "Sleep Medicine Reviews",
    "url": "https://doi.org/10.1016/j.smrv.2021.101556",
    "design": "Meta-analysis of randomized trials.",
    "finding": "Interventions that improved sleep also improved mental health on average.",
    "limit": "Choosing an early night cannot establish sleep quality or mental health.",
    "id": "wellbeing-3"
  },
  {
    "topic": "Wellbeing",
    "author": "Bennett et al. (2018)",
    "title": "Recovery from work-related effort: A meta-analysis",
    "journal": "Journal of Organizational Behavior",
    "url": "https://doi.org/10.1002/job.2217",
    "design": "Meta-analysis of 54 independent samples.",
    "finding": "Different ways to unwind after work have different links with fatigue and energy.",
    "limit": "Work recovery covers only part of wellbeing.",
    "id": "wellbeing-4"
  },
  {
    "topic": "Trade-offs",
    "author": "Schwartz et al. (2012)",
    "title": "Refining the theory of basic individual values",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://doi.org/10.1037/a0029393",
    "design": "Theory and cross-national survey tests.",
    "finding": "The authors distinguish 19 more specific values organized by how their goals relate.",
    "limit": "Those 19 values do not map directly onto our seven topics.",
    "id": "trade-offs-1"
  },
  {
    "topic": "Trade-offs",
    "author": "Bardi & Schwartz (2003)",
    "title": "Values and behavior: Strength and structure of relations",
    "journal": "Personality and Social Psychology Bulletin",
    "url": "https://doi.org/10.1177/0146167203254602",
    "design": "Three studies.",
    "finding": "Some values were strongly tied to everyday behavior. Security and helping values were only marginally tied to it.",
    "limit": "A choice in a story cannot establish a lasting habit.",
    "id": "trade-offs-2"
  },
  {
    "topic": "Trade-offs",
    "author": "Maio et al. (2009)",
    "title": "Changing, priming, and acting on values: Effects via motivational relations in a circular model",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://doi.org/10.1037/a0016420",
    "design": "Experiments.",
    "finding": "Making a value more prominent can affect responses to related and competing goals.",
    "limit": "Our blends have not undergone these experiments.",
    "id": "trade-offs-3"
  },
  {
    "topic": "Trade-offs",
    "author": "Schwartz & Cieciuch (2022)",
    "title": "Measuring the refined theory of individual values in 49 cultural groups: Psychometrics of the Revised Portrait Value Questionnaire",
    "journal": "Assessment",
    "url": "https://doi.org/10.1177/1073191121998760",
    "design": "Cross-cultural measurement study.",
    "finding": "In 49 cultural groups, the questionnaire reliably measured 15 of 19 values in most groups.",
    "limit": "This leaves the cross-cultural performance of our quiz open.",
    "id": "trade-offs-4"
  },
  {
    "topic": "Choice context",
    "author": "Shafir et al. (1993)",
    "title": "Reason-based choice",
    "journal": "Cognition",
    "url": "https://doi.org/10.1016/0010-0277(93)90034-S",
    "design": "Review and decision theory.",
    "finding": "People may construct reasons to resolve difficult choices.",
    "limit": "Several reasons can fit the same answer.",
    "id": "choice-context-1"
  },
  {
    "topic": "Choice context",
    "author": "Tversky & Kahneman (1981)",
    "title": "The framing of decisions and the psychology of choice",
    "journal": "Science",
    "url": "https://doi.org/10.1126/science.7455683",
    "design": "Decision experiments.",
    "finding": "Different descriptions of equivalent options sometimes changed preferences.",
    "limit": "We have yet to test alternative wording here.",
    "id": "choice-context-2"
  },
  {
    "topic": "Choice context",
    "author": "Slovic (1995)",
    "title": "The construction of preference",
    "journal": "American Psychologist",
    "url": "https://doi.org/10.1037/0003-066X.50.5.364",
    "design": "Research review.",
    "finding": "People can form preferences while answering a question.",
    "limit": "A result may be specific to this moment.",
    "id": "choice-context-3"
  },
  {
    "topic": "Choice context",
    "author": "Huber et al. (1982)",
    "title": "Adding asymmetrically dominated alternatives: Violations of regularity and the similarity hypothesis",
    "journal": "Journal of Consumer Research",
    "url": "https://doi.org/10.1086/208899",
    "design": "Consumer choice experiments.",
    "finding": "Adding a less attractive option sometimes increased preference for another option.",
    "limit": "Later studies often failed to find this effect outside highly simplified choices. It may not apply here.",
    "id": "choice-context-4"
  },
  {
    "topic": "Measurement",
    "author": "Brown & Maydeu-Olivares (2011)",
    "title": "Item response modeling of forced-choice questionnaires",
    "journal": "Educational and Psychological Measurement",
    "url": "https://doi.org/10.1177/0013164410375112",
    "design": "Statistical methods.",
    "finding": "When choices compete for a fixed total, one score depends on the others.",
    "limit": "Our simple counts are unsuitable for ranking people.",
    "id": "measurement-1"
  },
  {
    "topic": "Measurement",
    "author": "Boateng et al. (2018)",
    "title": "Best practices for developing and validating scales for health, social, and behavioral research: A primer",
    "journal": "Frontiers in Public Health",
    "url": "https://doi.org/10.3389/fpubh.2018.00149",
    "design": "Methods primer.",
    "finding": "Developing questions, testing them with people and evaluating the resulting scores are separate steps.",
    "limit": "Passing software tests leaves the human studies to do.",
    "id": "measurement-2"
  },
  {
    "topic": "Measurement",
    "author": "Campbell & Fiske (1959)",
    "title": "Convergent and discriminant validation by the multitrait-multimethod matrix",
    "journal": "Psychological Bulletin",
    "url": "https://doi.org/10.1037/h0046016",
    "design": "Methods framework.",
    "finding": "Compare related and distinct concepts using more than one method.",
    "limit": "Recognizing yourself in a story alone cannot establish accuracy.",
    "id": "measurement-3"
  },
  {
    "topic": "Measurement",
    "author": "Flake & Fried (2020)",
    "title": "Measurement schmeasurement: Questionable measurement practices and how to avoid them",
    "journal": "Advances in Methods and Practices in Psychological Science",
    "url": "https://doi.org/10.1177/2515245920952393",
    "design": "Methods review.",
    "finding": "Researchers should explain why they chose each measure and how they calculated scores.",
    "limit": "Disclosure makes a rule inspectable. Testing still matters.",
    "id": "measurement-4"
  },
  {
    "topic": "Measurement",
    "author": "Putnick & Bornstein (2016)",
    "title": "Measurement invariance conventions and reporting: The state of the art and future directions for psychological research",
    "journal": "Developmental Review",
    "url": "https://doi.org/10.1016/j.dr.2016.06.004",
    "design": "Methods review.",
    "finding": "Before comparing groups or occasions, researchers check whether scores carry comparable meanings.",
    "limit": "We have no such evidence for these profiles.",
    "id": "measurement-5"
  },
  {
    "topic": "Connection",
    "author": "Baumeister & Leary (1995)",
    "title": "The need to belong: desire for interpersonal attachments as a fundamental human motivation",
    "journal": "Psychological Bulletin",
    "url": "https://pubmed.ncbi.nlm.nih.gov/7777651/",
    "design": "Review of research on social bonds.",
    "finding": "People often form relationships readily and resist losing longstanding ties.",
    "limit": "The review cannot tell how much contact any one person wants.",
    "id": "connection-1"
  },
  {
    "topic": "Connection",
    "author": "Holt-Lunstad et al. (2010)",
    "title": "Social relationships and mortality risk: a meta-analytic review",
    "journal": "PLOS Medicine",
    "url": "https://pubmed.ncbi.nlm.nih.gov/20668659/",
    "design": "Meta-analysis of 148 studies with 308,849 people.",
    "finding": "Stronger social relationships were associated with higher odds of survival during follow-up.",
    "limit": "Health may also shape social participation. The studies used different measures of connection.",
    "id": "connection-2"
  },
  {
    "topic": "Connection",
    "author": "Epley & Schroeder (2014)",
    "title": "Mistakenly seeking solitude",
    "journal": "Journal of Experimental Psychology: General",
    "url": "https://pubmed.ncbi.nlm.nih.gov/25019381/",
    "design": "Field experiments with bus and train commuters.",
    "finding": "Commuters asked to talk to a stranger reported a more pleasant trip than those asked to keep to themselves.",
    "limit": "A short journey tells us little about lasting friendship or the value of chosen solitude.",
    "id": "connection-3"
  },
  {
    "topic": "Connection",
    "author": "Sandstrom & Dunn (2014)",
    "title": "Social Interactions and Well-Being: The Surprising Power of Weak Ties",
    "journal": "Personality and Social Psychology Bulletin",
    "url": "https://pubmed.ncbi.nlm.nih.gov/24769739/",
    "design": "Three studies of everyday encounters.",
    "finding": "Students reported a greater sense of belonging on days they spoke with more classmates than usual.",
    "limit": "People may also seek more contact on days when they already feel good.",
    "id": "connection-4"
  },
  {
    "topic": "Growth",
    "author": "Ryff & Keyes (1995)",
    "title": "The structure of psychological well-being revisited",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/7473027/",
    "design": "Telephone interviews with 1,108 adults aged 25 and older.",
    "finding": "The responses supported a model in which personal growth is one of six aspects of wellbeing.",
    "limit": "Later researchers disagreed about whether the six aspects, including growth and purpose, are truly separate.",
    "id": "growth-1"
  },
  {
    "topic": "Growth",
    "author": "Robitschek et al. (2012)",
    "title": "Development and psychometric evaluation of the Personal Growth Initiative Scale-II",
    "journal": "Journal of Counseling Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/22352950/",
    "design": "Three studies developed and tested a questionnaire with students and community members.",
    "finding": "Taking steps to grow involved readiness, planning, finding resources and acting deliberately.",
    "limit": "The questionnaire measures an approach to change. A single choice to learn cannot capture all four aspects.",
    "id": "growth-2"
  },
  {
    "topic": "Growth",
    "author": "Macnamara & Burgoyne (2023)",
    "title": "Do growth mindset interventions impact students’ academic achievement? A systematic review and meta-analysis with recommendations for best practices",
    "journal": "Psychological Bulletin",
    "url": "https://pubmed.ncbi.nlm.nih.gov/36326645/",
    "design": "Meta-analysis of 63 studies with 97,672 students.",
    "finding": "Lessons about growth mindset had a very small average effect on grades. The strongest studies found no clear effect.",
    "limit": "Another 2023 review found larger effects in some groups. Neither tells us whether you enjoy learning.",
    "id": "growth-3"
  },
  {
    "topic": "Growth",
    "author": "Sisk et al. (2018)",
    "title": "To What Extent and Under Which Circumstances Are Growth Mind-Sets Important to Academic Achievement? Two Meta-Analyses",
    "journal": "Psychological Science",
    "url": "https://pubmed.ncbi.nlm.nih.gov/29505339/",
    "design": "Two meta-analyses. The first covered 365,915 students.",
    "finding": "Overall, beliefs about the ability to improve had a weak link to grades. Interventions also had small average effects.",
    "limit": "Academic results tell us little about the pleasure of learning for its own sake.",
    "id": "growth-4"
  },
  {
    "topic": "Freedom",
    "author": "Chirkov et al. (2003)",
    "title": "Differentiating autonomy from individualism and independence: a self-determination theory perspective on internalization of cultural orientations and well-being",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/12518973/",
    "design": "Study of 559 people in South Korea, Russia, Turkey and the United States.",
    "finding": "People who personally endorsed the cultural practices they followed tended to report greater wellbeing across the four countries.",
    "limit": "A person can willingly follow a shared tradition. Living independently is a separate question.",
    "id": "freedom-1"
  },
  {
    "topic": "Freedom",
    "author": "Patall et al. (2008)",
    "title": "The effects of choice on intrinsic motivation and related outcomes: a meta-analysis of research findings",
    "journal": "Psychological Bulletin",
    "url": "https://pubmed.ncbi.nlm.nih.gov/18298272/",
    "design": "Meta-analysis of 41 studies with adults and children.",
    "finding": "Offering a choice tended to increase interest in a task and the effort people put into it.",
    "limit": "Results varied with age, rewards and the kinds of choices offered.",
    "id": "freedom-2"
  },
  {
    "topic": "Freedom",
    "author": "Whillans et al. (2017)",
    "title": "Buying time promotes happiness",
    "journal": "Proceedings of the National Academy of Sciences",
    "url": "https://pubmed.ncbi.nlm.nih.gov/28739889/",
    "design": "Surveys of 6,271 people in four countries and a field experiment.",
    "finding": "In the experiment, working adults felt happier after a purchase that saved time than after buying a material item.",
    "limit": "A short-term spending comparison cannot establish the value of flexible hours or affordability for a household.",
    "id": "freedom-3"
  },
  {
    "topic": "Freedom",
    "author": "Joyce et al. (2010)",
    "title": "Flexible working conditions and their effects on employee health and wellbeing",
    "journal": "Cochrane Database of Systematic Reviews",
    "url": "https://pubmed.ncbi.nlm.nih.gov/20166100/",
    "design": "Systematic review of ten controlled studies comparing conditions before and after workplace changes.",
    "finding": "Choosing your own shifts appeared to help wellbeing. The one study of flexible start and finish times found no significant effect.",
    "limit": "That makes the link to our “choose my own hours” option unproven. The studies had methodological weaknesses.",
    "id": "freedom-4"
  },
  {
    "topic": "Contribution",
    "author": "Aknin et al. (2020)",
    "title": "Does spending money on others promote happiness?: A registered replication report",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/32250135/",
    "design": "Three preregistered experiments with 712, 1,950 and 5,199 people.",
    "finding": "Spending on others lifted happiness in two of the three experiments, though in the largest the difference was small. One found no clear difference.",
    "limit": "A separate 2022 repeat of an earlier experiment gave mixed results. A short spending task tells us little about ongoing care or financial strain.",
    "id": "contribution-1"
  },
  {
    "topic": "Contribution",
    "author": "Aknin et al. (2013)",
    "title": "Prosocial spending and well-being: cross-cultural evidence for a psychological universal",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/23421360/",
    "design": "Survey data from 136 countries and experiments in selected countries.",
    "finding": "Spending on others was associated with greater happiness across countries at different income levels.",
    "limit": "The surveys alone cannot establish cause. The experiments covered fewer settings.",
    "id": "contribution-2"
  },
  {
    "topic": "Contribution",
    "author": "Weinstein & Ryan (2010)",
    "title": "When helping helps: autonomous motivation for prosocial behavior and its influence on well-being for the helper and recipient",
    "journal": "Journal of Personality and Social Psychology",
    "url": "https://pubmed.ncbi.nlm.nih.gov/20085397/",
    "design": "Four studies including daily diaries and experiments.",
    "finding": "Helping by choice rather than under pressure appeared to benefit both the helper and the recipient.",
    "limit": "Selecting a helpful act in a quiz leaves the reason for helping open.",
    "id": "contribution-3"
  },
  {
    "topic": "Contribution",
    "author": "Jenkinson et al. (2013)",
    "title": "Is volunteering a public health intervention? A systematic review and meta-analysis of the health and survival of volunteers",
    "journal": "BMC Public Health",
    "url": "https://pubmed.ncbi.nlm.nih.gov/23968220/",
    "design": "Systematic review of volunteering studies, including experiments and follow-up studies.",
    "finding": "Observational studies linked volunteering to better mental health. Experiments did not confirm those benefits.",
    "limit": "People who are already healthier may find it easier to volunteer.",
    "id": "contribution-4"
  }
];
  const sources = new Map(records.map(r => [r.id,r]));
  const topics = {
    Meaning: ['Researchers distinguish having a purpose, making sense of your experiences and feeling that your life matters. Keeping a memory and returning to a project can speak to different parts of meaning.', 'purpose'],
    Money: ['Research separates the stress of managing money today from the security you expect in the future. The CFPB framework also asks how much room you have to handle a surprise expense.', 'money', 'bureau'],
    Wellbeing: ['In this quiz, Wellbeing focuses on rest. Studies of recovery after work distinguish relaxing from mentally leaving work behind. You might sit down for a break and still be thinking about the last task.', 'rest'],
    Connection: ['Self-determination theory calls the feeling of belonging “relatedness.” A short coffee with a neighbor can offer a chance to feel close to someone.', 'needs'],
    Growth: ['In self-determination theory, competence means feeling capable. Growth includes more than competence. The moment a difficult step finally makes sense is one example of what that can feel like.', 'needs'],
    Freedom: ['Self-determination theory describes autonomy as feeling that a choice is your own. A carefully planned day can still feel free if you chose the plan.', 'needs'],
    Contribution: ['A review of 201 independent samples found a small average link between helping others and wellbeing. Results varied, so helping someone does not guarantee that you will feel better.', 'helping'],
    'Trade-offs': ['Schwartz describes how values can support each other or compete. The seven dimensions and 21 blends here are our own way of exploring those tensions.', 'values']
  };
  const limits = 'These sources explain related ideas. They do not validate the 28 profiles or tell us why you chose an answer.';
  const escape = value => value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  function reference(key,full=false) {
    const {author,title,journal,url,design,finding,limit} = sources.get(key);
    return `<li><a href="${url}" target="_blank" rel="noopener noreferrer">${escape(author)}<span class="sr"> (opens in a new tab)</span></a> · ${escape(title)}. <em>${escape(journal)}</em>
      ${full ? `<p><strong>${escape(design)}</strong> ${escape(finding)}</p><p class="scope">What to keep in mind · ${escape(limit)}</p>` : ''}</li>`;
  }
  const highlights = {
    Money:'money-1', Meaning:'meaning-1', Wellbeing:'wellbeing-4',
    Connection:'connection-4', Growth:'growth-2', Freedom:'freedom-1', Contribution:'contribution-3'
  };
  function reading(names) {
    const used = new Set();
    return names.map(name => {
      const [text,...refs] = topics[name];
      const related = sources.get(highlights[name]);
      return `<div class="topicReading"><p><strong>${name}</strong> · ${text}</p>
        ${related ? `<p>${escape(related.finding)} ${escape(related.limit)}</p>` : ''}
        <ul>${refs.filter(k=>!used.has(k)).map(k=>{used.add(k);return reference(k)}).join('')}${related ? reference(related.id) : ''}</ul></div>`;
    }).join('');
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
    const groups = ['Meaning','Money','Wellbeing','Connection','Growth','Freedom','Contribution','Shared needs','Trade-offs','Choice context','Measurement'];
    return `<details class="profileSources"><summary>Research &amp; Evidence Library</summary>
      <p>Explore ${records.length} sources. ${limits}</p>
      <p><strong>Personal reflection</strong> · Each answer adds one point. All seven priorities appear three times and meet each other once. In 1,200 of 2,187 possible answer patterns, several priorities tie for first. This counts patterns, not people. Your tie-break adds no points. A different answer can change your reading.</p>
      <p><strong>Academic research</strong> describes what studies found. <strong>Theoretical foundations</strong> explain ideas behind the questions. The CFPB entry is a public agency framework. <strong>Computer simulations</strong> use fictional people in the 52 experiments below. They do not test these profiles.</p>
      <p>Start with a priority or explore how choices work. Connection, Growth and Freedom also draw on Shared needs. Links open in a new tab. Some publishers offer only the abstract for free.</p>
      ${groups.map(group=>{
        const entries=records.filter(r=>r.topic===group);
        return `<details class="researchGroup"><summary>${group} · ${entries.length}</summary><ul>${entries.map(r=>reference(r.id,true)).join('')}</ul></details>`;
      }).join('')}</details>`;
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
