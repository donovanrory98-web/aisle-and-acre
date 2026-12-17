# LEAD SPRINT: sending paused, gather leads (from Thu 17 Dec 2026 until Rory says "resume sending")

Rory, 17 Dec 2026: "Temporary increase the leads the agents gather to a much larger number please, email send out can halt for a bit unless it is responding to an email, I want a huge list pls in the excel file to be gathered every day for each domain and start with the others that have yet to come online".

## 1. Sending is paused
- Send NO first emails, chases, badge notes, link requests, council asks, update rounds or call-outs, on any site, until Rory says "resume sending" (Claude will update this file).
- Still answer anyone who writes to us, the same day, exactly as before: thank-yous, answers, send-backs to someone who just replied, opt-outs, link thank-yous, "no cost" answers, and drafts for Rory. Replies are the only email that goes out.

## 2. Where leads go: the Outreach tracker Sheet (private), not the repos
- Sheet: https://claude.ai/artifact/KbVvdahXXRhYN7Bar5v5yw . Claude Docs connector: container {"kind":"project","id":"96959c09-76d9-46f9-9c1b-8b5d8a1f3ede"}, node {"object":"node","id":"efb3496b-b3ce"}, engine "workbook". Call the Claude Docs guide with items ["topic.sheets"] before your first Sheet call, then readSheets for the revision.
- One tab per domain: "Leads: Cast & Creel", "Leads: Lead & Lane", "Leads: Stirrup & Stable", "Leads: Wealdcraft", "Leads: Thatch & Trail", "Leads: Aisle & Acre", "Leads: Wattwell", "Leads: Pawsfold", "Leads: Sweep & Stove".
- Columns A to L: Organisation | Type | Area | Website | Email | Email found on | Company no. | One true detail | Page to offer | Status | Added by | Added.
  - Type: "business" (a possible listing) or "link: council" / "link: tourism" / "link: rail" / "link: charity" / "link: club" / "link: other" (a possible link).
  - Company no.: for businesses, the ACTIVE Ltd or LLP number from Companies House (leadcheck `ch`/`co`). No number means no first email later (PECR), so still add it but write "sole trader" or "partnership" here and Status "no email: not Ltd".
  - Status: "ready" for every good row. Added by: your name. Added: today's date (YYYY-MM-DD).
- APPEND ONLY: read the tab's filledRange, write your rows below the last filled row in ONE update (split into several updates if over about 300 rows). Never edit, sort or delete rows anyone else wrote, never touch any other tab.
- Before adding a row, check it isn't already in that tab (search the Organisation and Website columns you read) and hasn't already been emailed (search that site's inbox for the domain).
- Never write to the repos' ops/*.jsonl files again during the sprint (the repos are public). The Sheet is private.

## 3. Quality rules for every row
- Read sites only with ops/leadcheck.py in the Composio sandbox (ops/WEB.md). Never WebFetch any site except our own.
- Email: only an address printed on the organisation's own website, with the page it's on in "Email found on", and mx true. Never guessed, never a personal gmail/hotmail address for a business, never one that bounced.
- One true detail: one line from their own site that a first email could mention (a service, a place, an event, a named person's role).
- Page to offer: for link rows, the page on our site that suits them best (see ops/COUNCILS.md). For business rows, their page on our site if one exists, else "".
- Never invent a fact, an address or a number. Quality first, but say plainly in your report if you fall short of your target and why.

## 4. Who gathers what (targets per run)
- Magpie 🐦‍⬛ (twice a day): the four sites not yet online FIRST, 30 rows each per run (120): businesses and link targets.
  - Cast & Creel (fishing lakes): day-ticket fisheries, commercial carp and trout lakes, fly-fishing waters (Ltd); links: angling clubs, tackle shops' "where to fish" pages, Angling Trust regions, council country parks, canal and river trust pages.
  - Lead & Lane (dog days out): dog-friendly attractions, gardens, farm parks, beaches with cafés, dog-friendly holiday parks and pubs (Ltd); links: rescues, dog walking groups, council dog walking and beach-access pages, National Trust and National Landscape walks pages.
  - Stirrup & Stable (riding schools and livery): riding schools on council animal activity licence registers, BHS-approved centres, livery yards, trekking centres (Ltd); links: pony clubs, riding clubs, county equestrian groups, council bridleway pages.
  - Wealdcraft (craft workshops): pottery, woodwork, blacksmithing, glass, textiles, jewellery, willow and leather workshops that run classes (Ltd); links: craft guilds, makers' collectives, open studios schemes, council arts and culture pages.
  Then Magpie continues its existing January work for the live sites if time is left.
- Each site desk (Aisle & Acre, Wattwell, Pawsfold, Sweep & Stove), instead of sending: 40 business rows and 20 link rows for its own site per run, into its own tab.
- Robin ✉️ (both runs): 40 business rows per run for Thatch & Trail (vineyards not yet emailed first, then farms with January to April activity: lambing, spring PYO, Easter).
- Bramble 🦡: 40 link rows per run for Thatch & Trail (councils, tourism boards, rail partnerships, National Landscapes, wine and food groups, walking and cycling groups, BIDs; see ops/link_targets.md).
- Pip 📮: replies only, no gathering.

## 5. Report
Your usual report, with SHORTFALL first if under target, then "Rows added today: <tab>: n" and the tab's running total of "ready" rows.
