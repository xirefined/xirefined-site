window.__audit = async function (routes, opts = {}) {
  const lum = c => { const m = c.match(/[\d.]+/g); if (!m) return null; const [r,g,b] = m.slice(0,3).map(v => { v/=255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4 }); return { L: .2126*r+.7152*g+.0722*b, a: m[3] === undefined ? 1 : +m[3] }; };
  const BG = lum('rgb(49,48,90)').L;
  const out = {};
  for (const r of routes) {
    location.hash = r; await new Promise(res => setTimeout(res, opts.wait || 900));
    const W = innerWidth, f = { over: [], small: [], tiny: [], low: [], broken: [], clip: [] };
    if (document.documentElement.scrollWidth > W + 1) f.over.push('page ' + document.documentElement.scrollWidth + '>' + W);
    const vis = el => { const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden') return false; const b = el.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
    const inScroller = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const s = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(s.overflowX)) return true; } return false; };
    const name = el => (el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '') + ' "' + (el.textContent || el.alt || el.getAttribute('aria-label') || '').trim().slice(0, 28) + '"');
    document.querySelectorAll('.shell *, footer *').forEach(el => {
      if (!vis(el)) return; const b = el.getBoundingClientRect();
      if ((b.right > W + 1 || b.left < -1) && !inScroller(el)) f.clip.push(name(el) + ' l=' + Math.round(b.left) + ' r=' + Math.round(b.right));
    });
    document.querySelectorAll('a, button, input, select, summary, [role=button]').forEach(el => {
      if (!vis(el) || el.closest('.wf-bar')) return; const b = el.getBoundingClientRect();
      const inline = getComputedStyle(el).display === 'inline' && el.closest('p, li, td');
      if (!inline && (b.height < (opts.min || 24) || b.width < (opts.min || 24))) f.small.push(name(el) + ' ' + Math.round(b.width) + 'x' + Math.round(b.height));
    });
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const seen = new Set();
    while (walker.nextNode()) { const t = walker.currentNode; if (!t.nodeValue.trim()) continue; const el = t.parentElement; if (seen.has(el) || !vis(el) || el.closest('.wf-bar, .note, .chip.src, .seg button.on, .steps button.on')) continue; seen.add(el);
      const s = getComputedStyle(el), fs = parseFloat(s.fontSize);
      if (fs < 12) f.tiny.push(name(el) + ' ' + fs + 'px');
      const c = lum(s.color); if (c && c.a > .9) { const cr = (Math.max(c.L, BG) + .05) / (Math.min(c.L, BG) + .05); const need = (fs >= 24 || (fs >= 18.6 && +s.fontWeight >= 700)) ? 3 : 4.5; if (cr < need) f.low.push(name(el) + ' ' + cr.toFixed(2)); } }
    document.querySelectorAll('img').forEach(i => { if (i.complete && i.naturalWidth === 0 && vis(i)) f.broken.push(i.getAttribute('src')); });
    for (const k in f) { f[k] = [...new Set(f[k])]; if (!f[k].length) delete f[k]; else if (f[k].length > (opts.n || 8)) f[k] = f[k].slice(0, opts.n || 8).concat('+' + (f[k].length - (opts.n || 8))); }
    if (Object.keys(f).length) out[r] = f;
  }
  return out;
};
window.__routes = ['home','addons', ...MODS.map(m => 'mod-' + m), 'install','setup','compare','docs','commands','trouble','help','bugs','credits','compat','news'];
