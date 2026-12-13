---
description: Run Step 1 public research and summarize pending approvals.
argument-hint: [city] [vertical] [focus] [--max N]
allowed-tools: Read, Glob, Grep, Bash, Task
---

Load `CLAUDE.md` and all relevant `brand-brain/` files first. Initialize missing databases with `python data/db.py init`. Interpret arguments as city/vertical/focus and obey `--max` (default 5 for local-router runs; never exceed lead-finder's default 10). Delegate to the five Research agents in `.claude/agents/`: local-lead-finder, web-trend-radar, rival-teardown, search-terms, community-listener. Use Task to run independent research in parallel when supported; if Task is unavailable, run each agent sequentially and report that limitation. Agents must use only the approved safe tools and DB helper. Then summarize sourced findings, lead counts, pending approval count, and open Questions for the owner. No action is sent or published.
