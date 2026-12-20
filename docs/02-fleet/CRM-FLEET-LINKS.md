# How the CRM and the Fleet DB link

```
        CRM (people & accounts)                     Fleet DB (serial numbers)
  ┌──────────────────────────────┐            ┌──────────────────────────────┐
  │ accounts.id ─────────────────┼── account ─┼→ installed_systems.account   │
  │ accounts.warehouse_ids ──────┼────────────┼→ accounts.id                 │
  │ people.email ────────────────┼── contact ─┼→ system_contact_roles.email  │
  │ systems.sn  (mirror) ────────┼──── sn ────┼→ installed_systems.sn        │
  │ relationships purchased_via ─┼── buyer ───┼→ sales_orders.buyer_name     │
  └──────────────────────────────┘            └──────────────────────────────┘
```

| From | To | Join |
|---|---|---|
| CRM account | Fleet account | `accounts.warehouse_ids` |
| CRM person | Fleet contact role | lowercase email |
| CRM system mirror | Fleet system | `sn` |
| Fleet sales order | CRM channel account | `buyer_name` → channel account; `associated_account_id` → end customer |

## Rules

- The Fleet DB is the authority for serial-number facts: model, ship and install dates, contracts, reports.
- The CRM is the authority for people facts: who someone is, where they sit, whom they report to.
- The CRM's `systems` file is a **mirror** for the app: each SN's model, site and people. When the two disagree, the CRM raises a question rather than overwriting either side.
- A system the CRM learns about before the Fleet DB does (for example a new unit seen in email) is added to the CRM with `source` and listed in the log for the Fleet DB.
