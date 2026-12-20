# Review questions

When the data is unclear, the CRM records a **question** instead of guessing.

## Topics

| Topic | Examples |
|---|---|
| `org` | Does X report to Y? Is it a dotted line? What is the group's name? |
| `site` | Which building is this person in? |
| `system` | Who is the contact for this SN? What is the SN of this unit? |
| `channel` | Which end customer was this distributor order for? Is this company a channel buyer? |

## Lifecycle

1. `/dd-crm` (or Claude, while working) adds a question to the facts file with `status: open`, the options it sees, and the records it is `about`.
2. The app shows open questions on the *Questions* page, with a count in the header.
3. Seth taps an option or types an answer. Answers are saved on the device.
4. *Copy answers* copies the answers as a facts file (`<date>-app-answers`). Paste it to Claude or into a `/dd-crm` run.
5. `apply_facts.py` marks the questions `answered`. The next `/dd-crm` run turns each answer into real facts (`user_stated`): a relationship, a site, an SN link.
6. When the app is published as an artifact, answers can go to the artifact's shared store instead of a download, and `/dd-crm` reads them from there.
