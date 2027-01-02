// Made by MASH App and Website Builder. Works without this file too: links, menus, questions and server forms stay usable.
(() => {
  const C = JSON.parse(document.getElementById('kit').textContent), T = C.words, doc = document, root = doc.documentElement;
  const $ = (s, el = doc) => [...el.querySelectorAll(s)], on = (ev, f) => doc.addEventListener(ev, f);
  const keep = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };
  root.classList.add('js');

  // light and dark
  const dark = matchMedia('(prefers-color-scheme: dark)');
  const theme = t => { root.dataset.theme = t || (dark.matches ? 'dark' : 'light'); $('[data-theme-btn]').forEach(b => b.setAttribute('aria-pressed', root.dataset.theme === 'dark')); };
  theme(keep.get('theme'));
  dark.addEventListener('change', () => theme(keep.get('theme')));
  addEventListener('message', e => { if (e.source === parent && e.data && e.data.mashTheme) theme(e.data.mashTheme); if (e.source === parent && e.data && e.data.mashGo) show(e.data.mashGo); });

  // screens in one file
  const screens = $('[data-screen]'), path = [];
  const find = k => screens.find(s => s.dataset.screen === k);
  const tell = k => { if (parent !== window) parent.postMessage({ mashAt: k }, '*'); };
  function show(key, move = 'push') {
    const to = find(key); if (!to) return;
    const last = path[path.length - 1], tab = to.hasAttribute('data-tab');
    if (move === 'back') path.pop(); else if (key !== last) { if (tab || to.hasAttribute('data-start')) path.length = 0; path.push(key); }
    screens.forEach(s => { s.hidden = s !== to; s.classList.remove('go-in', 'go-up'); });
    if (C.part === 'app' && move !== 'back' && key !== last && last && !tab) to.classList.add(to.dataset.kind === 'modal' ? 'go-up' : 'go-in');
    $('.top').forEach(t => t.classList.remove('open'));
    $('.top [data-to]').forEach(a => a.dataset.to === key ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    doc.title = to.dataset.title;
    if (move !== 'first') { const h = to.querySelector('h1,h2'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); h.style.outline = 'none'; } if (C.part === 'site') scrollTo(0, 0); }
    if (C.part === 'app' && !C.review) { if (move === 'push' && key !== last) history.pushState({ key }, '', '#' + key); if (move === 'first') history.replaceState({ key }, '', '#' + key); }
    tell(key);
  }
  const back = () => { if (path.length > 1) { if (!C.review && C.part === 'app') return history.back(); show(path[path.length - 2], 'back'); path.length || path.push(C.start); } else show(C.start); };
  if (screens.length) {
    addEventListener('popstate', e => { const k = (e.state && e.state.key) || C.start; path.length > 1 && path[path.length - 2] === k ? show(k, 'back') : show(k, 'pop'); });
    const first = location.hash.slice(1); show(!C.review && find(first) ? first : C.start, 'first');
  }

  on('click', e => {
    const go = e.target.closest('[data-to]');
    if (go && screens.length) { e.preventDefault(); return go.dataset.to === 'back' ? back() : show(go.dataset.to); }
    if (go && go.dataset.to === 'back') { e.preventDefault(); return history.back(); }
    const b = e.target.closest('button'); if (!b) return;
    if (b.matches('[data-theme-btn]')) { const t = root.dataset.theme === 'dark' ? 'light' : 'dark'; keep.set('theme', t); theme(t); }
    if (b.matches('.burger')) { const open = b.closest('.top').classList.toggle('open'); b.setAttribute('aria-expanded', open); }
    if (b.matches('[data-peek]')) { const i = b.parentElement.querySelector('input'), see = i.type === 'password'; i.type = see ? 'text' : 'password'; b.setAttribute('aria-pressed', see); }
    if (b.matches('[data-step]')) {
      const row = b.closest('[data-price]'), q = row.querySelector('output'), n = Math.max(0, +q.textContent + +b.dataset.step);
      q.textContent = n; sum(row.closest('.cart'));
    }
  });
  on('keydown', e => { if (e.key === 'Escape') $('.top.open').forEach(t => { t.classList.remove('open'); t.querySelector('.burger').focus(); }); });

  // search in lists
  on('input', e => {
    if (!e.target.matches('[data-find]')) return;
    const box = e.target.closest('.b'), q = e.target.value.trim().toLowerCase(); let n = 0;
    $('[data-words]', box).forEach(r => { r.hidden = !r.dataset.words.includes(q); n += !r.hidden; });
    box.querySelector('[data-none]').hidden = n > 0; box.querySelector('[data-count]').textContent = q ? T.found.replace('%d', n) : '';
  });

  // baskets
  const cash = (n, cur) => cur + n.toFixed(2);
  function sum(c) {
    const rows = $('[data-price]', c), cents = rows.reduce((s, r) => s + Math.round(r.dataset.price * 100) * +r.querySelector('output').textContent, 0);
    c.querySelector('[data-total]').textContent = cash(cents / 100, c.dataset.cur);
    $('.btn', c).forEach(b => { b.toggleAttribute('data-off', !cents); b.setAttribute('aria-disabled', !cents); });
  }
  $('.cart').forEach(sum);

  // forms
  const wrong = f => {
    const v = f.type === 'checkbox' ? f.checked : f.value.trim();
    if (f.required && !v) return f.type === 'checkbox' ? T.tick : T.need;
    if (v && f.type === 'email' && !/^\S+@\S+\.\S+$/.test(v)) return T.email;
    if (v && f.autocomplete === 'new-password' && v.length < 10) return T.short;
    return '';
  };
  const mark = f => {
    const say = wrong(f), box = f.closest('.fld'), id = f.id + '-e'; let p = doc.getElementById(id);
    if (!say) { f.removeAttribute('aria-invalid'); if (p) p.remove(); return true; }
    if (!p) { p = doc.createElement('p'); p.id = id; p.className = 'err'; box.append(p); }
    p.textContent = say; f.setAttribute('aria-invalid', 'true'); f.setAttribute('aria-describedby', id); return false;
  };
  on('focusout', e => { const f = e.target; if (f.matches('.form [name]') && (f.value || f.getAttribute('aria-invalid'))) mark(f); });
  const note = (form, text, kind = '') => { let n = form.querySelector('.note'); if (!n) { n = doc.createElement('p'); n.setAttribute('role', 'status'); form.append(n); } n.className = 'note ' + kind; n.textContent = text; };
  on('submit', async e => {
    const form = e.target;
    if (form.matches('[data-chat]')) {
      e.preventDefault(); const i = form.querySelector('input'), t = i.value.trim(); if (!t) return;
      const li = doc.createElement('li'); li.className = 'me'; li.textContent = t; form.closest('.chat').querySelector('ul').append(li); i.value = ''; li.scrollIntoView({ block: 'nearest' }); return;
    }
    if (form.matches('[data-slots]')) {
      if (!form.elements.time.value || !form.elements.day.value) { e.preventDefault(); return note(form, T.choose, 'bad'); }
      const n = form.querySelector('.note'); if (n) n.remove();
      e.preventDefault(); if (form.dataset.go) screens.length ? show(form.dataset.go) : location.assign(form.dataset.go + '.html'); return;
    }
    if (!form.matches('.form')) return;
    e.preventDefault();
    const fields = $('[name]:not(.trap)', form).filter(f => !f.closest('.trap')), ok = fields.map(mark);
    if (ok.includes(false)) return fields[ok.indexOf(false)].focus();
    const url = form.getAttribute('action');
    if (!url) { note(form, form.dataset.login ? T.nologin : T.noform, 'warn'); if (form.dataset.go && C.review) setTimeout(() => show(form.dataset.go), 900); return; }
    const btn = form.querySelector('[type=submit]'), label = btn.textContent; btn.disabled = true; btn.textContent = T.wait;
    try {
      const body = Object.fromEntries(new FormData(form));
      const r = await fetch(url, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) });
      if (!r.ok) throw r.status;
      if (form.dataset.login && form.dataset.login !== 'forgot') return screens.length ? show(form.dataset.go) : location.assign(form.dataset.go + '.html');
      form.reset(); note(form, form.dataset.done);
    } catch (x) { note(form, form.dataset.login === 'login' && (x === 401 || x === 403) ? T.nopass : T.fail, 'bad'); }
    finally { btn.disabled = false; btn.textContent = label; }
  });
  on('click', e => { if (e.target.closest('[data-off]')) { e.preventDefault(); e.stopPropagation(); } });
  if (C.sw && 'serviceWorker' in navigator) navigator.serviceWorker.register('sw.js');
})();
