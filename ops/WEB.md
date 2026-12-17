# Reading websites: no permission prompts, ever (Rory, Mon 14 Dec 2026)

LEAD SPRINT (Rory, 17 Dec 2026): SENDING IS PAUSED until Rory says "resume sending". Read ops/LEADS.md FIRST and follow it: send no first emails, chases, link or council asks; only answer people who write to us; spend the run gathering leads into the Sheet as ops/LEADS.md says. This overrides every sending number and step below.

Every WebFetch of a business's website sends Rory a phone notification asking for permission. On 14 Dec he got about 100 of them at work ("I shouldn't have to sort out the access side"). This page overrides anything in other instructions that says to use WebFetch or Composio's SURF_GET_WEB_FETCH.

## The rules
1. NEVER call WebFetch on any website except our own: thatchandtrail.com, wattwell.co.uk, aisleandacre.co.uk, pawsfold.co.uk, sweepandstove.co.uk (with or without www). Not for businesses, registers, councils, Companies House or anything else.
2. Never call Composio SURF_GET_WEB_FETCH (its wallet is empty).
3. To FIND businesses: the built-in WebSearch (no prompts), and Companies House through leadcheck (below).
4. To READ any other website: ops/leadcheck.py, run inside the Composio sandbox with COMPOSIO_REMOTE_BASH_TOOL. It reads any public site with no prompts and costs nothing.

## Setup (once per run, takes 10 seconds)
1. In your own shell, in the repo: `base64 -w0 ops/leadcheck.py` and copy the output.
2. COMPOSIO_REMOTE_BASH_TOOL with: `echo <that base64> | base64 -d > /home/user/leadcheck.py && pip install -q dnspython`
   If the sandbox later says the file is missing, run step 2 again.

## Commands (COMPOSIO_REMOTE_BASH_TOOL, from /home/user)
- `python3 leadcheck.py site <url> [<url> ...]` (up to 10 sites per call): reads the homepage plus its contact, about, terms, privacy and booking pages. Returns `loads`, every email printed on the site with the page it is printed on (`printed_on`), whether it is on their own domain (`own_domain`) and accepts mail (`mx`), Ltd/Limited/LLP names found, company numbers and licence references.
- `python3 leadcheck.py text <url> [chars]`: one page's readable text (default 6000 characters) and its links. Use it for the true, specific details you put in an email, and to follow a link to an events or prices page.
- `python3 leadcheck.py ch "<words>" [pages]`: Companies House search, ACTIVE companies only (dissolved ones are dropped), 20 per page: name, company number, registered address. Gives a list of businesses that are definitely limited companies.
- `python3 leadcheck.py co <number> [<number> ...]`: one company's name, status and address.

## Qualifying a business (all must be true before a first email)
- `loads: true`. If the site doesn't load, skip it: that is how the two bounces on 14 Dec happened (dead domains).
- The email address appears in `emails` with `printed_on` showing where; prefer `own_domain: true`; `mx` must be true. Never guess or build an address.
- Limited company or LLP: an Ltd/Limited/LLP name on its site (`ltd_names`), a company number on its site, or the company found ACTIVE on Companies House with a matching name and town (`ch` or `co`).

## The fast pipeline (use this to hit the daily number)
1. `ch "<trade words>" 3` for your site's trades (see ops/DESK.md): up to 60 active limited companies at once.
2. For each, WebSearch "<company name> <town>" to find its website (the search result URL).
3. `site` on 10 websites at a time.
4. Keep the ones that qualify, then `text` their key page for 2 specific details, write and send.
A batch of 10 takes about a minute. Never stop the run because some sites fail: move on to the next batch.

If the Composio sandbox itself errors twice in a row, carry on from WebSearch results alone (the snippet often shows the email and "Ltd"), but still never call WebFetch. Say so in your report.

## Sender name: replies must show "Rory", never Rory's surname (15 Dec 2026)
Tested 15 Dec: on the Composio "portfolio" account (gmail_tret-talbot), GMAIL_REPLY_TO_THREAD and GMAIL_CREATE_EMAIL_DRAFT + GMAIL_SEND_DRAFT both send as "Rory Donovan" (Composio uses the Google profile name). GMAIL_SEND_EMAIL with from_email set sends as "Rory" (the Send-as name). Rory's rule: no surname in any email. So, on the portfolio account:
- NEVER use GMAIL_REPLY_TO_THREAD, GMAIL_CREATE_EMAIL_DRAFT or GMAIL_SEND_DRAFT to send anything to a business or organisation.
- To reply or chase: GMAIL_SEND_EMAIL with from_email = this site's address (e.g. rory@thatchandtrail.com), recipient_email = the address they wrote from, subject = "Re: " + the thread's subject exactly, include_signature false, and keep any bcc rule. Quote nothing; write a short standalone reply that makes sense on its own.
- Drafts for Rory (NEEDS RORY) are fine to create with GMAIL_CREATE_EMAIL_DRAFT because Rory sends those himself; never send them.
- The old Gmail accounts (thatchandtrail@gmail.com, aisleandacre@gmail.com, wattwellguide@gmail.com) show "Rory" already, so replies in their own threads are fine as before.

## Links in emails
Always type our links fresh and in full, e.g. https://thatchandtrail.com/near/tunbridge-wells. NEVER copy a link out of an earlier email in the thread: Gmail rewrites those as https://www.google.com/url?q=... redirects, which look like spam and pass no link value. Before sending, check the body contains no "google.com/url".
