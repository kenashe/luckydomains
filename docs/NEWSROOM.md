# Newsroom maintenance

`news/entries.json` is the source for newsroom listings, the Selected Publications names used on the newsroom and homepage, and the Forbes profile links used within the newsroom. There is no runtime fetch, build dependency, or automatic publishing. The checked-in HTML is served directly by GitHub Pages.

1. Verify the original publisher URL, displayed headline, publication date, role, and facts. Use `coverage` for interviews, coverage, judging and commentary; use `thoughtLeadership` for external bylines and panel contributions; use `releases` for official Lucky Domains announcements. Never add a syndicated copy as a separate item.
2. Edit `news/entries.json`. Each group sorts by publication day, newest first; file order breaks same-day ties. Set `credit` to `author` only for a verified byline or `contributor` for a credited panel contribution. Set `subjects` only when the piece is genuinely about the founder or company. Use `featured` sparingly.
3. For a new company press release, add `news/<slug>/index.html` with the usual shared head, header and footer markers. Use the existing Forbes release as a template. Preserve the original wording, date and quotations. Link to the original wire copy and use only authorized images. Use the trailing-slash URL consistently in the entry, page metadata, JSON-LD and sitemap. A new post does not need a legacy redirect stub. Add the page to `scripts/verify_live.py` for post-release checks.
4. Run `python3 scripts/newsroom.py`, then `python3 tests/test_site.py --launch`. Commit the JSON and regenerated HTML together. CI fails if generated HTML is stale, listings are out of order, downloads are missing, or a release is missing from either the index or sitemap.
5. Review from a feature branch and a draft PR. Do not merge until the owner approves. After an approved merge, verify the new page, `/news/`, the homepage, old release and sitemap on production. If rollback is required, revert the merge commit after approval; do not rewrite history.

## Entity and asset notes

The directory reuses `https://luckydomains.io/#organization` and `https://kenashe.ai/#ken-ashe`. It adds references and selective `subjectOf` links, not competing records. External publishers are distinct from Lucky Domains. Leave original quotes, historical positioning and external bylines unchanged.

`assets/media/lucky-domains-primary.jpg` and `assets/media/ken-ashe-headshot.jpeg` are unchanged copies of the approved source assets in `assets/source/`, made available at paths included in the staging export. The dark-background icon and transparent wordmark link to the existing site files. `assets/media/forbes-business-council-release.png` is the original large image from the Lucky Domains-issued [EIN Presswire release](https://www.einpresswire.com/article/959889795/lucky-domains-founder-ken-ashe-publishes-first-forbes-business-council-article-on-digital-identity), not a newly generated image. No publisher marks are used.
