'use strict';
// Branded summaries: one set of sections drives the screen, the saved image and the text copy.
// A section is {kicker, title, rows: [[label, value, tone]]}. Rows without a value are skipped.
const brand = (() => {
  const C = {forest: '#183C34', sage: '#8DAB98', ivory: '#F5F1E8', gold: '#C1A16D', charcoal: '#252C2A', white: '#FFFDF8', line: '#D5DDD2', muted: '#4A5F57', gain: '#E3EAE1', cost: '#EFE6D6'};
  const tagline = 'One life. A thousand possibilities.';
  const disclaimer = 'Explore, reflect and discover. Not a prediction of your future.';
  const site = 'vincebraga.github.io/the-human-equation';
  const serif = 'Georgia, "Times New Roman", serif', sans = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  const clean = sections => sections.map(s => ({...s, rows: s.rows.filter(r => r[1])})).filter(s => s.rows.length);

  function show(root, sections) {
    root.replaceChildren();
    for (const s of clean(sections)) {
      const card = document.createElement('article'), k = document.createElement('div'), h = document.createElement('h2'), list = document.createElement('dl');
      card.className = 'keepsake';
      k.className = 'eyebrow'; k.textContent = s.kicker;
      h.textContent = s.title;
      for (const [label, value, tone] of s.rows) {
        const row = document.createElement('div'), t = document.createElement('dt'), d = document.createElement('dd');
        if (tone) row.className = tone;
        t.textContent = label; d.textContent = value;
        row.append(t, d); list.append(row);
      }
      card.append(k, h, list); root.append(card);
    }
  }

  function text(heading, sections) {
    const body = clean(sections).map(s => [s.kicker.toUpperCase(), s.title, '', ...s.rows.map(r => r[0] + '\n' + r[1] + '\n')].join('\n'));
    return ['THE HUMAN EQUATION', tagline, '', heading, '', body.join('\n'), disclaimer, 'https://' + site].join('\n') + '\n';
  }

  function wrap(ctx, value, width) {
    const out = [];
    for (const paragraph of String(value).split('\n')) {
      let line = '';
      for (let word of paragraph.split(/\s+/)) {
        if (ctx.measureText(word).width > width) {
          if (line) { out.push(line); line = ''; }
          // Measure only the current line, even for a long unbroken note.
          let part = '';
          for (const ch of word) {
            if (part && ctx.measureText(part + ch).width > width) { out.push(part); part = ''; }
            part += ch;
          }
          word = part;
        }
        const next = line ? line + ' ' + word : word;
        if (ctx.measureText(next).width > width) { out.push(line); line = word; } else line = next;
      }
      out.push(line);
    }
    return out;
  }

  function mark(ctx, x, y, size) {
    ctx.save(); ctx.translate(x, y); ctx.scale(size / 44, size / 44);
    ctx.strokeStyle = ctx.fillStyle = C.gold; ctx.lineWidth = 1.45;
    ctx.beginPath(); ctx.arc(22, 22, 20, 0, 7); ctx.stroke();
    ctx.beginPath(); ctx.arc(22, 13, 4, 0, 7); ctx.fill();
    ctx.stroke(new Path2D('M2 20Q20 19 28 41M3 25Q15 24 22 42M6 33Q12 32 15 41M42 20Q30 19 22 29M41 26Q32 26 25 34M39 32Q31 33 28 40'));
    ctx.restore();
  }

  function image(heading, sections) {
    const W = 1080, M = 72, P = 48, inner = W - 2 * M - 2 * P;
    const canvas = document.createElement('canvas'), ctx = canvas.getContext('2d');
    // First pass measures, second pass draws.
    function paint(draw) {
      let y = 0;
      const rect = (x, top, w, h, fill, r = 0) => { if (!draw) return; ctx.fillStyle = fill; ctx.beginPath(); if (r && ctx.roundRect) ctx.roundRect(x, top, w, h, r); else ctx.rect(x, top, w, h); ctx.fill(); };
      const write = (value, x, width, font, height, color) => {
        ctx.font = font;
        for (const l of wrap(ctx, value, width)) { y += height; if (draw) { ctx.fillStyle = color; ctx.fillText(l, x, y - height * .27); } }
      };
      ctx.font = 'normal 76px ' + serif;
      const headHeight = 250 + wrap(ctx, heading, W - 2 * M).length * 86;
      rect(0, 0, W, headHeight, C.forest);
      if (draw) { mark(ctx, M, 60, 76); ctx.fillStyle = C.ivory; ctx.font = 'normal 40px ' + serif; ctx.fillText('The Human Equation', M + 98, 112); }
      y = 178; write(heading, M, W - 2 * M, 'normal 76px ' + serif, 86, C.ivory);
      y = headHeight + 48;
      for (const s of clean(sections)) {
        const top = y, body = start => {
          y = start + 40;
          write(s.kicker.toUpperCase(), M + P, inner, '600 24px ' + sans, 38, C.muted);
          y += 6; write(s.title, M + P, inner, 'normal 50px ' + serif, 60, C.forest); y += 18;
          for (const [label, value, tone] of s.rows) {
            const pad = tone ? 26 : 0, rowTop = y;
            const content = () => { y = rowTop + pad; write(label, M + P + pad, inner - 2 * pad, '600 25px ' + sans, 38, C.muted); write(value, M + P + pad, inner - 2 * pad, (tone ? '600' : '400') + ' 33px ' + sans, 47, C.charcoal); y += pad; };
            if (tone && draw) { draw = false; content(); const h = y - rowTop; draw = true; rect(M + P, rowTop, inner, h, C[tone], 16); }
            content(); y += 24;
          }
          y += 24;
        };
        if (draw) { draw = false; body(top); const h = y - top; draw = true; rect(M, top, W - 2 * M, h, C.line, 24); rect(M + 2, top + 2, W - 2 * M - 4, h - 4, C.white, 22); }
        body(top); y += 32;
      }
      y += 16; write(tagline, M, W - 2 * M, 'normal 40px ' + serif, 54, C.forest);
      write(disclaimer, M, W - 2 * M, '400 26px ' + sans, 40, C.muted);
      write(site, M, W - 2 * M, '400 26px ' + sans, 40, C.muted);
      return y + 56;
    }
    const height = Math.ceil(paint(false));
    if (height > 32767) throw Error('Save this long story as text');
    canvas.width = W; canvas.height = height;
    ctx.fillStyle = C.ivory; ctx.fillRect(0, 0, W, canvas.height);
    paint(true);
    // Synchronous on purpose: the download then starts inside the visitor's tap, and never waits on an idle callback.
    const png = canvas.toDataURL('image/png').split(',')[1];
    if (!png) throw Error('Image unavailable');
    return new Blob([Uint8Array.from(atob(png), c => c.charCodeAt(0))], {type: 'image/png'});
  }

  function download(blob, name) {
    const a = document.createElement('a'), url = URL.createObjectURL(blob);
    a.href = url; a.download = 'the-human-equation-' + name; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }
  const saveText = (name, heading, sections) => download(new Blob([text(heading, sections)], {type: 'text/plain;charset=utf-8'}), name + '.txt');
  function saveImage(name, heading, sections) {
    let blob;
    try { blob = image(heading, sections); } catch { return saveText(name, heading, sections); }
    download(blob, name + '.png');
  }
  return {show, saveText, saveImage, download, image, text};
})();
