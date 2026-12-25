// Keep explanations separate from imported observations and their JSON downloads.
(() => {
  const list = document.getElementById('researchList');
  function showNotes() {
    for (const id of [37, 52]) {
      const heading = list.querySelector('#study-title-' + id);
      if (!heading || heading.parentElement.querySelector('.scienceNote')) continue;
      const note = document.createElement('p');
      note.className = 'scienceNote';
      note.append(document.getElementById('scienceNote' + id).content.cloneNode(true));
      if (id === 37) heading.after(note);
      else heading.parentElement.insertBefore(note, heading.parentElement.querySelector('details'));
    }
  }
  // Search, file import and restore rebuild the direct children of this list.
  new MutationObserver(showNotes).observe(list, {childList: true});
  showNotes();
})();
