# Search and sharing audit

Baseline reviewed at `b84bef1` on 2026-12-12. The production address is https://readysetcitizen.github.io/.

## Findings

- The static HTML already had a descriptive title and description, language, application name and two Open Graph fields. The primary heading contained only the SVG logo. The exam banks and practice session relied on JavaScript. Internal navigation used fragments within the same document.
- The HTML lacked a canonical URL, site-name structured data and a share image. The favicon was a data URI. The README pointed to the former personal site.
- The build copied the Google ownership file, audio, font and generated state data. It lacked a sitemap and robots file. Preserve the ownership file byte for byte. The owner reported Search Console verification and an initial indexing request. This audit did not access Search Console.

## Release rules

1. Keep a concise [title](https://developers.google.com/search/docs/appearance/title-link) consistent with the visible heading. Describe available activities in rendered HTML. Google can generate [snippets](https://developers.google.com/search/docs/appearance/snippet) from page text instead of the description. Do not advertise unfinished interview modes.
2. Use the root URL consistently in [canonical hints](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), Open Graph metadata and [WebSite markup](https://developers.google.com/search/docs/appearance/site-names). Serve a stable, square, [crawlable icon](https://developers.google.com/search/docs/appearance/favicon-in-search). The 1200 × 630 social.png card shows the logo, exam versions and a stack of illustrated flashcards.
3. Give real destinations [descriptive HTML links](https://developers.google.com/search/docs/crawling-indexing/links-crawlable). Include only canonical, independently useful pages in the [sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), with absolute HTTPS addresses. Omit fragments, verification files, JSON and media. Never assign a fresh modification date solely from the scheduled build.
4. Allow crawling of public assets and link the sitemap from [robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro). Robots rules cannot secure private information.
5. After deployment, check the public HTML, icon, social card, ownership file, sitemap and robots responses. In Search Console, submit https://readysetcitizen.github.io/sitemap.xml once and review URL Inspection for the rendered page and Google-selected canonical. Track impressions and clicks over time. A successful deployment alone cannot confirm indexing, search placement or social-platform cache refreshes.
