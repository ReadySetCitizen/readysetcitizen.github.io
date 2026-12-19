# Update 9.1 — Google search appearance

## Observed problem (owner screenshot, 2026-12-13)
Google result attributes the page to “GitHub”, shows a generic globe rather than the site's mark, and uses “Ready Set Citizen” as the title. The result URL is already the intended free GitHub Pages hostname.

## Current baseline
Repository inspection: homepage already specifies `WebSite.name=ReadySetCitizen`, `og:site_name`, canonical, title, description, social image and a square 64-unit SVG favicon. The build copies favicon.svg; robots.txt allows crawling. A missing Google favicon is therefore not evidence that the repository lacks an icon. Verify live responses and indexed crawl rather than assuming that Google processed the latest markup.

## Implementation checklist (small ChatGPT task, separate from Codex simulator)
- Reuse existing approved red/white/navy artwork. Generate a high-contrast square 96×96 or larger PNG favicon and optionally ICO/Apple icon; preserve stable URLs and the existing SVG.
- Ensure HTML links to the PNG with size/type; ensure build publishes it, test dimensions, HTTP 200/content-type and robots access to homepage and icon.
- Audit consistent site name in visible brand, WebSite name and alternateName, Open Graph, title and canonical. Avoid duplicated conflicting JSON-LD. Keep title concise (proposed: ReadySetCitizen – Free U.S. Citizenship Practice Test) and factual snippet highlighting both exams, free practice and mock tests.
- Preserve verification file, sitemap, social preview, hostname and free hosting. No new domain purchase.
- Validate source HTML, rendered page, search markup and assets. After release the owner can use Search Console URL Inspection to request indexing. Compare the indexed result and screenshot after Google recrawls; do not claim a fix until observed.
- Google chooses displayed site names, icons, titles and snippets; no guarantee of replacement, ranking or crawl date. The github.io URL stays visible.

## Sources
- https://developers.google.com/search/docs/appearance/site-names — hostname-level site names, preferred-name markup and recrawl.
- https://developers.google.com/search/docs/appearance/favicon-in-search — crawlability, square favicon and recommended dimensions.
- https://developers.google.com/search/help/site-appearance-faq — snippets and search appearance.

No SEO code changes made in this documentation batch.

## Update 9.1 implementation draft
Added 96×96 PNG raster from the unchanged existing SVG artwork; root links PNG first and retains SVG, build and Windows allowlist publish both. Added WebSite alternateName `Ready Set Citizen` while retaining `ReadySetCitizen` as primary, matched root Open Graph description to the revised factual description. Eight guide pages share the same brand and link the same favicon. Tests check PNG bytes, dimensions, HTTP type, sitemap and structured metadata. No change to hostname. CI, production and Google recrawl verification remain outstanding.

## December 18 follow-up

The indexed December 12 HTML used a data URI. Google accepted a homepage crawl request before this update. Check sitemap processing separately from successful live fetch. Keep the preferred ReadySetCitizen name, spaced alias, social card and stable favicon paths. The 96 px icon uses a white dome and coral star on navy. On January 1 compare both brand queries and review impressions for citizenship practice tests, questions and answers, mock tests, naturalization, reading and writing. Check the indexed HTML date before attributing changes to the new icon.
