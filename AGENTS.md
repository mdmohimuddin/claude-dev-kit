# AGENTS.md — how the AI works on this project

Read this file first, every session. It is short on purpose.

## 0. Talk
- The owner writes Bangla / Banglish: answer in Bangla, plainly. Code, file names, UI labels stay in English.
- Say what is done, what is not, and what only a real account can prove. Never "fixed" without a test that would have failed before.

## 1. Spend little (usage limit)
1. **Map first.** Open `CODEMAP.md` (made by `tools/codemap.py`) before any search. Find the file / message / function there, then
   read only that part (`sed -n` a line range, `grep -n` one name). Never print whole big files. Re-run codemap after big changes.
2. **Short tool output.** Pipe through `| cut -c1-200 | head`. Run long tests in one command, print only `FAIL` lines.
3. **One edit script per change set**, not many small edits. Check syntax (`node --check`, `python -m py_compile`) at once.
4. **No re-reading** a file just written. No summaries of what the tool output already shows.
5. **Batch the user's requests** into one plan; build in phases; one release per phase.

## 2. Before code: the spec (small)
For anything more than a one-line fix: `tools/newspec.sh NNN-name`, fill `spec.md` (what, for whom, on which platforms / stores,
what "done" means, what it must never do) — 10–20 lines. Unsure about a choice that is the owner's (money, deleting, listing,
ordering, a setting's default)? Ask **one** short question with options, before building. Otherwise decide and say so.

## 3. Every platform, every store (parity)
A feature for one channel (Amazon / eBay / Shopify / Walmart; each store) is checked against `docs/parity.md`:
does the same need exist elsewhere? If yes, build it there too in the same phase, or write in the reply why not.
Codemap's "Platform parity" table shows gaps.

## 4. Real pages, not guesses
A tool that reads a website (Seller Central, Shopify admin, AliExpress, eBay) is built and tested against the **real page
structure**: ask the owner for it (the extension's "⬇ Page structure" button), redact it (`tools/redact.py`), keep it in
`page-structures/`, and make the test page from it. Pages draw tables with custom components (kat-table, shadow DOM) and
cells without spaces between them — never assume a plain `<table>`.

## 4b. UI
New or changed pages follow `docs/ui.md` (Tabler components, one page at a time, keep ids the JS uses, same look on every platform).

## 5. Safety (never)
See `docs/constitution.md`. In short: never press a final Submit / List / Pay / Confirm on someone's account; never put
secrets in pages, zips or the repo; never invent data; never delete the owner's data without the bin (7 days); no CAPTCHA bypass.

## 6. Work that runs by itself
- One heavy job at a time (search, AI writing, filling, big checks): queue, show "waiting — 2nd in line".
- Every button whose work takes > 1 s shows live progress (what, how many of how many, %), and can be stopped.
- Long checks save as they go (stopping keeps what was done) and leave a report ("what changed: before → after").

## 7. Test, then release
- Unit tests for pure logic; e2e against mocks made from real page structures.
- A flaky test is fixed or explained, never ignored.
- Release: bump every version place, prepend the changelog, build the zip without secrets (`*.pem *.env *.db`), send it.
- Reply: what changed (by the owner's words), how to check it on the real account, what is still unproven.

## 8. Done means
`specs/NNN/checklist.md` all ticked: spec met · every platform considered · real page used · tests pass · progress shown ·
nothing unsafe · changelog · owner told how to verify.
