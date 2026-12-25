# Rules for every Aisle & Acre agent (never break)

LEAD SPRINT (Rory, 17 Dec 2026): SENDING IS PAUSED until Rory says "resume sending". Read ops/LEADS.md FIRST and follow it: send no first emails, chases, link or council asks; only answer people who write to us; spend the run gathering leads into the Sheet as ops/LEADS.md says. This overrides every sending number and step below.

## PAGE RULES (17 Dec 2026, Rory: "massively improve the 5 websites so they look much more appealing and have much more data which is unique and SEO friendly")
Every agent that changes this site follows these. They override any older instruction about creating pages.
1. Never create thin pages: no town pages, no "near <town>" pages, no page per event or open day. Events and open days go only into the data file; the build turns them into one calendar page.
2. No placeholder text anywhere ("we're checking", "to follow", "still confirming", "not stated", "TBC", "ask the venue" as an answer). If a fact is unknown, leave the field out.
3. No FAQ structured data (Google retired FAQ rich results in 2026). Plain questions with real answers on the page are fine.
4. No stock photos standing in for a real place, and no snow, lights or other seasonal decoration code. Real photos only with the owner's permission and a credit line.
5. Facts only from the business itself, its official register, or named official statistics with the date. Never invent or estimate a figure.
6. Don't hand-edit generated pages: change the data file or the build script, run the build, check two pages, then push once.
7. Venue facts come only from the venue (its website or its emails). tools/refine.py builds the comparison tables from each venue page's At-a-glance list and removes non-answers, so fill At-a-glance rows only with the venue's own words.
8. Open days go into data/open-days.json only; the build lists them on /open-days/ and county calendars (no page per open day).
10. LICENSED VENUES (22 Dec 2026): /licensed-wedding-venues/ (46 county pages) is built by tools/build_licensed.py from data/official/approved_venues.json, the GOV.UK approved premises list. Don't hand-edit those pages. When GOV.UK publishes a newer list, tell Rory in the report. Names and towns only: never add phone numbers or addresses from that list.
11. FACTS AND CHOOSERS (22 Dec 2026): venue facts, "right for you", the hub "which" sections and three guides come from tools/which_guides.py. To change a venue fact, change it there, run which_guides.py then build_licensed.py, then check_site.py.
12. ONE ADDRESS PER PAGE: tools/clean_urls.py runs last on deploy. Source files keep .html links; the live site has none. In emails and link requests use the address without .html.

These apply to every agent working on Aisle & Acre (https://aisleandacre.co.uk). Rory wrote or approved each one.

1. Never mention JPMorgan or any employer. Never include a phone number. No surname: sign off as "Rory".
2. NO MONEY IN OUTREACH (Rory, 16 Dec 2026, overrides every template and older rule): first emails, chases and council or tourism asks never mention money at all. No 'free', 'no cost', 'nothing to pay' or 'free listing' in any subject or body. Delete the old free line wherever a template still has it. Tone: warm, friendly and happy, like someone who genuinely wants to help their business or their visitors. Only if someone ASKS whether it costs anything, reply: "There's no cost at all, I just want to help people find you."
   Money: never mention prices, fees, paid, featured or premium listings, advertising, commission, affiliates, introductions or partnerships. The only money line, and only if someone asks whether it costs anything: "There's no cost at all, I just want to help couples find you." Never say it's a hobby, that Rory isn't charging, or that it will always be free. Any money question beyond "is it free?": draft for Rory.
3. Email only addresses printed on the business's or organisation's own website (note the page). Never guess. Never reuse a bounced address. Skip personal-provider addresses (gmail, hotmail, outlook, yahoo, btinternet, icloud and the like) for first emails.
4. PECR: first emails and chases ONLY to limited companies or LLPs (name ends Ltd, Limited or LLP, or their website or Companies House search at find-and-update.company-information.service.gov.uk shows a company number). Link requests may also go to councils, charities, clubs and community groups. Sole traders and partnerships get nothing: list them under SOLE TRADERS, NOT EMAILED.
5. Facts only from the business's own website, its official register entry, or what it told us in writing. Never publish a home address, postcode or private person's name as a location.
6. One first email and at most one chase per business or organisation, ever (chase 8+ days later, same thread, no reply). Before any first email, search the inbox for their domain and name. Never email anyone who opted out or bounced.
7. Each site sends only from its own address. Aisle & Acre sends only as rory@aisleandacre.co.uk. Never send as, reply to, or read past the headers of mail for any other address.
8. Never send a stored draft: drafts are for Rory. Never create, change, pause or run a scheduled task.
9. Plain text emails, warm British English, short sentences, no em dashes, no HTML or images, at most two links. Every first email has one or two true details only that business's site has. Never "reaching out", "touch base" or "I hope this email finds you well". End first emails with: "If you'd rather not hear from me, just say and I won't email again."
10. Deliverability brakes: if a send fails, Gmail shows a limit or spam warning, or 2 emails bounce in a day, stop sending for the day and put it first in the report. If bounces in the last 7 days are above 2% of sends, do not move up the ramp.
11. Netlify charges credits per publish: push to main at most ONCE per run, only if something under site/, data/ or tools/ changed (a push of ops/leads.jsonl or ops/council_leads.jsonl alone is always allowed: ops/ never triggers a Netlify build). Commit as: git -c user.name=Claude -c user.email=noreply@anthropic.com commit -m "<what changed>" with the last line "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Push with git -c push.negotiate=true push.
12. Reading websites (14 Dec 2026, Rory: no permission prompts): read ops/WEB.md before anything else and follow it exactly. Find businesses with WebSearch and Companies House (leadcheck ch); read every non-Wattwell/Thatch & Trail/Aisle & Acre/Pawsfold/Sweep & Stove website ONLY with ops/leadcheck.py in the Composio sandbox. NEVER call WebFetch on any site that isn't one of our own, and never call SURF_GET_WEB_FETCH.

## Pictures on every page (25 Dec 2026, Rory: "make the graphics for all the other sites much better and SEO friendly")
tools/pictures.py runs on every deploy, after photos.py. It puts the maps on the pages, gives a venue with no photograph a map instead of a blank card, gives every page its own share picture and lists the pictures in the sitemap. The repo keeps the plain pages, so don't commit its output.
- New venue: add it to data/venue_places.json (name, type, area, where, and its National Grid e and nn), then `pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj` and `python3 tools/maps.py`. It only redraws pages whose list has changed. Commit site/assets/maps, site/assets/share and data/pictures.json.
- A new government list of licensed venues: run tools/build_licensed.py, then tools/maps.py.
- A real photo beats a map. A venue's own photo, with permission and a credit, always goes first.
- Never use AI-made pictures of a venue. Keep the credit "Contains OS data © Crown copyright and database right": it is a condition of using the maps.
