# Contributing

Thanks for your interest. Issues and pull requests are welcome.

## Ground rules

1. **Keep the safety model intact.** Agents must stay drafts-only: no sending, posting, publishing, form submission or calling. Do not add sending integrations or loosen the deny list in `.claude/settings.json` without discussion.
2. **No private data.** Never commit databases (`*.db`), research outputs, real leads, business names, prices, email addresses, phone numbers or credentials. Use obvious placeholders such as "Example Cafe" and "Example City".
3. **No invented facts.** Templates should keep their `TODO(owner)` markers rather than ship example claims.
4. **Standard library only.** The Python helpers and tests use only the Python standard library.

## Development

```bash
python data/init_db.py
python -m unittest discover tests
python scripts/lint.py
```

Please make sure both checks pass before opening a pull request, and describe what changed and why.

## Reporting problems

Open an issue with the command you ran, what you expected and what happened. Remove any personal or lead data from logs first.
