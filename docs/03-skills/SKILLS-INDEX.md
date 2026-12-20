# Skills that feed the CRM and the Fleet DB

| Skill | Writes to | Does |
|---|---|---|
| `/dd-crm` | CRM (`crm/data`) | Scans recent Gmail and Zoho quotes, writes a facts file, applies it, logs, rebuilds, pushes (private repository only). Full text: `DD-CRM-SKILL.md`. |
| `lynx-fleet-mining` | Fleet DB | Mines Gmail, Zoho and calendars for contacts, SN links, service and install dates. |
| `sales-project-tracker` | Tracker sheet, Drive, calendar | Sales-order projects by SN. |
| `weekly-open-orders-report` | Google Sheet | Weekly open sales orders. |
| `sales-orders-unified` | Report | Finds sales orders in Gmail, enriches from Zoho. |

**No duplicated collection.** Each skill reads what the others already stored before it searches email again, and each run starts from the date in the last log (`05-memory/CRM-MEMORY.md`).
