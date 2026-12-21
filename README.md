# uig-home

The home of **https://uig.me**: who I am, what I can do, and where the proof is.

- `/` the home page, with a live "last hour on the honeypot" feed and linked results and project summaries
- `/about/` background, experience, certifications

Everything I write is in its own repo, [writing](https://uig.me/writing). The project sites: [honeypot](https://uig.me/honeypot), [detections](https://uig.me/detections),
[guide](https://uig.me/investigations), [lab](https://uig.me/labs).

`site/` is plain HTML, CSS and JS, deployed by GitHub Pages. `style.css` is the shared chrome and the notes; `home.css` styles the home, incidents and about pages.
`app.js` fills the feed from the honeypot's `recent.json` and the project metrics from
`https://uig.me/detections/summary.json`, `https://uig.me/investigations/summary.json` and the honeypot's `stats.json` (in the
`uig-honeypot-data` repo on raw.githubusercontent.com); the results strip falls back to published counts in index.html if a summary is unavailable. Update the two-intrusion count when adding a new confirmed incident. The visible tab refreshes recent.json every minute and marks snapshots 15 minutes old as delayed. A
Content-Security-Policy meta tag in `index.html` allows only those origins for `fetch`, so a new data source must be
added there too. `site/.well-known/` is published because the workflow sets `include-hidden-files`.

Local preview with fixtures: put a `recent.json`, a `stats.json`, a `detections.json` and a `guide.json` in `site/data/`, then
`python3 -m http.server -d site 8000` and open `http://127.0.0.1:8000/?local=1`.

Link preview image: `site/og-image.png` (1200x630) is rendered from `assets/og-image.html` with Chrome:

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --screenshot="$PWD/site/og-image.png" \
  "file://$PWD/assets/og-image.html"
```

Public résumé PDF: `tools/make_resume.py` renders a Job Radar `master_resume.json` to HTML for Chrome PDF printing (`--public` strips the phone number for `site/Estul-Lachin-Resume.pdf`; keep source JSON and generated HTML out of git).
