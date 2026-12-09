# Abuja Dev Meetup: accessible Squarespace concept site

A portfolio concept site for a **fictional** monthly tech meetup in Abuja, Nigeria, built on
Squarespace 7.1 (Fluid Engine) and aiming for WCAG 2.2 AA. The events, venue and speakers are not real.

- **Site:** https://abuja-dev-meetup.squarespace.com (private until the Squarespace trial is upgraded)
- **Build kit:** `index.html`, the full build guide: site map, palette, fonts, copy, build steps, test checklist and case study template

## What's in this repo

| Path | What it is | Where it goes in Squarespace |
|---|---|---|
| `code/css.css` | Focus ring, link underlines, reduced motion, text-spacing safety | Pages → Custom Code → Custom CSS |
| `code/style.css` | Visual layer: Home colour bands, pill buttons, H2 accent bars, page title banners, table styling | Pages → Custom Code → Custom CSS (below `css.css`) |
| `code/header.html` | Skip link | Pages → Custom Code → Code Injection → Header |
| `code/footer.html` | Footer accessibility script (landmarks, form autocomplete tokens) | Code Injection → Footer |
| `code/schedule.html` | Accessible agenda table that reflows on small screens | Code Block on the Schedule page |
| `code/jsonld.html` | Event JSON-LD template (`YOUR-SITE` placeholder) | Home → Page Settings → Advanced → Page Header Code Injection |
| `code/jsonld_live.html` | Same JSON-LD with this site's URL filled in | Same place |
| `code/flat.json` | All snippets as one JSON file | — |
| `template.html`, `build.py`, `snippets.py` | Source used to generate `index.html` | — |

No server code: everything runs in Squarespace's built-in features plus client-side CSS and JS.

## Palette (contrast checked)

| Role | Hex |
|---|---|
| Lightest 1 | `#FFFFFF` |
| Lightest 2 | `#F5F0E6` |
| Accent | `#0B6B3A` (6.61:1 on white) |
| Darkest 1 | `#163A2B` |
| Darkest 2 | `#14171C` (17.96:1 on white) |
| Focus ring | `#FFC845` + `#14171C` |

Fonts: Space Grotesk (headings), Atkinson Hyperlegible (body).

## Testing status

Automated checks so far: all 7 pages load, one H1 each, and the contrast ratios above were
calculated from rendered colours. The manual tests in the build kit's checklist (keyboard,
screen reader, 400% zoom, form errors) **have not been run yet**.
