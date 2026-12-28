// Keep drafts in memory. Only an explicit send contacts the inbox.
(() => {
  const panel = document.getElementById('visitorFeedback');
  if (!panel || panel.dataset.ready) return;
  const byId = id => panel.querySelector('#'+id);
  const draft = byId('feedbackText'), send = byId('feedbackSend');
  const clear = byId('feedbackClear'), status = byId('feedbackStatus');
  const error = byId('feedbackError'), backup = byId('feedbackBackup');
  const endpoint = panel.dataset.inbox || '/api/feedback';
  let pending = false, receipt = '', previous = '';
  function reset() {
    draft.removeAttribute('aria-invalid');
    error.textContent = '';
    status.textContent = '';
    backup.hidden = true;
  }
  draft.addEventListener('input', reset);
  clear.addEventListener('click', () => {
    if (pending) return;
    draft.value = previous = receipt = '';
    reset();
    draft.focus();
    status.textContent = 'Draft cleared.';
  });
  send.addEventListener('click', async () => {
    if (pending) return;
    reset();
    const message = draft.value.trim();
    if (!/[\p{L}\p{N}]/u.test(message) || /^page:\s*what i expected:\s*what could improve:$/i.test(message) || message.length > 1200) {
      draft.setAttribute('aria-invalid', 'true');
      error.textContent = 'Please write a few words about the site, up to 1,200 characters.';
      draft.focus();
      return;
    }
    const onReceived = window.heFeedbackAck?.();
    pending = true;
    draft.readOnly = clear.disabled = send.disabled = true;
    send.textContent = 'Sending…';
    status.textContent = 'Sending your feedback…';
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      if (!receipt || message !== previous) {
        receipt = crypto.randomUUID();
        previous = message;
      }
      const response = await fetch(endpoint, {
        method: 'POST', headers: {'Content-Type':'text/plain;charset=UTF-8'},
        credentials: panel.dataset.inbox ? 'omit' : 'same-origin', redirect:'error', referrerPolicy:'no-referrer',
        body: JSON.stringify({message,receipt}), signal: controller.signal
      });
      if (response.status === 429) {
        status.textContent = '';
        error.textContent = 'The inbox is busy. Your draft is here. Please try again later.';
        return;
      }
      if (!response.ok) throw new Error();
      const ack = await response.json();
      if (ack.received !== true || ack.receipt !== receipt) throw new Error();
      draft.value = previous = receipt = '';
      status.textContent = 'Feedback received. Thank you for helping shape The Human Equation.';
      status.focus();
      onReceived?.();
    } catch {
      status.textContent = '';
      error.textContent = 'We couldn’t confirm delivery. Your draft is still here. Please try again.';
      backup.hidden = false;
    } finally {
      clearTimeout(timeout);
      draft.readOnly = clear.disabled = send.disabled = pending = false;
      send.textContent = 'Send feedback';
    }
  });
  panel.dataset.ready = 'true';
  byId('feedbackDraft').hidden = false;
  backup.hidden = true;
})();
