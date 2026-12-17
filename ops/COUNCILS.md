# Councils and tourism boards: link requests (every weekday run)

LEAD SPRINT (Rory, 17 Dec 2026): SENDING IS PAUSED until Rory says "resume sending". Read ops/LEADS.md FIRST and follow it: send no first emails, chases, link or council asks; only answer people who write to us; spend the run gathering leads into the Sheet as ops/LEADS.md says. This overrides every sending number and step below.

NO MONEY IN OUTREACH (Rory, 16 Dec 2026, overrides every template and older rule): first emails, chases and council or tourism asks never mention money at all. No 'free', 'no cost', 'nothing to pay' or 'free listing' in any subject or body. Delete the old free line wherever a template still has it. Tone: warm, friendly and happy, like someone who genuinely wants to help their business or their visitors. Only if someone ASKS whether it costs anything, reply: "There's no cost at all, I just want to help people find you."

Why: our only links so far came from public bodies (a community rail partnership) and one estate. Councils, tourism boards and similar public or charity bodies link to free, useful local guides far more often than businesses do, and their links count for much more with Google.

## Who to ask
Public bodies and charities only (PECR allows these; no Ltd test needed):
- County, district, borough, town and parish councils: tourism, "things to do", "visit", community, climate, housing, licensing or safety pages (see the site's list below)
- Destination and tourism boards (Visit Kent, Experience West Sussex, Visit Hampshire, Visit Devon, Visit Cornwall, Visit Norfolk, Yorkshire tourism bodies, Visit Wales areas, and every county or town DMO), town centre partnerships and BIDs that run a visitor site
- National Landscapes (AONB) and National Park authorities, community rail partnerships, libraries, tourist information centres, Citizens Advice local offices, fire and rescue services' community safety pages
Not: newspapers (Rory sends press himself), paid directories, businesses (they're on the normal desk steps).

## How (each run)
1. Send to 15 organisations a run (Rory, 15 Dec: "really go for this ... show that we are keen"); keep going down the list until you reach 15, a new county or area each run so we spread across England (and Wales where the site covers it). Prefer areas where the site has the most listings.
2. Read their page with leadcheck (ops/WEB.md). Only ask where there's a real page that our page would fit: a visitor, things-to-do, useful-links, advice or resources page. Note its URL and one true, specific detail from it.
3. Find the address printed on their own website (tourism, communications, visitor information, webmaster or the team that owns that page). Never guess an address. A contact form only = list under COUNCIL FORMS FOR RORY and move on.
4. Check our sent mail for that organisation first. One ask and one chase (after 7 working days) per organisation, ever. Respect any "no".
5. Send with GMAIL_SEND_EMAIL from the site's own address (ops/WEB.md "Sender name"). Log each under COUNCIL AND TOURISM ASKS in the report: organisation | address | the page on their site it's printed on | our page offered.
These do NOT count towards the 20 business first emails. If you can't reach 15, say exactly why in the report. None 21 Dec to 3 Jan (offices closed; asks get lost) — restart 4 Jan.

FINDING ADDRESSES (if you are short of 15): town and parish councils almost always print the clerk's address (clerk@..., townclerk@..., office@...) on their contact or councillors page; use those for parish and town councils near our listings. Tourism information centres and BIDs usually print info@ or tourism@ on their contact page. Work through many small councils rather than stopping at the big ones that only have forms.

## COUNCIL BANK (why: desks ran out of time finding addresses: 16 Dec sent 0, 3 and 10 of 15)
Finding a printed address is slow, so it is now split like the business lead bank:
- SCOUT, every run, Stage C2: add at least 25 new council and tourism targets for this site to ops/council_leads.jsonl, one JSON object per line: {"org","type":"council|tourism|fire|charity","area","page_url","page_name","detail" (one true specific line from their page),"email","email_found_on" (the URL where that address is printed),"offer_url" (our best page for them, read first),"status":"ready","added":"YYYY-MM-DD"}. Only addresses printed on their own site, mx true (leadcheck site). Town and parish clerks first, then tourism bodies, then fire services and charities. Check sent mail and the bank first so nobody is added twice. Push ops/council_leads.jsonl alone (rule 11 allows it).
- DESK, Step 3b: send to "ready" rows first (oldest first), set status "sent" with the date, and only search for new ones if the bank runs dry. Report the bank size left.

## The email
Subject: "A guide to [the site's subject] in [their area]" (e.g. "A guide to vineyards you can visit in Kent")

"Hi [first name if the page names the person responsible, otherwise the team's proper name, e.g. "Visit Kent team"; never just "team"],
Hope you're well. I came across your [their page name] and [one true, specific detail from it].
I run [Site] ([domain]), a small, independent guide to [one line: what the site covers, the verified part included].
I've already put in the work for [their area]: [one true figure from our page, e.g. "all 28 vineyards you can visit in East Sussex, 22 checked directly with the estates"], so the opening days, tours and details are right and kept up to date.
I thought our [page name] might be useful to your [visitors / residents]: [full URL, a county or area page where we have one]
If you think it would help, would you be happy to add it to your [their page name] page? I'd really love to help your visitors find [the thing in their area], so I'm also very happy to have a quick call if that's easier, just let me know a good time. If it helps, I can send a short paragraph about [the subject] in [their area] that you're welcome to use on your page, or put together a page just for [their area].
And if you'd rather I didn't email again, just say and I won't.
Thank you!
Best wishes,
Rory
[Site]"

Free line for Thatch & Trail: "" If they say yes to the paragraph: write 2 to 3 plain, true sentences from our own page's figures, ending with our link, and send it the same day. If they say yes to an area page: list it under NEEDS RORY ("area page wanted: [area], [organisation]"). Never offer money, link swaps, guest posts or anything in return. Never mention prices, paid listings or partnerships. No phone number in the email: if they ask for a call, list it under NEEDS RORY with their name, number as they gave it, and a good time, and reply "Thank you, Rory will call you then."

## Pages to offer, by site
- Thatch & Trail: /guide/english-vineyards-in-numbers (best for tourism boards: free CSV, county table), the county pages (/kent/, /sussex/, /hampshire/ ...), /guide/vineyards-by-train (community rail, councils), /guide/dog-friendly-vineyards-<county>, /guide/whats-on-at-vineyards-<county>, farm shops and PYO pages. Targets: tourism boards, council "things to do" pages, National Landscapes (High Weald, Surrey Hills, Kent Downs, South Downs NPA), community rail.
- Aisle & Acre: /open-days/ and county open-days pages, /venues.html, /guides/just-engaged.html. Targets: council register-office "getting married" pages (they often list "useful links"), tourism boards' weddings pages, town councils with venue-hire or weddings pages.
- Wattwell: /right-now, /guides/boiler-upgrade-scheme, /guides/household-energy-payment, /guides/heat-pumps, /landlords. Targets: council home energy, retrofit, net zero, cost-of-living and private housing pages; Citizens Advice offices; libraries.
- Pawsfold: /guides/kennel-and-cattery-star-ratings.html, /guides/questions-to-ask-before-booking-kennels.html, area kennel pages, /whats-on.html. Targets: council animal licensing pages (they list licensed boarding — our page explains the star ratings), dog-friendly tourism pages, parish "useful links".
- Sweep & Stove: /guides/chimney-fire-what-to-do.html, /chimney-sweeping-calendar.html, /guides/how-often-should-you-sweep-your-chimney.html, county and town pages. Targets: council smoke control and air quality pages, fire and rescue community safety pages, parish councils' home safety pages.
- Cast & Creel: the county fishing pages, the rod licence guide, the venues map. Targets: council countryside and parks pages, tourism boards' fishing pages, angling trusts and rivers trusts (charities), canal and river partnerships.

Report sections to add: COUNCIL AND TOURISM ASKS, COUNCIL FORMS FOR RORY, and in TOTALS "council asks today / to date, council links won".
