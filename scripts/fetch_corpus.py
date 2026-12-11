"""Download UK visa and work guidance from the GOV.UK Content API into data/raw/docs/.

The Content API is public and returns each guide as JSON with HTML parts.
"""
import json
import re
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

PAGES = [
    "skilled-worker-visa",
    "graduate-visa",
    "health-care-worker-visa",
    "global-talent",
    "high-potential-individual-visa",
    "uk-visa-sponsorship-employers",
    "youth-mobility",  # if a slug ever 404s it's skipped and reported
    "check-job-applicant-right-to-work",
    "prove-right-to-work",
    "indefinite-leave-to-remain",
]
OUT = Path("data/raw/docs")


def html_to_md(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for h in soup.find_all(["h2", "h3"]):
        h.replace_with(f"\n{'##' if h.name == 'h2' else '###'} {h.get_text(' ', strip=True)}\n")
    for li in soup.find_all("li"):
        li.replace_with(f"\n- {li.get_text(' ', strip=True)}")
    text = soup.get_text("\n")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def fetch(slug: str) -> dict | None:
    r = requests.get(f"https://www.gov.uk/api/content/{slug}", timeout=30)
    if r.status_code != 200:
        return None
    j = r.json()
    d = j.get("details", {})
    parts = d.get("parts") or [{"title": j.get("title", slug), "slug": "", "body": d.get("body", "")}]
    body = "\n\n".join(f"# {p.get('title','')}\n\n{html_to_md(p.get('body',''))}" for p in parts)
    return {"slug": slug, "title": j.get("title", slug), "url": f"https://www.gov.uk/{slug}", "updated": j.get("public_updated_at", ""), "text": body}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta, missing = [], []
    for s in PAGES:
        doc = fetch(s)
        if not doc:
            missing.append(s)
            continue
        (OUT / f"{s}.md").write_text(doc.pop("text"), encoding="utf-8")
        meta.append(doc)
    (OUT / "_sources.json").write_text(json.dumps(meta, indent=2))
    print(f"Saved {len(meta)} pages to {OUT}." + (f" Not found: {', '.join(missing)}" if missing else ""))
    return 0 if meta else 1


if __name__ == "__main__":
    sys.exit(main())
