"""Render a Job Radar master résumé JSON to a plain, ATS-friendly HTML page (printed to PDF by Chrome)."""
import html
import json
import sys

# --public leaves the phone number out, for the copy published at uig.me/Estul-Lachin-Resume.pdf
args = [a for a in sys.argv[1:] if a != "--public"]
public = "--public" in sys.argv
src, out = args[0], args[1]
d = json.load(open(src, encoding="utf-8"))
e = html.escape

# Which bullets go into the general (not job-tailored) cyber résumé, by index. The indexes only fit the
# cyber master, so the IT support master (version "...-it-support-N") keeps every bullet.
CYBER = "cyber" in d.get("version", "")
PICK = {} if not CYBER else {
    "Cybersecurity / SOC Program": [1, 2, 3, 4, 5, 7, 8],
    "IT Support Specialist (Freelance)": [0, 1, 2],
    "Cybersecurity Home Lab": [0, 2, 3],
}

idn = d["identity"]
s = d["summary"]
parts = []
parts.append(f"<h1>{e(idn['name'])}</h1>")
parts.append(f"<p class=headline>{e(idn['headline'])}</p>")


def link(url):
    """A clickable link that prints as the bare address (no https://)."""
    href = url if url.startswith("http") else "https://" + url
    return f'<a href="{e(href)}">{e(url.removeprefix("https://"))}</a>'


contact = [e(idn["location"])] + ([] if public else [e(idn["phone"])])
contact.append(f'<a href="mailto:{e(idn["email"])}">{e(idn["email"])}</a>')
parts.append("<p class=contact>" + " | ".join(contact) + "<br>"
             + " | ".join(link(x) for x in [idn["linkedin"], idn["github"], idn["website"]]) + "</p>")


def emphasize(text, phrases, limit=1):
    """HTML-escape text and bold up to `limit` matching phrases (for visual scanning; ATS-safe)."""
    out_text = e(text)
    count = 0
    for phrase in phrases:
        if count >= limit:
            break
        ep = e(phrase)
        if ep in out_text:
            out_text = out_text.replace(ep, f"<strong>{ep}</strong>", 1)
            count += 1
    return out_text


SUMMARY_BOLD = (
    ["Tier 1 SOC alert triage", "Splunk ES and IBM QRadar", "Microsoft Sentinel", "CompTIA Security+ and A+"]
    if CYBER else
    ["three and a half years of freelance experience", "CompTIA A+ and Security+"]
)
BULLET_BOLD = [
    "18 Sigma rules",
    "71 attack and 115 look-alike events",
    "SOAR playbooks (Azure Logic Apps)",
    "5 investigation playbooks",
    "7 scheduled detections",
    "approximately 12 users across three small businesses",
    "systemd timers and Python scripts",
]

caps = "; ".join(c["text"] for c in s["capabilities"])
parts.append("<h2>Summary</h2>")
honeypot = (" Builds and runs a live SSH/Telnet honeypot that streams to Microsoft Sentinel, with Sigma detections"
            " tested in CI and SOAR playbooks that enrich every incident.") if CYBER else ""
summary_text = f"{s['experience']} {s['credentials']}{honeypot}"
parts.append(f"<p>{emphasize(summary_text, SUMMARY_BOLD, limit=len(SUMMARY_BOLD))}</p>")

parts.append("<h2>Technical Skills</h2><table class=skills>")
for sk in sorted(d["technical_skills"], key=lambda x: x["priority"]):
    parts.append(f"<tr><th>{e(sk['category'])}</th><td>{e(sk['text'])}</td></tr>")
parts.append("</table>")


def entry(title, org, dates, bullets, org_html=None):
    parts.append(f"<div class=entry><div class=row><span><b>{e(title)}</b>, {org_html or e(org)}</span><span class=dates>{e(dates)}</span></div>")
    if bullets:
        parts.append("<ul>" + "".join(f"<li>{emphasize(b, BULLET_BOLD, limit=1)}</li>" for b in bullets) + "</ul>")
    parts.append("</div>")


parts.append("<h2>Experience</h2>")
for x in d["experience"]:
    idx = PICK.get(x["role"], range(len(x["bullets"])))
    company = x["company"].replace("Self-employed, supporting three small online businesses", "Self-employed")
    company = company.replace("Self-employed, three small online businesses", "Self-employed")
    entry(x["role"], company, x["dates"], [x["bullets"][i]["text"] for i in idx if i < len(x["bullets"])])

# Projects have their own list; older masters kept them in education as "Self-directed project, <url>".
projects = [{"name": x["program"], "details": x["school"], "dates": x["dates"], "bullets": x.get("bullets", [])}
            for x in d["education"] if x["school"].startswith("Self-directed")] + d.get("projects", [])
# The general résumé has no job to rank projects against, so it keeps the master's order: the first
# max_projects projects, each with its first max_bullets bullets (Job Radar picks the most relevant).
projects = projects[: d.get("max_projects") or len(projects)]
schools = [x for x in d["education"] if not x["school"].startswith("Self-directed")]
parts.append("<h2>Projects</h2>")
for x in projects:
    idx = PICK.get(x["name"], range(min(len(x["bullets"]), x.get("max_bullets") or len(x["bullets"]))))
    url = x["details"].split(", ", 1)[-1]
    entry(x["name"], url, x["dates"], [x["bullets"][i]["text"] for i in idx if i < len(x["bullets"])],
          org_html=link(url) if url.startswith("http") else None)

parts.append("<h2>Education</h2>")
for x in schools:
    entry(x["program"], x["school"], x["dates"], [])

# Public verification pages, matched by the start of the certification's text: (site, url)
VERIFY = {
    "CompTIA Security+": ("Credly", "https://www.credly.com/badges/0ad03319-76a9-4370-ad02-18248eb24f2d/public_url"),
    "CompTIA A+": ("Credly", "https://www.credly.com/badges/264b7626-2369-47c3-bcc1-269dbd2f9321/public_url"),
    "Google IT Support Professional Certificate":
        ("Credly", "https://www.credly.com/badges/922b8039-3667-49e6-b933-8e15fd46b0fe/public_url"),
    # Coursera calls it the "Google AI" Specialization
    "Google AI": ("Coursera", "https://www.coursera.org/account/accomplishments/specialization/K2ODTJF7XXWV"),
    "Google IT Automation with Python": ("Credly", "https://www.credly.com/badges/819c144a-36e1-4c94-b57d-d1dbb81f7f6a"),
}
parts.append("<h2>Certifications</h2><ul class=certs>")
for c in sorted(d["certifications"], key=lambda x: x["priority"]):
    site, url = next((v for k, v in VERIFY.items() if c["text"].startswith(k)), (None, None))
    verify = f' · <a class=verify href="{e(url)}">{site} ✓</a>' if url else ""
    parts.append(f"<li>{e(c['text'])}{verify}</li>")
parts.append("</ul>")

css = """
@page { size: letter; margin: 0.45in 0.52in; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 9.7pt; line-height: 1.25; color: #111; margin: 0; }
h1 { font-size: 20pt; margin: 0; color: #111; }
.headline { font-size: 11pt; font-weight: bold; color: #1B365D; margin: 2px 0; }
.contact { margin: 2px 0 4px; font-size: 9.5pt; color: #555555; }
h2 { font-size: 10.5pt; break-after: avoid; text-transform: uppercase; color: #1B365D; border-bottom: 1px solid #1B365D; margin: 8px 0 3px; padding-bottom: 1px; }
p { margin: 0; }
ul { margin: 2px 0 0 0; padding-left: 16px; }
li { margin: 1px 0; }
.entry { margin-bottom: 5px; break-inside: avoid; }
.row { display: flex; justify-content: space-between; gap: 12px; }
.row .dates { white-space: nowrap; color: #555555; }
table.skills { border-collapse: collapse; }
table.skills th { text-align: left; vertical-align: top; padding: 0 8px 1px 0; white-space: nowrap; color: #111; }
table.skills td { padding: 0 0 1px 0; }
ul.certs { columns: 2; }
a { color: #1B365D; text-decoration: none; }
a.verify { color: #1B365D; white-space: nowrap; }
"""
doc = f"<!doctype html><html lang=en><head><meta charset=utf-8><title>{e(idn['name'])} Resume</title><style>{css}</style></head><body>{''.join(parts)}</body></html>"
open(out, "w", encoding="utf-8").write(doc)
