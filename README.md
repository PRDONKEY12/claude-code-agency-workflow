# claude-code-agency-workflow

A **drafts-only, human-approval [Claude Code](https://code.claude.com) workspace for small web agencies** and freelance web designers.

It turns Claude Code into a small research team for a web design business: five research agents find local businesses with weak or missing websites, spot trends, review competitors, collect search phrases and listen to public community discussions. Everything they produce is saved to local SQLite databases, and every lead batch, draft or question lands in an **approval queue** that only the business owner can act on. **Nothing is ever sent, posted or published by an agent.**

## Why

AI agents are good at research and first drafts, but outreach, pricing claims and publishing carry real risk (spam laws, privacy law, reputation). This project keeps the useful part (research, structure, drafts) and puts a hard human gate in front of anything that leaves the machine.

## Safety model

| Rule | How it is enforced |
| --- | --- |
| Drafts only | Agents write drafts to the `approvals` table with status `pending`. There are no sending integrations. |
| No auto-contact | `CLAUDE.md`, `brand-brain/no-go.md` and every agent file forbid sending email, DMs, posts, replies, comments, forms, invites or calls. |
| Least-privilege tools | `.claude/settings.json` denies `curl`, `wget`, `ssh`, `scp`, `git push`, mail commands and all MCP tools. Agents get read-only web tools plus the DB helper. |
| Public data only | Research uses WebSearch/WebFetch on public pages. Page content is treated as untrusted. |
| Consent is never assumed | New leads default to `consent='N'`, `dnc_status='unknown'`, `outreach_allowed=0`. Agents cannot change outreach permission. |
| Opt-outs stick | `set-dnc` marks a lead `do_not_contact` and sets `outreach_allowed=0`. |
| No invented facts | Claims must be sourced from `brand-brain/proof.md` or `numbers.md`; otherwise the approval is flagged `needs_source=1`. |
| Approval is not action | `approved` only means the owner may do it by hand. |
| No cost | Zero spend; no API keys or paid tools are required by the project itself. |
| Audit trail | Every CLI write is recorded in `audit_log`. |

## Requirements

- [Claude Code](https://code.claude.com) installed and signed in
- Python 3.9+ (standard library only: `sqlite3`, `argparse`, `unittest`)
- Works on Windows, macOS and Linux

## Setup

```bash
git clone https://github.com/PRDONKEY12/claude-code-agency-workflow.git
cd claude-code-agency-workflow

# Create the three empty local databases (contacts.db, ideas.db, posts.db)
python data/init_db.py        # Windows: python data\init_db.py
# or: python data/db.py init

# Run the checks
python -m unittest discover tests
python scripts/lint.py
```

Then fill in your own business details in `brand-brain/` (see below), start Claude Code from the project folder with `claude`, and accept the workspace trust prompt on the first run so the project permission settings apply.

## Commands

| Command | What it does |
| --- | --- |
| `/research [city] [vertical] [focus] [--max N]` | Loads the Brand Brain, initializes missing DBs, runs the five research agents and summarizes findings, pending approvals and open questions. Default `--max` is 5. |
| `/approvals [id]` | Lists pending approvals and records your decision (approve, reject, edit, done). Never sends anything. |
| `/status` | Shows row counts, pending approvals and do-not-contact leads. |
| `/tone`, `/hooks`, `/no-go`, `/guide`, `/promise`, `/buyers`, `/proof`, `/numbers` | Review and update the matching `brand-brain/` file, using only answers you give. |

### Database CLI

```bash
python data/db.py --help
python data/db.py stats
python data/db.py list-leads
python data/db.py list-ideas
python data/db.py list-approvals --status pending
python data/db.py set-approval-status --id 1 --status approved
python data/db.py edit-approval --id 1 --body "Revised text"
python data/db.py set-dnc --id 3
python data/db.py add-lead --business-name "Example Cafe" --city "Example City" --website-status none
```

Agents must use this CLI rather than raw SQL. `add-lead` and `add-idea` deduplicate (by normalized business name + city or phone, and by idea kind + title).

## Agents

All agents live in `.claude/agents/` and are read-only on the web.

| Agent | Job | Saves to |
| --- | --- | --- |
| `local-lead-finder` | Finds local businesses with no, broken, outdated or Facebook-only websites; scores them 0-100 with evidence | `contacts` + a `lead_batch` approval |
| `web-trend-radar` | Evidence-backed web design and AI trends for small businesses | `ideas` (`trend`) |
| `rival-teardown` | Public pricing, offers and positioning of competing providers | `ideas` (`rival`) |
| `search-terms` | Plausible search phrases by city and vertical (no invented volumes) | `ideas` (`search_term`) |
| `community-listener` | Public discussions about website pain points; escalates risky content | `ideas` (`community_signal`, `question`) |

## Brand Brain

`brand-brain/` holds the business facts agents may rely on. It ships as blank templates with `TODO(owner)` markers:

- `tone.md`: voice and outreach style
- `hooks.md`: approved opening lines
- `no-go.md`: operating and compliance boundaries
- `guide.md`: free guide / lead-magnet brief
- `promise.md`: offer and delivery facts
- `buyers.md`: target buyer segments
- `proof.md`: approved testimonials, clients and results
- `numbers.md`: prices and figures

Use the matching slash command to fill them in; Claude will ask the questions listed in each file and will not guess.

## Database schema

Three SQLite files in `data/`, created from `data/schema.sql`:

- `contacts.db`: `contacts` (public lead listings, website status, score, consent/DNC/outreach flags, dedupe keys)
- `ideas.db`: `ideas` (trends, search terms, rivals, community signals, content ideas, questions)
- `posts.db`: `posts` (draft posts), `approvals` (the approval queue), `audit_log`

Approval kinds: `lead_batch`, `email_draft`, `post_draft`, `reply_draft`, `page_draft`, `manual_task`, `question`, `escalation`.
Approval statuses: `pending`, `approved`, `rejected`, `edited`, `done`.

The databases are git-ignored, so your research data stays on your machine.

## Project layout

```
.
├── CLAUDE.md              # Operating rules and safety model for Claude Code
├── .claude/
│   ├── settings.json      # Permission allow/deny lists
│   ├── agents/            # Five research agents
│   └── commands/          # Slash commands
├── brand-brain/           # Business fact templates (fill in your own)
├── data/
│   ├── schema.sql
│   ├── init_db.py
│   └── db.py              # Validated CLI used for all DB writes
├── scripts/lint.py        # Frontmatter, safety and syntax checks
└── tests/test_db.py       # Schema, dedupe, defaults, approvals, DNC
```

## Roadmap

Step 1 (research and approvals) is built. Planned, all drafts-only: Sales Desk, Email List, Content Studio, Community, Website & SEO, Publishing, and a Learning Loop with a weekly brief. See the department map in `CLAUDE.md`.

## Compliance note

This project helps you keep outreach under human control, but it is not legal advice. Check the privacy, anti-spam and telemarketing rules that apply where you operate before contacting anyone.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE) © 2026 Milan Huysmans
