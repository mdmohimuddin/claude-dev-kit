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
