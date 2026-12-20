# Apps and artifacts

## DD CRM search app

A single HTML file, `app/dist/dd-crm.html`, built by `crm/tools/build.py` with the data inside it. It works offline on iPhone, iPad and desktop.

- **Search:** accounts, people, sites, serial numbers, quote numbers.
- **Account page:** counts, org chart (solid lines for `reports_to`, dashed for dotted lines), one card per site with its Lynx units and people, recent conversations, quotes, "Buys via" channels.
- **Territory switch:** East (default), All, West. Western sites show as a one-line "outside this territory" note.
- **Questions:** open review questions with one-tap answers and *Export answers*.
- **Data as of / Check for updates:** shows when the data was built and the date of the last CRM run, and says when it is stale.

Because the file holds customer contact data, keep it private. Don't email it or put it in a public place.

## As an artifact (planned)

Published as a **private** Claude artifact, the same page can:
- **Check for updates** through Seth's Gmail connector (new threads from known contacts since the last run);
- **Save answers** to review questions in the artifact's shared store, where `/dd-crm` reads them;
- be **installed** as a desktop app.

It is published only after Seth confirms, and kept private to him.

## Later

- An org-chart / mind-map view per account, drawn from `reports_to`, `dotted_line` and `same_team`.
- A Fleet page per SN pulling reports and contracts from the Fleet DB.
