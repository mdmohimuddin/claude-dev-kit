# UI guide — Tabler look, Trovalist rules

Reference: github.com/tabler/tabler (MIT, @tabler/core 1.8.2, vendored in `extension/vendor/tabler/`). Docs for agents:
https://docs.tabler.io/llms.txt and any docs page + `.md` (e.g. https://docs.tabler.io/ui/components/card.md). Demo: https://preview.tabler.io

## How we use it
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
