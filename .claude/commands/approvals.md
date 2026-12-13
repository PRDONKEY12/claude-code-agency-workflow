---
description: Review approval queue and record the owner's decision without sending anything.
argument-hint: [approval id]
allowed-tools: Read, Bash
---

List pending rows with `python data/db.py list-approvals --status pending`. For each selected id, show title/body, needs_source, source URL and reason. Ask the owner whether to approve, reject, edit, or leave pending. Apply only the explicit decision using `set-approval-status`; approval means the owner may do it by hand and never sends anything. For edits, save the owner's exact revised text with `python data/db.py edit-approval --id ID --body "..."`; this marks the row `edited` and still does not send it. Never send or publish.
