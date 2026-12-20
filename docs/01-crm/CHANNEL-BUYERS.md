# Channel buyers are not customers

Some companies place orders for Lynx systems on behalf of the real customer: distributors, leasing companies and finance arms.
The CRM keeps them, linked, as a **branch** of the customer's record, never as the customer.

## How they are stored

- The channel company is an account with `type: channel` and a `channel_kind`: `distributor`, `leasing` or `finance`.
- Each customer that buys through it gets a `purchased_via` relationship: customer → channel.
- Sales orders where the buyer is a channel company still belong to the **end customer's** account (`associated_account_id` in the Fleet DB). If the end customer isn't known, the order gets a review question.
- Duplicate spellings (for example, two names for the same Thermo asset-management arm) point at one canonical account.

## How they look in the app

- The customer page shows "Buys via <channel>".
- The channel page shows a "channel · distributor" tag and "Channel buyer for <customers> — not the customer".
- Channel accounts are left out of the home page's customer list.

## Finding new ones

During each `/dd-crm` run, flag as a possible channel any company that:
- appears as the buyer or bill-to on a sales order while the ship-to or end user is another company;
- is a known distributor, reseller, leasing or financing name;
- places orders for more than one unrelated customer.

Each new channel starts as `inferred` with a question, until Seth confirms it.

The current list of channel companies and who they buy for is in the private room `06-accounts/CHANNEL-BUYERS.md`.
