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
