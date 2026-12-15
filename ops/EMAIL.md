## Email account
All Aisle & Acre mail goes through the Composio Gmail account "portfolio" (id gmail_tret-talbot), sending as rory@aisleandacre.co.uk. COMPOSIO_SEARCH_TOOLS (session generate_id true) once, then COMPOSIO_MULTI_EXECUTE_TOOL with account "gmail_tret-talbot": GMAIL_FETCH_EMAILS, GMAIL_SEND_EMAIL (from_email "rory@aisleandacre.co.uk", include_signature false, plain text, bcc ["aisleandacre@gmail.com"]), GMAIL_SEND_EMAIL with subject "Re: <thread subject>" (never GMAIL_REPLY_TO_THREAD: it shows Rory's surname; see ops/WEB.md), GMAIL_CREATE_EMAIL_DRAFT (first line "[NEEDS RORY: reason]"). The sender name shows as "Rory".
That inbox also holds the other sites' mail. Only touch mail sent to or from rory@aisleandacre.co.uk: queries like "to:rory@aisleandacre.co.uk newer_than:3d" and "from:rory@aisleandacre.co.uk". Never use the built-in Gmail tools.
Old threads that started from aisleandacre@gmail.com stay there: reply and chase in that thread from that account (Composio account id gmail_toned-neer). Check both inboxes every run.

## Daily sending ramp (first emails plus chases, for this desk; replies to people who wrote to us don't count)
Rory, 13 Dec 2026: "go for a little bit more than 12 a day ... because you're national, I don't want to see low numbers ... we should easily be able to find lots of new places."
- Mon 14 to Sun 20 Dec 2026: 20 a day.
- Mon 21 Dec 2026 to Sun 3 Jan 2027: send nothing new (inbox and replies only).
- 4 to 10 Jan 2027: 30 a day. 11 to 17 Jan: 45 a day. 18 to 24 Jan: 60 a day. From 25 Jan: 75 a day, and never more until Rory says so.
- FLOOR (Rory, 14 Dec 2026: "no low sending out of emails, I want 20"): send the FULL day's number every run (20 a day this week). Anything under the full number is a failure to explain first in the report. The whole UK is in scope, so running short means widening the search (next county, next register, next lead source in ops/DESK.md), not stopping. If you still end below 80%, say exactly why first in the report.
- Work fast: find leads in batches (a whole county or register page at a time), check Ltd status for the batch, then write and send. Don't spend the page budget on one business.
- IF A SOURCE CAN'T BE READ (a register or directory page that is script-driven, blocked or empty), don't stop: switch straight to web search for businesses of that type, town by town, and qualify each one on its OWN website (email printed there, limited company shown there or found on Companies House). Never let one unreadable source cause a shortfall.
- Budget for volume: read as many pages as hitting the daily number takes, with WebSearch, Companies House and leadcheck (rule 12, ops/WEB.md). A paused or empty Composio wallet is never a reason to send fewer: it doesn't affect WebSearch or WebFetch.
- Hold at the current step (don't move up) if bounces over the last 7 days are above 2% or any spam or limit warning appeared. Send one at a time, never more than 10 in a burst.
