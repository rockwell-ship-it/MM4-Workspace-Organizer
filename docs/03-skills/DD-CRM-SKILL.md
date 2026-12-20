---
name: dd-crm
description: Scan Seth's recent Gmail (and Zoho quotes) for customer interactions, distil new facts about people, sites, reporting lines and Lynx serial numbers into the DD CRM data files, log the update, rebuild the search app, and push to GitHub. Use for "/dd-crm", "update the CRM", "scan my recent emails into the CRM".
---

# /dd-crm: incremental CRM update

Seth Rockwell, Account Manager Eastern US at Dynamic Devices. This repo is the shared source of truth
for every device (desktop, iPad, iPhone): canonical data lives in `crm/data/*.jsonl`, changes are
applied only through facts files in `crm/facts/`, and every run is logged in `crm/logs/YYYY-MM-DD.md`.

Arguments (optional): a time window (`7d`, `since 2026-12-01`), an account (`abbvie`), or `full <account>`
for a historical back-fill. Default: since the last run date in `crm/logs/`.

## Ground rules
- Gmail, Zoho, Calendar and the Lynx Sales Dashboard warehouse are READ-ONLY. Never send, draft, label or edit.
- Every fact carries `confidence`: `verified` (stated in the source), `user_stated` (Seth told you),
  `inferred` (reasoned) or `needs_review`. Never present an inference as fact.
- Business contact details only: name, title, department/group, field of work, site, business phone, email.
  No personal, health, financial or ID data. Summaries in your own words, 1–3 sentences, no pasted bodies.
- Seth covers the **Eastern** region (state → region per the warehouse `state_regions` table). West and
  Central contacts are still recorded, tagged with their region, and hidden by the app's default "East" view.
- Dynamic Devices staff (`@dynamicdevices.com`) are never stored as customer people.

## Steps
1. `git pull --ff-only` so this device has the latest data. Read the newest file in `crm/logs/` for the last run date.
2. **Find threads.** `search_threads` with `after:<last run>` and `-from:dynamicdevices.com` plus
   `in:sent after:<last run>`; group by external domain. Skip vendors, partners and noise
   (zoho, docusign, fedex, linkedin, newsletters). Known customer domains are in `crm/data/accounts.jsonl` (`domains`).
   A domain not in the accounts file is a possible new account or prospect: add it with `type: prospect`.
3. **Read before you store.** Search previews drop dots from addresses: never store an address taken from them.
   Use `get_thread` (`PLAIN_TEXT`) for every thread you extract from. Large threads are saved to a file:
   parse them with a script run with `python3 -I`, keeping only the unquoted part of each message,
   and say how much of the file you read.
4. **Extract** per customer person: name, title, department, group/lab, site address (from signature),
   phone, role tags (decision_maker, group_lead, purchaser, primary_user, technical_contact, procurement,
   asset_management, prospect). SN mentions (`LO####`, older `LM###`) → links with role owner/user/purchaser.
   Reporting lines → relationships: `reports_to`, `dotted_line`, `same_team`, `introduced_by`, `purchaser_for`.
   Quote numbers (`D200####`) and SO numbers (`SO-#####`) → interaction `quotes` / system `salesorder`.
5. **Zoho quotes** (org 57896782, `list_estimates` with `date_start` = last run): add new quotes to the facts
   file's `quotes` via `seed_import.py --quotes` or as interactions. Sales orders live in Zoho Inventory and in the
   warehouse, not in Books.
6. **Write one facts file** `crm/facts/<date>-<scope>.json` (shape documented in `crm/tools/apply_facts.py`),
   then run `python3 crm/tools/apply_facts.py crm/facts/<file>.json`. It merges and appends to the day's log.
   Existing values are overwritten only by facts with a cited source, so manual edits survive.
7. `python3 crm/tools/build.py` to rebuild `crm/build/crm.sqlite` and `app/dist/dd-crm.html`.
8. **Privacy gate before any push:** run `gh api repos/<owner>/<repo> --jq .private`. If it is not `true`,
   do NOT commit or push `crm/data`, `crm/facts` or `crm/logs`; tell Seth the repo is public and stop at the local build.
   Spot-check 3 records against their source threads. Then commit
   (`crm: dd-crm update <date> (<n> people, <n> links)`) and push to the working branch.
   If the push is rejected, pull and merge first; JSONL is one record per line, so conflicts are per record.
9. Report briefly: new people and accounts, new SN links, new org relationships, anything `needs_review`,
   and which windows or accounts were not covered.

## Back-fill (`full <account>`)
Work newest year first. Search `from:/to:/cc:<domain>` per year (`after:`/`before:`), page with `pageToken`,
aggregate headers first to rank people by thread count, then read the top threads per person for signatures and SNs.
Record coverage in the log: account, years, threads listed vs read.
