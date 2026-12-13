# Local databases

`contacts.db`, `ideas.db` and `posts.db` are local SQLite files created from `schema.sql`; they are git-ignored. The `approvals` queue lives in `posts.db`.

Initialize with `python data/db.py init` (or `python data/init_db.py`). Agents must use this CLI, not raw SQL. All new leads default to consent `N`, DNC `unknown`, outreach disallowed. No lead rows are preloaded.

Any existing CRM stays separate; this project does not import or write to one.
