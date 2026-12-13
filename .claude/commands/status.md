---
description: Show counts from the local databases.
argument-hint: [optional]
allowed-tools: Read, Bash
---

Run `python data/db.py stats` and summarize counts in contacts.db, ideas.db and posts.db, including pending approvals and do-not-contact leads. If a DB is missing, say so and offer `python data/db.py init`; do not invent counts.
