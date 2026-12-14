# UI guide — Tabler look, Trovalist rules

## The rules every page follows (3.25) — read before touching any page
1. **One design system**: `extension/ui/trova.css` (tokens: --t-r-card 18px, --t-r-btn 11px, --t-glass, --t-btn-pri …) — the Command
   center (`home.html` + `ui/home.css`) is the reference look. Older pages get it through trova.css's “3.25 ONE design system” layer;
   new code uses the same classes, never a page-only look.
2. **Buttons**: one main action per block = `.btn.ok` (orange gradient); the rest normal `.btn` (glass) or quiet `.btn.ghost`.
   Several secondary actions → a “More ▾” menu (`details.more`, see orders), not a row of big buttons. Switches for on/off (`label.switch`).
3. **Icons**: `ui/icons.js` (Tabler Icons, MIT) — `TrovaIcon('orders')`. Never two places with the same icon for different things.
   Marketplaces = brand tiles (Amazon orange “a”, eBay four colours “e”, Shopify green “S”, Walmart blue ✱).
4. **No long “how it works” texts on a page** → a step in `ui/tour.js` (shown once, again after 30 days; ▶ in the menu replays).
5. Every list / number / state: count-up, rise-in, live progress for work > 1 s (`ui/motion.js`, the ⏳ Working card).
6. Before shipping a page: `tests/e2e/smoke-e2e.js` (no errors, nothing wider than the window) and a screenshot next to the Command center.


Reference: github.com/tabler/tabler (MIT, @tabler/core 1.8.2, vendored in `extension/vendor/tabler/`). Docs for agents:
https://docs.tabler.io/llms.txt and any docs page + `.md` (e.g. https://docs.tabler.io/ui/components/card.md). Demo: https://preview.tabler.io

## How we use it
- 3.20: the look lives in `extension/ui/trova.css` ("lit workspace" layer: glass, warm light, rise-in, press/glow), the left menu in `ui/channel-bar.js`,
  the lamp in `ui/lamp.js`, the Command center in `home.html` + `ui/home.css`. Tabler is the reference for components (not loaded on old pages —
  its Bootstrap reset would change their layout); new pages may use it.
- Extension pages are MV3: **no CDN**. Link `vendor/tabler/tabler.min.css` (+ `tabler.min.js` only where dropdown/modal/tabs/tooltip are needed).
- Move one page at a time (a spec per page), keep every element id / data-attribute the JS uses, so behaviour and e2e tests stay the same.
- Dark mode = `data-bs-theme="dark"` on `<html>`; the 🌙 toggle switches it. Primary colour = Trovalist orange.
- Page = `.page > .page-wrapper > .page-header + .page-body > .container-xl`; sections are `.card` (`.card-header` title + actions,
  `.card-body`); tables `.table.card-table.table-vcenter` inside `.table-responsive`; totals as stat cards (`.card .subheader .h1`).
- Buttons: one primary action per card (`btn btn-primary`), the rest `btn` / `btn-outline-*`, grouped in `.btn-list`. Icons: Tabler Icons
  inline SVG (`class="icon"`), not emoji, in new UI; keep the emoji where users already know a button by it.
- Status: `badge bg-*-lt` (Ordered = blue, Shipped = green, Not ordered = orange, Refunded = red); money: right-aligned, tabular-nums,
  profit green / loss red.
- Long work: Tabler `progress` + the existing ⏳ Working card; never block the page.
- Same look on every platform page (Amazon / eBay / Shopify / Walmart) — parity applies to UI too.

## Motion (the "feel") — `extension/ui/motion.css` + `ui/motion.js` + `vendor/auto-animate/`
Fast and purposeful (120–320 ms, ease-out), never decoration that slows work; everything stops for prefers-reduced-motion.
- Page load: cards fade up, staggered 40 ms. Data still loading: `.t-skel` shimmer instead of an empty box or "0".
- Buttons press (scale .97); a working button shows a spinner (`aria-busy`), the ⏳ Working card slides in.
- Lists / table rows that are added, removed, filtered or re-sorted move smoothly: `autoAnimate(tbody)` (load `vendor/auto-animate/global.js` as a module).
- Numbers that change (profit, totals, counts): `TrovaMotion.countUp(el, value)`; a cell updated by a check: `TrovaMotion.flash(td)`.
- Tabs / filters switch without a jump (keep the table height while it reloads). Progress bars glide.
