# uig-home

The home of **https://uig.me**: a static single-page portfolio with links to the two active project sites, [detections](https://uig.me/detections/) and [honeypot](https://uig.me/honeypot/), plus the public résumé PDF.

`site/` is plain HTML and CSS (no JavaScript on `/`), deployed by GitHub Pages. `style.css` holds the shared chrome and tokens; `home.css` styles the home page. Static redirect stubs (`/about/`, `/writing/`, `/investigations/`, `/labs/`) and `404.html` + `404.js` catch legacy links so older résumés never hit a dead end. `site/.well-known/` is published because the workflow sets `include-hidden-files`.

Local preview:

```sh
python3 -m http.server -d site 8000
```

Link preview image: `site/og-image.png` (1200x630) is rendered from `assets/og-image.html` with Chrome:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 --screenshot="$PWD/site/og-image.png" \
  "file://$PWD/assets/og-image.html"
```

Public résumé PDF: `tools/make_resume.py` renders a Job Radar `master_resume.json` to HTML for Chrome PDF printing (`--public` strips the phone number for `site/Estul-Lachin-Resume.pdf`; keep source JSON and generated HTML out of git).
