# Business app connectors: traps
*Part of [easy-to-miss facts](SKILL.md).*

Saved on 27 Dec 2026 from general skills AnIdeaLab had copied from other makers, just before it deleted them as things an agent already knows. **Each fact is as the skill had it, not checked**, so look at the source before anything rests on it: apps, limits and dates change. The skill it came from is in brackets.

## QuickBooks connector
- An aging call limited to the top N reports only those rows in its summary, unlabelled: the top 10 missed 30% of receivables and the only 91+ day debt. Take whole-book totals from the balance sheet. (small-business-shared)
- The P&L summary can show expenses 0 and margin 100% while the rows carry the real costs; netIncome was still right. (small-business-shared)
- The AP aging summary nets vendor credits into the buckets, so overdue can go negative or a vendor rank wrongly; use the detail report. (small-business-shared)
- Sales-by-product ignored startDate/endDate and returned year-to-date; check `period` in the payload. (small-business-shared)
- Sales-by-customer gives a parent with sub-customers both a summary row and a total row, double-counting it. (small-business-shared)
- Payroll readiness said `has_employees: false` while get_employees returned 50. (small-business-shared)
- No tool creates a bill, vendor or expense. (small-business-shared)
- An unconstrained aging report can overflow the tool output limit and return nothing usable. (small-business-report-builder)

## Other accounting and payroll connectors
- Airwallex invoices: unpaid needs `status: FINALIZED` and `payment_status: UNPAID` (voided ones still say UNPAID); date filters want `+0000`, not `Z`. (small-business-shared)
- Zoho Books has no bill object, report endpoints or bank feed; `list_invoices` with `response_option=3` returns a summed total. (small-business-business-pulse)
- MYOB holds no cash balance and reports only the current and two prior financial years. (small-business-report-builder)
- Gusto `update_payroll` replaces values rather than adding to them. `record_time` without `on_existing: update` and `shift_id` double-counts a correction. (small-business-shared)
- Gusto `list_payrolls` with no arguments misses the current unfinished period. (small-business-shared)
- The QuickBooks Payroll connector can read but not stage a run. (small-business-plan-payroll)

## Payments
- PayPal transaction search: ask for 7 days, not 30; wide windows trigger rate limits. (small-business-ticket-deflector)
- The PayPal connector has no refund tool, and refunding a disputed Stripe charge fails. (small-business-ticket-deflector)

## Mail, calendar, CRM, support
- Gmail search by label ID returned nothing for a label holding 201 threads; search by display name. (small-business-shared)
- Calendar events can show offset -04:00 with a different `timeZone` label; trust the offset. A slot-suggestion tool can call a busy day free. (small-business-shared)
- HubSpot deals' last activity is `notes_last_updated`; `hs_last_activity_date` doesn't exist. (small-business-business-pulse)
- Zoho CRM lead `Last_Activity_Time` is often null, and COQL fails without a `where`. (small-business-shared)
- Imported records can all carry the import time as their created date. Shopify bulk-imported orders do this; `processed_at` is the fallback. (small-business-reactivate)
- Zoho Desk `getTickets` rejects `include` (use `fields`); `sendReply` needs a From address from `getReplyMailAddresses`. (small-business-ticket-deflector)
- Mailchimp's connector cannot send, and its planner refuses single-campaign requests. (small-business-reactivate)

## Zapier, Canva, Claude plugins
- Zapier MCP: enabling with no action named turns on every action, including delete and raw API calls; enabling one can bring a bundle. Read back with `inspect_zapier_actions` and disable extras. (small-business-build-connector)
- A Zapier app needs a default connection set before any action runs, even with only one. (small-business-build-connector)
- Canva autofill with a bad image value (URL, job ID, empty, stale) still reports success and renders a stock placeholder; only looking at an export shows it. (small-business-canva-creator)
- Canva's `design.canva.ai` thumbnails expire within minutes; export for a lasting URL. (small-business-canva-creator)
- A Canva Doc made through the connector takes no tables, charts, images or links. (small-business-shared)
- Cowork's YAML parser breaks on a skill description containing both square brackets and pipes. (small-business-build-agent)

## Data that looks like zero
- Shopify variants with inventory tracking off make a best seller look unsold; a processor's `available: 0` can hide pending funds. (small-business-shared)

## QuickBooks and QuickBooks Payroll
- The AP aging detail call overflows unless bounded with `due_before`. (small-business-cash-flow-snapshot)
- `profile_info_required` means business name or industry is missing; `quickbooks-profile-info-update` sets it. (small-business-content-strategy, small-business-smb-onboard)
- "Active" and employment status are separate fields. One person can hold a dozen pay rates, most at zero hours. (small-business-payroll-prep)

## Gusto (connector)
- `list_time_records` has a `source` field (`native`, `third_party`, `none`); `get_time_sheet` refuses native shift ids. (small-business-payroll-prep)
- Contractor payments cover US contractors only. (small-business-month-end-prep)

## Xero, Zoho Books, MYOB
- Xero returns `has_attachments` only with `include_line_items=true`; without it every document looks receipt-less. (small-business-month-end-prep)
- Zoho Books connector: no bills, journals, bank feed or report endpoints, so P&L and statements need an export. `fiscal_year_start_month` counts from zero. (small-business-month-end-prep)

## Payments and shops
- Shopify connector scopes exclude Shopify Payments, so payout reads fail while order reads work. (small-business-cash-flow-snapshot, small-business-month-end-prep)
- Shopify inventory reads take one `productId` at a time; Square lists payments one location per call, and payouts can be missing on a live account. (small-business-smb-router)
- PayPal reconciliation: match on deposit date; the fee is `transaction_info.fee_amount.value`; refunds are T-codes T1107 or T1114; status `F` is funds held, not yet deposited. (small-business-month-end-prep)

## CRM
- HubSpot `query_crm_data` takes only `sql` (one object, no joins) and fails other input with a vague "Missing required field". (small-business-crm-autopilot)
- HubSpot can report `onboarded: false` on a portal full of data; count records instead. (small-business-crm-autopilot, small-business-lead-triage, small-business-smb-onboard)
- HubSpot contact `industry` and `numemployees` are usually empty; the linked company has them. `hs_email_open` is cumulative, so old campaigns inflate lead scores. (small-business-lead-triage)
- Salesforce: a Task or Event whose `WhoId` is a Lead can't also have a `WhatId`; `LastActivityDate` null means never touched. (small-business-crm-autopilot)

## Other connectors
- DocuSign's connector takes a document only from an account template or a URL it can fetch without credentials, never a file upload. (small-business-job-post-builder, small-business-proposal-builder)
- Zoom connector: read-only, only meetings the user hosted or attended, one month of recordings per call. (small-business-crm-autopilot, small-business-grow-pipeline, small-business-proposal-builder)
- RingEx Chat is team chat only: no call logs or caller data. (small-business-crm-autopilot, small-business-speed-to-lead)
- TikTok Ads has its own MCP connector; Google Ads had none (Zapier instead). (small-business-ad-manager)

## Gong connector
- It returns cited answers, not transcript text: `ask_account` and `ask_deal`, one question a call. A paraphrase in an answer isn't a quote; only the text it puts in quotation marks is. (sales-customer-voice, sales-call-summary)
- `ask_deal` can search 0 calls because calls are logged to the account, not the deal; asking `ask_account` with the CRM account ID finds them. An empty answer or 0 calls searched means no coverage, not that nothing was said. (sales-call-summary, sales-call-prep)
- It has no cross-account search, so a question over a whole book means one call per account. (sales-customer-voice)
- Sections of its prebuilt brief (`generate_brief`) can come back empty, so a number from one wants checking with a cited `ask_account` answer. (sales-call-prep)

## Email, drive and calendar connectors
- Email search results may show only the oldest messages of a thread; the latest reply shows only once the whole thread is opened. (sales-account-context, sales-inbox-sweep, sales-deal-signals)
- A reply draft lands in the customer's thread (Gmail and Microsoft 365) only if it's created against the message being answered, and editing that draft afterwards can drop the threading. (sales-draft-outreach, sales-call-summary, sales-inbox-sweep, sales-schedule-meeting)
- The Google Drive connector can't see shared drives, so meeting notes kept there look as if they don't exist. (sales-call-prep, sales-call-summary, sales-customer-voice, sales-setup)
- A SharePoint or OneDrive file link downloads the file; adding `?web=1` opens it in the browser. (sales-account-context)
- The Google Calendar connector has no free/busy call; its meeting-time suggestion tool does that job. On Microsoft 365 use `find_meeting_availability`, because `outlook_find_available_time` ignores working hours. (sales-schedule-meeting)
- On a read-only Microsoft 365 connection, draft tools can be listed yet refuse with "This tool is not available" (the Claude org admin has them off); granted Microsoft scopes don't prove a tool is on. Sent mail can still be read. (sales-setup)
- A Teams meeting carries a transcript link only if it was transcribed; in-room and dial-in meetings have none. (sales-setup)
