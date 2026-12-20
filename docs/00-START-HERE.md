# DD CRM — start here

One place for the people, accounts and Lynx systems in Seth Rockwell's Eastern US territory.
Every device works from the same Git repository, and every update leaves a log behind.

## The rooms

Each room is a folder with one job. Open the room that matches what you are doing.

| Room | What is in it | Open it when |
|---|---|---|
| `01-crm` | How the CRM works, its data structure, channel-buyer rules, review questions | You want to understand or change the CRM |
| `02-fleet` | The Lynx Fleet database (keyed by serial number) and how it links to the CRM | You are working on a serial number, install, IQ/OQ, service or contract |
| `03-skills` | The `/dd-crm` skill and the other skills that feed these databases | You are running or changing an automated update |
| `04-apps` | The search app (iPhone / iPad / desktop) and artifacts | You want to look something up or publish the app |
| `05-memory` | What has been worked on: date ranges, sources, who is new, open gaps (private) | You start a new session or a new `/dd-crm` run |
| `06-accounts` | One file per customer account: sites, people, org chart, Lynx units (private) | You are preparing for a call or visit |

Rooms 05 and 06 name customers and contacts, so they live only in the private repository and in the Google Drive folder, never in a public repository.

## Two databases, linked

- **CRM** (this repository): accounts, sites, people, reporting lines, conversations, quotes, questions.
- **Lynx Fleet DB** (`LYNX-SALES-DASHBOARD` warehouse): one row per Lynx serial number, with its sales orders, install / IQ / OQ / service reports and service contracts.

They stay separate. They point at each other through the serial number, the person's email and the account id. See `02-fleet/CRM-FLEET-LINKS.md`.

## Ground rules

1. Git is the source of truth. Every device pulls before work and pushes after.
2. Every fact has a source and a confidence: `verified`, `user_stated`, `inferred` or `needs_review`. An inference is never shown as fact.
3. Channel buyers (distributors, leasing and finance companies) are linked to the customers they buy for, but they are never the customer.
4. Seth manages the **Eastern** territory. Western sites are kept, but they are labelled and hidden by default.
5. Gmail, Zoho and the calendars are read-only to these tools.
6. Customer data is pushed only to a **private** repository.
