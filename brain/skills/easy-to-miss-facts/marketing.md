# Marketing: facts that are easy to miss
*Part of [easy-to-miss facts](SKILL.md).*

Saved on 27 Dec 2026 from general skills AnIdeaLab had copied from other makers, just before it deleted them as things an agent already knows. **Each fact is as the skill had it, not checked**, so look at the source before anything rests on it: apps, limits and dates change. The skill it came from is in brackets.

## SEO
- A Search Console logging error misreported impressions (and so CTR and average position) from 13 May 2025 to 27 April 2026; clicks were unaffected, so those figures can't be compared across 27 April 2026. (marketingskills-seo-audit)
- web_fetch and curl can report "no schema" falsely: CMS SEO plugins often inject JSON-LD with JavaScript, and web_fetch strips script tags. A rendered page or Google's Rich Results Test shows it. (marketingskills-seo-audit)
- Favorites replaced the "Preferred Sources" branding in December 2026; eligible news and blog sites can offer an "Add to favorites" button. It personalises results for readers who pick the site, not general ranking. (marketingskills-seo-audit)
- Google discontinued the Business Profile Q&A API on 3 November 2025. (marketingskills-seo-audit)
- Next.js `alternates.languages` doesn't add the sitemap's self-referencing hreflang entry; the page's own language has to be listed in it. (marketingskills-seo-audit)
- With full hreflang alternates, a sitemap hits the 50 MB limit long before 50,000 URLs: plan on 2,000-5,000 URLs a file. (marketingskills-seo-audit)
- A Foundation Inc. study of B2B SaaS sites (March 2026, one vendor) found statistics roundups earned 4.25x their page share of backlinks, against 0.80x for original research. (marketingskills-content-strategy)

## App stores and mobile subscriptions
- Apple's Help page says the keyword field takes 100 bytes, but App Store Connect counts characters: 100 Korean characters saved and 102 were rejected (observed December 2026). (marketingskills-aso)
- Apple has indexed screenshot captions since June 2025, and custom product pages (up to 70) have appeared in organic search since July 2025. (marketingskills-aso)
- Google Play cuts visibility above a 1.09% user-perceived crash rate or 0.47% ANR rate (8% on any one device model), on a 28-day average. (marketingskills-aso)
- RevenueCat's State of Subscription Apps 2026: hard paywalls converted about five times as many users to paid in 35 days as freemium, with about the same one-year retention of yearly subscribers (27% v 28%); trials of 17+ days converted better than 4 days or less. (marketingskills-paywalls)
- Google Play fees from 30 June 2026 in the US, UK and EEA (other markets later): a 10% service fee on subscriptions plus 5% for Play billing; the 10% still applies with another biller or a web link. (marketingskills-paywalls)

## Video and demo recording
- For code-rendered video, frame workers start mid-timeline, so frames can't depend on the clock, unseeded randomness or earlier frames; `visibility:hidden` leaks visible children, `display:none` doesn't. (marketingskills-video)
- Music models ignore the requested length (cut on the detected beat grid), and video-judging models report glitches that aren't there (check against frames). (marketingskills-video)
- YouTube's API keeps uploads from unaudited projects private; upload through Studio. (marketingskills-video)
- Playwright recordings have no visible cursor, so one has to be injected; `bypassCSP: true` stops a strict CSP blocking the overlay. Secure cookies don't stick over plain HTTP on a LAN IP or custom dev host. (marketingskills-video)
- An agent shell may export production `DB_HOST` or password variables, so a demo's seed or reset child process can hit production unless given an explicit environment. (marketingskills-video)

## Other
- Strapi v5 fetches drafts with `status=draft`; v4's `publicationState` is gone. (marketingskills-content-strategy)

## Making video and image ads
- Image-to-video models tend to add photoreal hands on pressing or handling motions. A "no hands" negative prompt makes it worse; never mention hands, say the composition stays as is, and check the last 2 seconds for drift. (marketingskills-ad-creative)
- Worst-case TikTok plus Reels safe zone on 1080×1920: keep text in a centred 720×1200 band, y=220 to 1420. Drifts with app updates. (marketingskills-ad-creative)
- Playwright records scaled-down video unless `recordVideo.size` is set as well as the viewport. ffmpeg `amix` divides volume by input count unless `normalize=0`. (marketingskills-ad-creative)
- Shutdowns as the skill reports them: Veo 3.1 preview models in the Gemini API, 22 Oct 2026; OpenAI `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts`, 6 Jan 2027; DALL-E 2 and 3, May 2026. (marketingskills-ad-creative)

## Tests, analytics, platforms
- GA4's default channel grouping puts `utm_medium` values like newsletter, creator, podcast and community in Unassigned; they need a custom channel group. (marketingskills-analytics)
- A new ad-platform default can change who reaches a page mid-test, such as Meta product browsing sending taps to an in-app page. Log such changes with dates. (marketingskills-ab-testing)
- A reverse-proxied section whose origin sends `noindex` everywhere can pass it through and deindex production; set it on the origin hostname only and check the proxied responses. (marketingskills-site-architecture)

## Listing a product
- Publish an MCP server to the official MCP Registry first (`mcp-publisher`): aggregators build from it. Package needs an ownership marker (npm `mcpName`), description 1 to 100 characters, versions can't be changed. (marketingskills-directory-submissions)
- Gemini CLI's gallery lists a public repo automatically if it has `gemini-extension.json` at root and the topic `gemini-cli-extension`; skills.sh lists from install telemetry; Glama needs `glama.json` to claim an org-owned repo. Checked 11 Nov 2026. (marketingskills-directory-submissions)
- Many indie launch sites show high DR from badge-swap rings and near-zero traffic; the free dofollow link often lasts only while their badge is up. `launchpanda.com` and `launchstreak.com` are for-sale lookalikes (real ones are `.dev`). (marketingskills-directory-submissions)
- Uneed: a free launch ending under score 10 is unpublished and can't rejoin the free queue, which runs months. (marketingskills-directory-submissions)
- G2 agreed (announced Jan 2026) to buy Capterra, GetApp and Software Advice. Its "Users Love Us" badge is free (20 reviews, 4.0+); Grid and award badges need a paid plan. (marketingskills-directory-submissions)
- A public Notion connection's "Any workspace" scope is set at creation and can't be changed, and the marketplace listing requires it. (marketingskills-directory-submissions)

## Buying Telegram and creator promotion
- Telegram median views per subscriber: about 8% at 10K to 50K, 6% at 50K to 1M, 4% above 1M; topic and language shift it several-fold. From TGScope, a vendor's own data, June to July 2026. (marketingskills-influencer-marketing)
- A Telegram post deleted after 24, 48 or 72 hours gets about 50%, 62% or 67% of a permanent post's views. Same source. (marketingskills-influencer-marketing)
- Telegram channel IDs are issued in blocks by period (since late 2017), so an ID dates a channel and exposes renamed or bought ones. Same source. (marketingskills-influencer-marketing)
- Meta clusters near-identical creator videos and limits their delivery, so a small cohort making different things beats hundreds of creators. One company's account (Wispr Flow, Oct 2026). (marketingskills-influencer-marketing)

## Deadlines and changed defaults
- Google ends Gmail's third-party "Send as" in January 2027, so a personal Gmail sending as a non-Google address needs another route (provider's own client, SMTP/API, or Workspace). Gmail-to-Gmail and Workspace Send as stay. [Google's notice](https://support.google.com/mail/answer/22370), checked 6 Dec 2026. (marketingskills-emails)
- Performance Max campaigns created from 4 Dec 2026 default to landing-page image extraction on, even with account-level Dynamic images off. The API opt-out is `GENERATE_IMAGE_EXTRACTION` = `OPTED_OUT` in `asset_automation_settings`, and an update replaces the whole array. (marketingskills-ads)
- Google said Merchant, CSS Shopping and Local Inventory ads on Search, Image Search and Lens would be temporarily removed in Italy by 16 Dec 2026. (marketingskills-ads)
- Meta said it would add "product browsing" (a tap opens a product page inside Facebook or Instagram before your site) to existing ads from 28 Oct 2026 unless opted out; practitioners report duplicated ads come back with it on. (marketingskills-ads)
- From Marketing API v27.0, Meta may switch on Product showcase for new ads whose creative doesn't set it; the creation response doesn't show it, only reading the creative back later. (marketingskills-ads)
- Google stopped showing FAQ rich results on 7 May 2026, government and health sites included. (marketingskills-schema)

## LinkedIn ads
- A list audience needs 300 matched members to serve, and cold audiences about 15K to deliver reliably. A mixed company list gets over-served to its biggest firms unless split by size. (marketingskills-ads)
- Job-title and seniority targeting can't be stacked. The Business Development function includes many CEOs and managing directors, so excluding it cuts out the C-suite. (marketingskills-ads)
- Retargeting audiences only collect from the day they're created. (marketingskills-ads)
- Practitioner tactic: after a week on auto bidding, manual CPC about 20% under the average it produced usually cuts cost without killing delivery, except on small audiences. (marketingskills-ads)
- Ads carrying a target company's name or logo shouldn't run into Germany (privacy law). (marketingskills-ads)

## Meta and Google ads
- Raw work emails match under about 5% on Meta; identity-graph enrichment lifts that to about 40–85%. (marketingskills-ads)
- Meta's explicit ad sequencing (early 2026, account by account) works only under Awareness or ThruPlay, not Sales or Leads, with target frequency and an ad-set lifetime budget of 7+ days. (marketingskills-ads)
- On small Google accounts 50–65% of clicks often have no disclosed search term. (marketingskills-ads)
- Google Ads API change history: `change_event` gives field-level detail for 30 days, `change_status` only which resource changed for 90, and Ads Editor changes aren't returned at all. (marketingskills-ads)

## ChatGPT Ads (beta, checked 6 Dec 2026)
- No ads go to Plus, Pro or Business users, or identified under-18s. Its Ads Manager plugin gets no conversion values, so it can't report revenue or ROAS. (marketingskills-ads)

## Code and integrations
- Paddle Billing's events are `transaction.payment_failed`, `subscription.past_due` and `subscription.canceled` (one l); `subscription.payment_failed` doesn't exist. A scheduled cancellation sends `subscription.updated` first. (marketingskills-churn-prevention)
- PartnerStack links carry the partner as `ps_partner_key` with `ps_xid`, or `gspk` with `gsxid`. Tracing one with `HEAD` can give a different status from the customer's `GET`. (marketingskills-referrals)
- HubSpot's `hs_v2_date_entered_{stage_id}` stays blank for a skipped stage, so blank doesn't mean the deal never got that far. (marketingskills-revops)

## Law, outside the US
- Germany, Austria and Italy need prior consent for cold email, B2B included. In the UK, companies and LLPs can be emailed with an opt-out, but sole traders and partnerships need consent. (marketingskills-prospecting)
- Canada's CASL allows cold B2B mainly on implied consent: a business address published on the company's own site. Australia is consent-based, with inferred consent from a published role address carrying no "no unsolicited messages" notice. (marketingskills-prospecting)

## Cold email and outbound tools
- Sending tools can leave already-validated leads stuck in their own pending-verification state while showing "no leads ready". Uploading with the tool's verification off fixed it (70 leads in one case). (marketingskills-cold-email, marketingskills-prospecting)
- Leaving the new-leads-per-day cap at default can let follow-ups crowd out new leads with no error. (marketingskills-cold-email)
- Sales.co 2026 data: emails 1 and 2 drew about 94% of human replies; Google Workspace recipients replied about 4 times as often as Microsoft 365 (1.14% vs 0.26%). (marketingskills-cold-email)
- Across the author's projects (about 3,700 sends) free credits and free audits drew almost no takers; small samples. (marketingskills-cold-email)

## LinkedIn
- About 100 connection requests a week is the safe ceiling; acceptance under 25–30% draws flags. Every third-party automation tool breaks the User Agreement, and HeyReach's company page was removed in March 2026. (marketingskills-cold-email)

## WhatsApp (as of Oct 2026)
- Meta does not deliver marketing templates to US (+1) numbers. (marketingskills-sms)
- From 1 Oct 2026, in-window utility templates are charged, and service replies are charged after 1,000 free a month per number. (marketingskills-sms)
- Free-form messages only within 24 hours of the customer's last message (error 131047 outside). Cart reminders count as marketing templates, and utility templates with a promo get recategorised. Messaging limits start at 250 unique users a day, shared across the business portfolio. (marketingskills-sms)

## Press releases
- EIN Presswire editors held releases for question or "How to" headlines, "you"/"we" outside quotes, imperative calls to action and how-to steps. New accounts also needed a physical business address on the website. (marketingskills-public-relations)

## PostHog and booking tools
- With `person_profiles: 'identified_only'`, merging an anonymous id from a webhook may not carry `$initial_*` first-touch properties; call `createPersonProfile()` before the visitor leaves, or pass them through and `$set_once` (posthog-js#1524). (marketingskills-attribution)
- Calendly passes through only UTMs and `salesforce_uuid`, not free-form metadata. (marketingskills-attribution)

## Attribution and pricing
- Google Ads and GA4 removed first-click, linear, time-decay and position-based models in 2023. (marketingskills-attribution)
- Van Westendorp's "too cheap" and "cheap" curves must run decreasing; using one increasing cumulative curve for all four reverses them. (marketingskills-pricing)
- ChartMogul 2026 (200 B2B products): card-required trials convert about 30% vs over 5x less without, on fewer signups, so compare visitor to paid. (marketingskills-onboarding)

## Where to list a product
[directory-list.md](directory-list.md): a few hundred launch sites and directories with their terms, and the dead and lookalike ones. [submission-tracker-template.csv](submission-tracker-template.csv) goes with it. Both kept whole from marketingskills-directory-submissions (Corey Haines, MIT).
