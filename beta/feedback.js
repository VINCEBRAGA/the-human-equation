// Use a fixed destination. Never put feedback or other page state in a URL.
(() => {
  const panel = document.getElementById('visitorFeedback');
  const draft = panel.querySelector('#feedbackText');
  const error = panel.querySelector('#feedbackError');
  const status = panel.querySelector('#feedbackStatus');
  const next = panel.querySelector('#feedbackNext');
  const copy = panel.querySelector('#feedbackCopy');
  const select = panel.querySelector('#feedbackSelect');
  let revision = 0;

  function reset() {
    revision++;
    draft.removeAttribute('aria-invalid');
    error.textContent = '';
    status.textContent = '';
    select.hidden = true;
    next.hidden = true;
  }

  draft.addEventListener('input', reset);
  function selectText() {
    draft.focus();
    draft.select();
  }
  select.addEventListener('click', selectText);
  panel.querySelector('#feedbackClear').addEventListener('click', () => {
    draft.value = '';
    reset();
    draft.focus();
    status.textContent = 'Draft cleared. This leaves your clipboard unchanged.';
  });

  copy.addEventListener('click', async () => {
    reset();
    const text = draft.value.trim();
    if (!/[\p{L}\p{N}]/u.test(text) || /^page:\s*what i expected:\s*what could improve:$/i.test(text)) {
      draft.setAttribute('aria-invalid', 'true');
      error.textContent = 'Please write a few words about what you noticed on the site.';
      draft.focus();
      return;
    }

    const current = revision;
    copy.disabled = true;
    try {
      await navigator.clipboard.writeText(text);
      if (current !== revision) return;
      status.textContent = 'Copied. Nothing has been posted. Thank you for taking the time to write.';
    } catch {
      if (current !== revision) return;
      selectText();
      status.textContent = 'Automatic copying is unavailable. Select your feedback and choose Copy. Nothing has been posted.';
    } finally {
      copy.disabled = false;
    }
    select.hidden = false;
    next.hidden = false;
  });

  // If this script is unavailable, the public form still works on its own.
  next.hidden = true;
  panel.querySelector('#feedbackHelp').textContent =
    'Want to share it? Paste your feedback into the GitHub form and review it before you choose Submit.';
  panel.querySelector('#feedbackDraft').hidden = false;
})();
