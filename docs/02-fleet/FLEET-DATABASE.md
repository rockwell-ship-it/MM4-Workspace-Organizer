# Lynx Fleet database

The Fleet DB is the **serial-number** side: one record per Lynx system (LO####, older LM###) and everything that happened to it.
Today it is the SQLite warehouse in the `LYNX-SALES-DASHBOARD` repository (`data/warehouse/sales_dashboard.sqlite3`; archives on the `codex/data-archive-*` branches).

## What belongs here

| Record | Key | Source |
|---|---|---|
| System | `sn` | Production, sales order, install report |
| Sales order | SO number → `sn` | Zoho Inventory / Books |
| Installation report | `sn` + date | Service team, email |
| IQ / OQ report | `sn` + date | Service team, email |
| Service report and visit | `sn` + date | Zendesk ("[Dynamic Devices] …"), email |
| PM schedule | `sn` + month | D2 Lynx PM Schedule calendar (read-only) |
| Service contract | contract id → `sn` | Zoho, contracts sheet |
| Move or relocation | `sn` + date | Email |

## Existing warehouse tables

`accounts`, `installed_systems`, `sales_orders` (with `buyer_name` and `associated_account_id`), `service_contract_records`, `crm_contacts`, `system_contact_roles`, `state_regions` (state → Eastern / Western).

## What does **not** belong here

People, reporting lines, conversations and quotes before a sale. Those are CRM. The Fleet DB stores only the CRM's keys (person email, account id) to point back.

## Updating it

- The `lynx-fleet-mining` skill fills contacts, SN links, conversations and service / install dates.
- The `sales-project-tracker` skill tracks open sales orders by SN.
- `/dd-crm` writes CRM facts. When it finds a fleet fact (new SN, install date, report), it writes it to the facts file's `systems` section and lists it under "for the Fleet DB" in the log.
