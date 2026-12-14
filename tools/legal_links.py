#!/usr/bin/env python3
"""Add Privacy notice / Terms of use links to every page footer (idempotent). Runs after the site build."""
import pathlib, re
n = 0
for p in pathlib.Path("site").rglob("*.html"):
    s = p.read_text(encoding="utf-8", errors="ignore")
    if "</footer>" not in s or 'href="/terms"' in s or 'terms.html"' in s:
        continue
    if 'href="/privacy">Privacy</a>' in s:
        s = s.replace('href="/privacy">Privacy</a>', 'href="/privacy">Privacy</a> <a href="/terms">Terms</a>', 1)
    else:
        i = s.rfind("</footer>")
        s = s[:i] + '<p class="legal-links" style="font-size:.85em;margin-top:1em"><a href="/privacy">Privacy notice</a> · <a href="/terms">Terms of use</a></p>' + s[i:]
    p.write_text(s, encoding="utf-8"); n += 1
print(f"legal links added to {n} pages")
