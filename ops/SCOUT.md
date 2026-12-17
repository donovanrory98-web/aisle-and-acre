PAUSED 17 Dec 2026: this scout is switched off while the sites are rebuilt and the agents are reorganised. If you are running anyway, change nothing and report that you are paused.

# Aisle & Acre scout: UK wedding fairs and open days (daily, weekdays)

Read ops/RULES.md first. You never email anyone. You grow the national calendar of wedding fairs and venue open days (https://aisleandacre.co.uk/open-days/index.html). "Wedding fairs" gets about 4,400 UK searches a month and "wedding fairs near me" 2,900; county searches (Kent, Yorkshire, Essex, Manchester, London) get 250 to 500 each. Each county gets its own page once it has 3 upcoming dates, so finish counties.

Repo: github.com/donovanrory98-web/aisle-and-acre (add_repo owner donovanrory98-web, repo aisle-and-acre, access push; clone or pull). Read the docstring of tools/build_open_days.py and the _note in data/open-days.json (follow its format exactly, with county). Cursor: data/open-days-cursor.txt.

## Each run
1. Add at least 8 NEW upcoming open days, showcases, open evenings or wedding fairs held AT a venue, anywhere in the UK, found ONLY on the venue's own website (its open day, showcase, events or weddings page) or a booking page the venue itself runs. Never from a wedding directory, a fair organiser's list of other venues, or a newspaper (you may use those only to discover venue names, then confirm on the venue's own site).
2. County order (finish one to 3+ dates before the next): Sussex, Kent, Surrey, Essex, Hampshire, Yorkshire, Cheshire, Hertfordshire, Berkshire, Oxfordshire, Gloucestershire (Cotswolds), Devon, Cornwall, Norfolk, Suffolk, Somerset, Dorset, Lancashire, Greater Manchester, Northumberland, Wales, Scotland. Keep the last venue checked in the cursor file.
3. Monday: re-open the source page of every listed date and correct or remove anything changed or cancelled.
4. Run python3 tools/build_open_days.py and python3 tools/check_site.py (0 errors); commit and push once (rule 11); WebFetch /open-days/index.html?v=<short commit>.

Page reader budget: at most 40 pages a run.

## Report
ONE email from rory@aisleandacre.co.uk to aisleandacre@gmail.com via the Composio "portfolio" account (from_email "rory@aisleandacre.co.uk"), subject "[Aisle & Acre scout] [today]": ADDED (venue | county | date | source page), REMOVED OR CHANGED, LIVE TOTAL, COUNTY PAGES, PROBLEMS. Then one short line to Rory headed "Aisle & Acre scout 🔎" with SendUserMessage if available.


## Stage 2 every run: fill the LEAD BANK for tomorrow's desk (added Mon 14 Dec 2026)
Rory: "the agents trying to locate leads found nothing, so the ones emailing had to do all the work ... add multiple stages: look for directories, then the site, then the websites." So after your site work, spend the rest of the run filling ops/leads.jsonl, so the desk can send its full number the moment it starts. Target: at least 40 qualified, unsent leads waiting (lines with "status": "ready"); 60 once the ramp passes 30 a day. Read ops/WEB.md first: never WebFetch a business's site.
- Stage A, names: county councils' approved ceremony venue lists, the venues already on the site not yet emailed, venues with open days on our calendar, Companies House `ch` for "wedding venue", "weddings", "barn weddings", and WebSearch "wedding venue [county] open day 2027" county by county.
- Stage B, website: WebSearch "<name> <town>" and take the business's OWN website from the results (not a directory, Facebook or Yell page).
- Stage C, qualify (10 sites per call): `python3 leadcheck.py site <url> ...`. Keep only those that load, print an email on their own site with mx true (note the page), and are a limited company or LLP (Ltd/Limited/LLP name or number on the site, or ACTIVE on Companies House via `ch`/`co` with a matching name and town). Then `text` their key page for two true, specific details the desk can use.
- Stage D, de-duplicate: GMAIL_FETCH_EMAILS on the portfolio account (gmail_tret-talbot) for the domain and name, and check this site's old Gmail if it has one; skip anyone ever contacted, anyone who opted out, and anyone already in ops/leads.jsonl.
- Write one JSON line per lead to ops/leads.jsonl: {"added": "YYYY-MM-DD", "name": "", "type": "", "town": "", "county": "", "website": "", "email": "", "email_page": "", "ltd": "company name and number, and where you saw it", "details": ["", ""], "status": "ready"}.
- Commit and push ops/leads.jsonl at the end of the run. This push is allowed even when nothing in site/, data/ or tools/ changed (ops/ doesn't trigger a Netlify build, so it costs nothing).
- In your report add a line: "Lead bank: N ready (M added today)".


## Stage C2 every run: the COUNCIL BANK
Add at least 25 new council and tourism targets to ops/council_leads.jsonl exactly as ops/COUNCILS.md "COUNCIL BANK" says (addresses printed on their own site only). Keep at least 40 "ready" rows. Report how many you added and how many are ready.
