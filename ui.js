/* Shared UI behaviour for index.html and cad.html: brand header, floating dock, gliding segmented controls,
   slider fill, and a soft cross-fade when the model changes. It only moves and decorates existing controls,
   so each page's own logic keeps working unchanged. */
(function () {
  const $ = id => document.getElementById(id), panel = document.querySelector('.panel');
  if (!panel) return;

  // preloader: stay long enough to be seen, then hand over to the page's entrance
  const pre = $('preloader'); let handed = false;
  function ready() {
    if (handed) return; handed = true;
    setTimeout(() => { document.documentElement.classList.add('ready'); if (pre) setTimeout(() => pre.remove(), 800); }, Math.max(0, 1500 - performance.now()));
  }
  if (window.__mobiReady) ready(); else { addEventListener('mobi-ready', ready, { once: true }); setTimeout(ready, 9000); }

  // floating dock: the main action and the position slider sit by the model, not in the side panel
  const play = $('play'), loop = $('loop'), pos = $('pos'), posTxt = $('posTxt');
  if (play && loop && pos && posTxt) {
    const oldLabel = posTxt.closest('.label'), oldRow = play.parentElement, group = pos.closest('.group') || pos.parentElement;
    const dock = document.createElement('div'); dock.className = 'dock';
    const track = document.createElement('div'); track.className = 'track';
    const top = document.createElement('div'); top.className = 'top'; top.innerHTML = '<span>Position</span>';
    const b = document.createElement('b'); b.appendChild(posTxt); top.appendChild(b);
    track.appendChild(top); track.appendChild(pos);
    dock.appendChild(play); dock.appendChild(track); dock.appendChild(loop);
    document.body.appendChild(dock);
    if (oldLabel) oldLabel.remove(); if (oldRow && !oldRow.children.length) oldRow.remove();
    const rest = group && group.querySelector('.checks'); if (rest) rest.style.marginTop = '0';
  }

  // staggered entrance
  [...panel.children].forEach((el, i) => el.style.setProperty('--i', i));

  // segmented controls: an indicator that glides to the chosen option
  const segs = [...document.querySelectorAll('.seg')];
  function place(seg) {
    const on = seg.querySelector('.on'), ind = seg.querySelector('.ind'); if (!ind) return;
    if (!on || !on.offsetWidth) { ind.style.width = '0'; return; }
    ind.style.width = on.offsetWidth + 'px'; ind.style.transform = 'translateX(' + on.offsetLeft + 'px)';
  }
  for (const seg of segs) {
    const ind = document.createElement('span'); ind.className = 'ind'; seg.insertBefore(ind, seg.firstChild);
    new MutationObserver(() => place(seg)).observe(seg, { attributes: true, subtree: true, attributeFilter: ['class', 'style'] });
    if (window.ResizeObserver) new ResizeObserver(() => place(seg)).observe(seg);
    place(seg); requestAnimationFrame(() => { place(seg); seg.classList.add('ready'); });
  }
  const placeAll = () => segs.forEach(place);
  addEventListener('resize', placeAll); if (document.fonts && document.fonts.ready) document.fonts.ready.then(placeAll);
  new MutationObserver(placeAll).observe(panel, { attributes: true, subtree: true, attributeFilter: ['style', 'open'] });

  // sliders: fill the track up to the thumb
  const fill = r => r.style.setProperty('--p', ((r.value - r.min) / (r.max - r.min) * 100) + '%');
  for (const r of document.querySelectorAll('input[type=range]')) {
    fill(r); r.addEventListener('input', () => fill(r));
    const d = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
    Object.defineProperty(r, 'value', { get() { return d.get.call(this); }, set(v) { d.set.call(this, v); fill(this); } });   // the page also moves the slider itself during the animation
  }

  // soft cross-fade of the 3D view when the design or tier changes
  const stage = $('stage');
  for (const id of ['design', 'tier']) { const el = $(id); if (el && stage) el.addEventListener('click', e => { if (!e.target.closest('button')) return; stage.classList.add('swap'); setTimeout(() => stage.classList.remove('swap'), 140); }); }

  // swatches remember which colour is on
  const paint = $('paint'); if (paint) paint.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; for (const x of paint.children) x.classList.toggle('on', x === b); });

  // key hints as keycaps
  const hint = document.querySelector('.hint');
  if (hint) hint.innerHTML = '<span>Drag to rotate</span><span>Scroll to zoom</span><span><kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> move</span><span><kbd>E</kbd><kbd>Q</kbd> up, down</span>';
})();
