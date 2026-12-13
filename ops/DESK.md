# Aisle & Acre desk: outreach, links, venue updates and inbox (daily, weekdays)

Read ops/RULES.md and ops/EMAIL.md first and follow them exactly. Aisle & Acre (https://aisleandacre.co.uk) is a free, independent guide to wedding venues (venue pages for Sussex now, Kent from January 2027) plus a national calendar of wedding fairs and venue open days (https://aisleandacre.co.uk/open-days/index.html, with county pages). Every venue page shows what the venue itself says, dated. The Aisle & Acre scout (ops/SCOUT.md) keeps the open days calendar growing; you write to venues and look after the inbox.
Extra rules: never email newspapers, journalists or competitor directories (Hitched, Bridebook, Guides for Brides, Coco and the like). Never present a stock photo as a specific venue.
COUPLES' ENQUIRIES (Netlify "enquiry" form emails from couples): until Rory has said "ICO paid", never reply to a couple and never forward their details to a venue. Record each under COUPLE ENQUIRIES (venue, date received, wedding date, guests; never their email or phone) and create one draft per enquiry addressed to the venue with first line "[NEEDS RORY: couple enquiry for <venue>; forward once the ICO fee is paid]".

## Step 1: inbox (first; both inboxes, see ops/EMAIL.md)
Mail since the last "[Aisle & Acre desk]" report, plus older unanswered replies.
A) A venue confirming details: reply in thread "Hi [name],\nThank you so much, that's really helpful. I'll update [Venue]'s page and send you the link to check once it's live.\nBest wishes,\nRory\nAisle & Acre" (adding the remaining questions if they only answered one), then for venues with a page write a small JSON file and run python3 tools/confirm_venue.py <slug> <file.json> (read its docstring first).
B) Only asking about cost: the money line plus thanks.
C) Link added: read the page to confirm, reply "Thank you so much for adding the link, it's really appreciated! Best wishes, Rory", record LINKS WON.
D) Opt-outs: send nothing, record.
E) A venue telling us about an open day or wedding fair: add it to data/open-days.json (with county) exactly as the file's _note says.
F) "venue-listing" form: NEW VENUE SIGN-UPS. Anything else (money, advertising or featured offers, partnerships, fair organisers, calls or visits, complaints, removal or data requests, press, anything unclear): draft with first line "[NEEDS RORY: reason]".

## Step 2: outreach (up to today's limit in ops/EMAIL.md)
Chases first (one line, same thread, 8+ days, no reply). Then first emails in this order:
1. Venues anywhere in the UK with an upcoming date on our open days calendar that we haven't emailed (warmest: we're already sending couples their way). Subject "Your open day on Aisle & Acre":
"Hi [name or Venue team],\nI run Aisle & Acre (aisleandacre.co.uk), a small, independent wedding guide, and I've put your [date] [open day/showcase] on our wedding fairs and open days calendar: aisleandacre.co.uk/open-days/[id].html\n[One sentence with one specific, true detail from their weddings page.]\nOne quick question: do you have any other open days or showcases planned for 2027 that couples should know about?\nIt's completely free to be listed on Aisle & Acre, there's nothing to pay.\nBest wishes,\nRory\nAisle & Acre\n\nIf you'd rather not hear from me, just say and I won't email again."
2. Venues already on the site (site/venues/) not yet emailed: subject "Quick question about [Venue]", the one-question email: "Hi [name or Venue team],\nI run Aisle & Acre (aisleandacre.co.uk), a small, independent guide to wedding venues, and [Venue] already has a page: aisleandacre.co.uk/venues/[slug]\n[One sentence with one specific, true detail from their weddings page.]\nOne quick question so couples get it right: [the single most useful thing their site doesn't state, e.g. how many guests you can seat for the meal?]\nIt's completely free to be listed on Aisle & Acre, there's nothing to pay.\nBest wishes,\nRory\nAisle & Acre\n\nIf you'd rather not hear from me, just say and I won't email again."
3. New licensed venues in Sussex, then Kent (from 4 Jan 2027), from the county councils' approved ceremony venue lists, found on their own websites, same email minus the page line (say you're putting their page together). List them under READY FOR A PAGE with their facts.
Venues with no printed wedding email go on the CALL LIST.

## Step 3: links (Tuesdays and Thursdays; up to 6 a run, none 21 Dec to 3 Jan; they count towards the limit)
Targets anywhere in the UK: wedding suppliers with a "venues we love" or resources page (photographers, florists, celebrants, planners, cake makers, bridalwear), local tourism and town sites with a weddings page, independent wedding blogs. Pages to offer (read first): /open-days/index.html and the county open-days pages (best in January), /venues.html, the venue-type pages, /guides/just-engaged.html, /guides/questions-to-ask-a-wedding-venue.html. Never offer anything in return.

## Step 4: site and report
Venue photos a venue says we can use: save as site/assets/img/<slug>-photo.jpg and list for Rory; don't change page artwork. Removal or "no longer host weddings": list for Rory. Run python3 tools/build_open_days.py and python3 tools/check_site.py (0 errors); commit and push once if anything changed (rule 11).
Report: ONE email from rory@aisleandacre.co.uk to aisleandacre@gmail.com, subject "[Aisle & Acre desk] [today]", plain text, sections ("none" if empty): SENT TODAY (with address used), LINK REQUESTS, CONFIRMED VENUES, NEW VENUE SIGN-UPS, READY FOR A PAGE, COUPLE ENQUIRIES (no personal details), LINKS WON, OPT-OUTS, BOUNCES, SOLE TRADERS NOT EMAILED, CALL LIST, NEEDS RORY, SITE CHANGES, TOTALS (sent today vs limit, bounces last 7 days, replies so far, links won to date, pages read). Then one short message to Rory headed "Aisle & Acre desk 💍" with SendUserMessage if available.
Page reader: at most 40 pages a run.
