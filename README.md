# MM4 Workspace Organizer: DD CRM

Seth Rockwell's customer and Lynx-fleet map for the Eastern US: who works where, who reports to whom,
which Lynx serial numbers each person owns or uses, plus quotes and conversation history.

**GitHub is the common source** for every device. Pull before you work, push after.

## Layout
| Path | What |
|---|---|
| `crm/data/*.jsonl` | Canonical data, one record per line, sorted: `accounts`, `sites`, `people`, `relationships`, `systems`, `quotes`, `interactions` |
| `crm/facts/*.json` | Every enrichment, with source and confidence (audit trail) |
| `crm/logs/YYYY-MM-DD.md` | What changed in each run |
| `crm/tools/` | `seed_import.py` (warehouse + Gmail + Zoho seed), `apply_facts.py`, `build.py`, `crmlib.py` |
| `app/index.html` | Search app source |
| `.claude/skills/dd-crm/` | `/dd-crm`: scan recent email → facts → data → log → build → push |

Generated, not committed: `crm/build/crm.sqlite` and `app/dist/dd-crm.html`.

## Use
```bash
python3 crm/tools/build.py          # rebuild sqlite + app
open app/dist/dd-crm.html           # desktop: one self-contained file, works offline
```
On iPad/iPhone, open `dd-crm.html` from Files, or publish it as a private Claude artifact.
Type a company ("AbbVie"), a person, an SN ("LO592") or a quote number. The East/All/West selector
hides territories that are not yours.

## Confidence
`verified` = stated in the source · `user_stated` = Seth said so · `inferred` = reasoned (shown with a dashed chip) ·
`needs_review`.

## Privacy
This repository holds customer business contact data. Keep it **private**.
