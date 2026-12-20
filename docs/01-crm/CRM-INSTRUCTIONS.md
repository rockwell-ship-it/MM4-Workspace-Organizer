# CRM — how it works

## Daily use

1. **Look something up:** open the app (`04-apps`). Type an account, person, site, serial number or quote number.
2. **Add what's new:** run `/dd-crm` in Claude Code. It reads email since the last run, writes a facts file, applies it, rebuilds and pushes.
3. **Answer questions:** the app's *Questions* page lists ambiguities (who reports to whom, which SN, who the real customer is). Tap an answer, then *Export answers*. The next `/dd-crm` run applies the exported file.
4. **Tell Claude directly:** "Jane Doe is in Building 2" becomes a `user_stated` fact in the next facts file.

## Update cycle

```
git pull
   → /dd-crm reads Gmail + Zoho since the last log date (read-only)
   → crm/facts/<date>-<topic>.json      (what was learned, with source + confidence)
   → python3 crm/tools/apply_facts.py crm/facts/<file>.json
   → crm/data/*.jsonl                   (the database; one record per line)
   → crm/logs/<date>.md                 (what changed)
   → python3 crm/tools/build.py         (rebuilds crm/build/crm.sqlite and app/dist/dd-crm.html)
git commit + push                       (only when the repository is private)
```

## Commands

| Task | Command |
|---|---|
| First import from the warehouse, Gmail and Zoho quotes | `python3 crm/tools/seed_import.py --warehouse … --gmail … --quotes …` |
| Apply a facts file | `python3 crm/tools/apply_facts.py crm/facts/<file>.json` |
| Rebuild the SQLite copy and the app | `python3 crm/tools/build.py` |

## Conflicts between devices

JSONL files hold one record per line, sorted by id, with sorted keys. Two devices that change different records merge cleanly. If the same record conflicts, keep both lines' fields and re-run `apply_facts.py`; facts files are the audit trail and can be replayed.

## Rules for new facts

- Read the full email thread before storing anything from it. Search previews drop the dots from addresses.
- Summarise conversations in 1 to 3 sentences of your own words; do not paste email text.
- Business contact details only: name, title, department, field, phone, site, reporting line.
- A person is tied to a serial number only when a thread about that serial includes them (`verified`) or context strongly suggests it (`inferred`).
