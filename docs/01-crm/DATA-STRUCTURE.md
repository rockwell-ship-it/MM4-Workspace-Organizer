# CRM data structure

Canonical data: `crm/data/<entity>.jsonl`. Derived (rebuilt, not committed): `crm/build/crm.sqlite`, `app/dist/dd-crm.html`.

| Entity | Key | Main fields |
|---|---|---|
| `accounts` | `id` (slug) | name, type, channel_kind, domains, canonical, notes, warehouse_ids |
| `sites` | `id` | account, name, address, city, state, region (Eastern / Western), owner |
| `people` | `email` | name, account, site, title, department, field, phone, role, status, sources, confidence |
| `relationships` | `from\|type\|to` | from, to, type, confidence, source, note |
| `systems` | `sn` | model, account, site, region, install_date, status, people[] (email, role, confidence) |
| `quotes` | `number` | date, account, contact, salesperson, total, status, items |
| `interactions` | `id` | date, account, people, systems, kind, summary, source (thread id) |
| `questions` | `id` | topic, question, options, about[], status (open / answered), answer |

## Account types

`customer`, `prospect`, `channel` (with `channel_kind`: distributor, leasing, finance), `vendor`, `partner`, `internal`.
`canonical` points a duplicate account at the record that wins (for example, "CSC" → "CSC Leasing").

## Relationship types

| Type | Meaning | Drawn in the app |
|---|---|---|
| `reports_to` | Person → manager | Solid org-chart line |
| `dotted_line` | Person → leader they coordinate with but don't report to | Dashed line |
| `same_team` | Peers | Grouped |
| `introduced_by` | Who made the introduction | Note |
| `works_at` | Person → site | Site card |
| `purchased_via` | Customer account → channel buyer | "Buys via …" |
| `purchaser_for` | Person who places orders for a group or person | Note |

## Confidence

| Level | Meaning |
|---|---|
| `verified` | Stated in the source (signature, sales order, report) |
| `user_stated` | Seth said it |
| `inferred` | Reasoned from context; shown with a marker |
| `needs_review` | Conflicting sources; there is a matching question |

A higher-confidence value replaces a lower one; it never goes the other way.

## Facts file format

```json
{
  "run": "2026-12-20-example-pilot",
  "summary": "What this run covered",
  "sources": ["gmail:<thread id>", "zoho:estimate D2006840", "seth"],
  "accounts": [], "sites": [], "people": [], "systems": [],
  "links": [{"email": "", "sn": "", "role": "", "confidence": "", "source": ""}],
  "relationships": [], "interactions": [], "questions": []
}
```
