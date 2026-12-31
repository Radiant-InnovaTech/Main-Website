// Small page behaviours. Every page reads completely without this file.
(function () {
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Home: pick a line of the verdict and the step it came from lights up.
  var box = document.getElementById('case');
  if (box) {
    var claims = [].slice.call(box.querySelectorAll('[data-cites]')), timers = [];
    var show = function (btn) {
      claims.forEach(function (c) { c.classList.toggle('on', c === btn); });
      box.classList.toggle('tracing', !!btn);
      box.querySelectorAll('[data-step]').forEach(function (s) { s.classList.toggle('on', !!btn && s.dataset.step === btn.dataset.cites); });
    };
    var take = function (e) { timers.forEach(clearTimeout); timers = []; show(e.currentTarget); };
    claims.forEach(function (c) { ['click', 'focus', 'pointerenter'].forEach(function (ev) { c.addEventListener(ev, take); }); });
    if (still) show(claims[0]);
    else timers = [setTimeout(function () { show(claims[0]); }, 900), setTimeout(function () { show(claims[1]); }, 3400)];
  }

  // Home: approve or reject, then try to change the log. Real SHA-256, chained like Hydra's audit log.
  var audit = document.getElementById('audit');
  if (audit && window.crypto && crypto.subtle) {
    var log = [].map.call(audit.querySelectorAll('.who'), function (w) { return w.textContent; });
    var saved = null, changed = false, state = audit.querySelector('[data-state]'), chain = audit.querySelector('[data-chain]');
    var tamper = audit.querySelector('[data-do=tamper]'), list = audit.querySelector('[data-log]');
    var sha = async function (t) {
      var d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t));
      return [].map.call(new Uint8Array(d), function (b) { return b.toString(16).padStart(2, '0'); }).join('');
    };
    var hashes = async function (rows) { var p = '', out = []; for (var i = 0; i < rows.length; i++) { p = await sha(p + rows[i]); out.push(p); } return out; };
    var draw = async function (isNew) {
      var now = changed ? ['Hydra: verdict saved, false positive, 12/100'].concat(log.slice(1)) : log;
      saved = await hashes(log); var check = await hashes(now);
      list.textContent = '';
      now.forEach(function (t, i) {
        var li = document.createElement('li'), who = document.createElement('span'), code = document.createElement('code');
        who.className = 'who'; who.textContent = t; code.textContent = saved[i].slice(0, 12);
        if (check[i] !== saved[i]) li.className = 'bad'; else if (isNew && i === now.length - 1) li.className = 'new';
        li.append(who, code); list.append(li);
      });
      chain.textContent = changed ? 'Broken from entry 1' : 'Chain intact'; chain.classList.toggle('bad', changed);
      tamper.textContent = changed ? 'Put the entry back' : 'Try changing the first entry';
    };
    audit.addEventListener('click', function (e) {
      var what = e.target.dataset && e.target.dataset.do; if (!what) return;
      if (what === 'tamper') { changed = !changed; draw(false); return; }
      var ok = what === 'approve';
      log.push(ok ? 'You: approved. Advice-only, so your team carries it out' : 'You: rejected. Nothing is done');
      state.textContent = ok ? 'Simulation: approved by you' : 'Simulation: rejected by you'; state.classList.add(ok ? 'ok' : 'no');
      audit.querySelectorAll('.ask-btns button').forEach(function (b) { b.disabled = true; });
      draw(true);
    });
  }

  // Results: the same 277 cases under each evidence setting.
  document.querySelectorAll('[data-cases]').forEach(function (c) {
    var tabs = c.querySelectorAll('[data-counts]'), dots = [].slice.call(c.querySelectorAll('.dots i'));
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        var n = t.dataset.counts.split(',').map(Number), cls = ['a', 'p', 'c', 'p'], i = 0;
        n.forEach(function (count, g) { for (var k = 0; k < count; k++) dots[i++].className = cls[g]; });
        c.querySelectorAll('[data-n]').forEach(function (b) { b.textContent = n[b.dataset.n]; });
        tabs.forEach(function (x) { x.setAttribute('aria-pressed', x === t); });
      });
    });
  });

  // Long pages: mark where you are in the contents list.
  var links = [].slice.call(document.querySelectorAll('.toc a'));
  if (links.length) {
    var secs = links.map(function (a) { return document.getElementById(a.hash.slice(1)); }), queued = false;
    var mark = function () {
      queued = false; var at = 0;
      secs.forEach(function (s, i) { if (s.getBoundingClientRect().top < innerHeight * 0.35) at = i; });
      links.forEach(function (a, i) { a.classList.toggle('on', i === at); });
    };
    addEventListener('scroll', function () { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
    mark();
  }
})();
