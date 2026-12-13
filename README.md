# claude-dev-kit

A small, install-free kit for building a big project **with an AI coding agent** (Claude, Copilot, Cursor …) while spending
**fewer tokens / less usage limit** and making **fewer "done on one platform, forgotten on the others" mistakes**.

It takes the useful parts of two well-known projects and keeps them tiny:

| From | Idea kept | Here |
|---|---|---|
| [github/spec-kit](https://github.com/github/spec-kit) (MIT) | write the spec first → plan → tasks → build → check against the spec | `specs/_template/`, `tools/newspec.sh` |
| [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify) | a map of the code the agent reads *before* searching | `tools/codemap.py` (plain Python, no install, no LLM) |
| our own lessons | real-page structures, platform parity, one heavy job at a time, release checklist | `AGENTS.md`, `docs/`, `tools/redact.py` |

No code is copied from those projects; the ideas are re-written small. See `NOTICE`.

## Use it (2 minutes)

```bash
# 1. the map of your project (re-run after changes — seconds)
python3 tools/codemap.py /path/to/your/project --out /path/to/your/project/CODEMAP.md

# 2. a new feature / bug: its spec folder from the template
tools/newspec.sh 012-ebay-order-panel

# 3. a real web page your tool must read (Seller Central, Shopify admin …): save its structure, then
python3 tools/redact.py saved-page.html > page-structures/sellercentral-payments.html   # names, phones, addresses, order numbers removed
```

Then tell your agent: **"Follow AGENTS.md from claude-dev-kit."**

## What is inside

- `AGENTS.md` — the working rules the AI follows (read the map first, spec before code, every platform, real pages, test, release).
- `specs/_template/` — `spec.md`, `plan.md`, `tasks.md`, `checklist.md` (copy per feature).
- `docs/constitution.md` — the project's standing rules (what the tool must never do). Edit it for your project.
- `docs/parity.md` — the feature × platform table to keep every platform in step.
- `docs/ui.md` — the UI look (Tabler, MIT) and how pages are moved to it.
- `docs/token-saving.md` — how to ask so the agent spends less.
- `tools/codemap.py` — the code map (files, functions, message handlers / senders, shared objects, alarms, stored keys, platform parity).
- `tools/redact.py` — takes personal data out of a saved page before it goes into a public repo.
- `page-structures/` — redacted real pages, so tests are built on the real thing (not a guess).

License: MIT.
