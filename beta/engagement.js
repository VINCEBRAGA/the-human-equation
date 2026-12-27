// Opt-in only. No external script, cookie, queue, durable ID or automatic event capture.
(() => {
  const enabled = true;
  const website = '02456fda-012c-4d26-9626-be75878da9b7';
  const root = '/the-human-equation/';
  const eligible = () => enabled && /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(website)
    && location.origin === 'https://vincebraga.github.io'
    && [root, root+'index.html', root+'beta/', root+'beta/index.html'].includes(location.pathname)
    && navigator.globalPrivacyControl !== true && navigator.doNotTrack !== '1';
  if (!eligible() || typeof window.crypto?.randomUUID !== 'function'
      || typeof AbortController !== 'function' || typeof fetch !== 'function') return;

  const panel = document.getElementById('usageChoice');
  const allow = document.getElementById('usageAllow');
  const decline = document.getElementById('usageDecline');
  const change = document.getElementById('usageChange');
  const status = document.getElementById('usageStatus');
  const options = document.getElementById('usageOptions');
  const channels = new Map([['linkedin.com','linkedin'],['www.linkedin.com','linkedin'],
    ['lnkd.in','linkedin'],['github.com','github'],['www.google.com','google']]);
  function source() {
    const params = new URLSearchParams(location.search);
    const campaign = params.get('utm_campaign');
    if (params.get('utm_source') === 'linkedin' && /^he[0-9]{3}$/.test(campaign))
      return '?utm_source=linkedin&utm_campaign='+campaign;
    try {
      const host = new URL(document.referrer).hostname;
      if (host !== location.hostname) return '?utm_source='+(channels.get(host) || 'other');
    } catch { /* Unknown source. */ }
    return '';
  }

  let consent, view, campaign;
  const counted = new Set();
  async function send(name) {
    if (!consent || !eligible()) return;
    const current = consent;
    const first = !current.started;
    current.started = true;
    const payload = {website, hostname:location.hostname, salt:consent.salt, url:root+view+campaign};
    if (name) payload.name = name;
    // Only the fixed fields above go to Umami. Never forward document URLs or text.
    let confirmed = false;
    try {
      const response = await fetch('https://gateway.umami.is/api/send', {
        method:'POST', credentials:'omit', referrerPolicy:'no-referrer', redirect:'error',
        headers:{'Content-Type':'application/json'}, signal:current.controller.signal,
        body:JSON.stringify({type:'event', payload})
      });
      if (first && response.ok) {
        // Check the acknowledgement without retaining or forwarding any identifiers.
        const ack = await response.json();
        confirmed = !!(ack?.sessionId && ack?.visitId);
      }
    } catch { /* A blocked request must never interrupt the experience. */ }
    if (first && consent === current)
      status.textContent = confirmed ? 'Umami received this visit.' : 'Visit delivery unconfirmed.';
  }
  function page() {
    if (!consent) return;
    const next = ['home','life','profile','profiles','ai','science','summary']
      .find(id => !document.getElementById(id).hidden);
    if (next && next !== view) {
      view = next;
      send();
    }
  }
  function milestone(name) {
    if (!consent || counted.has(name)) return;
    if (!['scenario-result','profile-start','profile-complete','story-download',
          'checkin-save','plan-save','feedback-received'].includes(name)
        && !/^chart-([1-9]|[1-4][0-9]|5[0-2])$/.test(name)) return;
    if (name === 'profile-complete' && !counted.has('profile-start')) return;
    page();
    counted.add(name);
    send(name);
  }
  function stop() {
    consent?.controller.abort();
    consent = view = campaign = undefined;
    status.textContent = '';
    counted.clear();
  }
  function choose(on) {
    stop();
    if (on && eligible()) {
      campaign = source();
      consent = {salt:crypto.randomUUID(), controller:new AbortController()};
      page();
    }
    options.hidden = true;
    change.hidden = false;
    change.textContent = consent ? 'Stop analytics' : 'Analytics off · Change';
    change.focus({preventScroll:true});
  }
  allow.onclick = () => choose(true);
  decline.onclick = () => choose(false);
  change.onclick = () => {
    if (consent) return choose(false);
    change.hidden = true;
    options.hidden = false;
    decline.focus({preventScroll:true});
  };
  // app.js has already selected the visible section when this listener runs.
  addEventListener('hashchange', page);
  addEventListener('pagehide', () => {
    stop();
    options.hidden = false;
    change.hidden = true;
  });
  window.heMilestone = milestone;
  // Alex's shortcut selects a radio before navigating from home to life.
  document.getElementById('decisions').addEventListener('change', () => {
    if (!consent) return;
    const atChoice = consent;
    function resultShown() {
      if (consent === atChoice && !document.getElementById('life').hidden &&
          !document.getElementById('result').hidden) milestone('scenario-result');
    }
    if (document.getElementById('life').hidden) addEventListener('hashchange', resultShown, {once:true});
    else resultShown();
  });
  // A late confirmation cannot cross an opt-out or a new consent period.
  window.heFeedbackAck = () => {
    const atSend = consent;
    return () => { if (atSend && atSend === consent) milestone('feedback-received'); };
  };
  for (const [id, name] of [['storyLink','story-download'],['save08','checkin-save'],['saveWeek','plan-save']])
    document.getElementById(id).addEventListener('click', () => milestone(name));
  // Only count the numbered chart that was opened. Ignore the search and imported data.
  document.getElementById('researchList').addEventListener('toggle', e => {
    if (!consent || !e.target.open) return;
    const label = e.target.querySelector(':scope > summary')?.getAttribute('aria-label') || '';
    const match = /^View scientific chart for experiment ([0-9]{1,2})$/.exec(label);
    if (match) milestone('chart-'+match[1]);
  }, true);
  panel.hidden = false;
})();
