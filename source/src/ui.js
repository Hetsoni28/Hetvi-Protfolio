const root = document.documentElement, $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)]
// every project has its own address: #churn, #resume-screening, #smartdrive-x, #finance-advisor. #quick is the plain page.
export function ui(sound) {
  let from = null, open = null; const main = $('#ride')
  const name = () => location.hash.slice(1), panel = n => n && document.getElementById('d-' + n)
  function sync() {
    const p = panel(name()); if (p === open) return; if (open) { open.classList.remove('on'); open.inert = true }
    if (p) { if (!open) from = document.activeElement; p.inert = false; p.classList.add('on'); p.scrollTop = 0; setTimeout(() => p === open && p.querySelector('h2').focus({ preventScroll: true }), 80) } else if (from && from.focus) from.focus({ preventScroll: true })
    open = p; root.classList.toggle('open', !!p); main.inert = !!p; clearTimeout(sync.t); root.classList.remove('covered'); if (p && (innerWidth < 900 || p.id === 'd-quick')) sync.t = setTimeout(() => root.classList.add('covered'), 500)
  }
  const close = () => { history.replaceState(null, '', location.pathname + location.search); sync() }
  all('.panel').forEach(p => { p.inert = true }); all('[data-close]').forEach(b => { b.onclick = close }); $('#shade').onclick = close; addEventListener('hashchange', sync); addEventListener('keydown', e => { if (e.key === 'Escape' && open) close() }); sync()
  // the steps beside each picture
  all('.show').forEach(s => { const b = [...s.querySelectorAll('.steps button')], f = s.querySelector('.stage'); const pick = i => { f.dataset.step = i; b.forEach((x, k) => x.setAttribute('aria-pressed', k === i)); f.querySelectorAll('.frame').forEach((m, k) => { if (k === i) m.loading = 'eager'; m.classList.toggle('on', k === i) }) }; b.forEach((x, i) => { x.onclick = () => pick(i) }); pick(0) })
  const sb = $('#sound'); sb.onclick = () => { const on = sound.toggle(); sb.setAttribute('aria-pressed', on); sb.textContent = on ? 'Sound off' : 'Sound on' }
}
