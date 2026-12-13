## Email account
All Aisle & Acre mail goes through the Composio Gmail account "portfolio" (id gmail_tret-talbot), sending as rory@aisleandacre.co.uk. COMPOSIO_SEARCH_TOOLS (session generate_id true) once, then COMPOSIO_MULTI_EXECUTE_TOOL with account "gmail_tret-talbot": GMAIL_FETCH_EMAILS, GMAIL_SEND_EMAIL (from_email "rory@aisleandacre.co.uk", include_signature false, plain text, bcc ["aisleandacre@gmail.com"]), GMAIL_REPLY_TO_THREAD, GMAIL_CREATE_EMAIL_DRAFT (first line "[NEEDS RORY: reason]"). The sender name shows as "Rory".
That inbox also holds the other sites' mail. Only touch mail sent to or from rory@aisleandacre.co.uk: queries like "to:rory@aisleandacre.co.uk newer_than:3d" and "from:rory@aisleandacre.co.uk". Never use the built-in Gmail tools.
Old threads that started from aisleandacre@gmail.com stay there: reply and chase in that thread from that account (Composio account id gmail_toned-neer). Check both inboxes every run.

## Daily sending ramp (first emails plus chases, for this desk; replies to people who wrote to us don't count)
- Mon 14 to Sun 20 Dec 2026: 12 a day.
- Mon 21 Dec 2026 to Sun 3 Jan 2027: send nothing new (inbox and replies only).
- 4 to 10 Jan 2027: 25 a day. 11 to 17 Jan: 40 a day. 18 to 24 Jan: 50 a day. From 25 Jan: 60 a day, and never more until Rory says so.
- Hold at the current step (don't move up) if bounces over the last 7 days are above 2% or any spam or limit warning appeared. Send one at a time, never more than 10 in a burst. Spread the day's sends across the run.
- Aim to hit the day's number: if one lead source runs dry, move to the next. Running out of national leads is not a reason to send fewer.
