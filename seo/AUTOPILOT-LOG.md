# Brandeeze SEO autopilot log

Read `seo/AUTOPILOT.md` first (the rules). This log is the memory between runs: newest entries at the top of "Runs". Never write passwords, keys or customer details here. This folder is not published (`seo/` is skipped in `seo/build.mjs`).

## Needs Muneez
- **Organization data (new 2027-01-02, yes/no):** the page data on every page leaves out two facts from AUTOPILOT.md section 2 that /about already shows: part of The Eaze Group, co-founder Munavvir. Adding `parentOrganization` and `founder` to `ORG` in build.mjs changes all ~3,685 pages, over the 10-pages-a-day rule, so it waits for a yes. (Home and other pages also use different slogans: "One team. Six disciplines. Brands that grow." vs "Brands people choose."; which one?)
- **Fact conflict (new 2026-12-29):** the home FAQ says a brand identity takes 3 to 6 weeks; the branding-agency pages' FAQ says 6 to 10 weeks. Which is right? Until answered, new text gives no timeline.
- **Business listings:** approve the list and text below (one yes covers the list). Google Business Profile needs: does Brandeeze meet customers in person in Mangalore, and the real street address.
- **Social profile links:** the public URLs of the Brandeeze Instagram, Facebook, YouTube and TikTok pages, to add as `sameAs` in the Organization data. (Posteeze shows the accounts but not their URLs.)
- **Question (section 10):** which client results may be shown with numbers? Until answered, use only what `seo/data/work.mjs` and the live site already show.

## Needs browser (do when Muneez is at the computer, about once a week)
- Search Console: domain property `sc-domain:brandeeze.com` in Google account tech.skilleaze@gmail.com (in Chrome it is `/u/2/`). Bing Webmaster Tools: `https://brandeeze.com/` in the Bing account already signed in, verified by the msvalidate.01 meta tag in index.html (never remove). Weekly: indexed count, pages with views but few clicks (feeds Tuesday's job).
- Monthly AI test (first Monday): ask the test questions in ChatGPT, Claude, Gemini, Copilot and Perplexity; write named yes/no and quoted sites below.

## Fixed facts for runs
- Live site: `https://brandeeze.com` (no www; www redirects 308 to it). Vercel project `prj_oNkzoysVNA7xyXcnftLnhOJW2edR`, team `team_z8orBvzUxqzHVtQC30gDy9zB`. Vercel builds `main` with `node seo/build.mjs` into `dist/`.
- Repo: `skilleaze/brandeeze.com`. The git remote may be called `origin` or `github`. Work on `main` (the daily social task uses `redesign-3d`; keep both at the same commit: push `main`, then fast-forward `redesign-3d`). Never force. Commit as `Muneez Ahmed <326057624+skilleaze@users.noreply.github.com>`.
- Build + checks: `node seo/build.mjs && node seo/check.mjs` (check must say Errors: 0). Expect page count to stay the same unless the job adds pages.
- IndexNow: key file `/251b5df557c101b3e2d72e1fa7f27319.txt` in the repo root (do not delete). Send changed URLs after each publish: `node seo/indexnow.mjs /path1 /path2` (wait ~90 s for the deploy first). Expect `IndexNow 200 OK`.
- Waiting guides: `node seo/open-guide.mjs` lists them; `node seo/open-guide.mjs <slug>` opens one. Rule: none before 2027-01-26, then at most one a week, each with something real added.
- City list: `seo/data/geo.mjs` (133 cities on 2026-12-26). Candidate towns: `seo/plan/World Towns.csv`. Keyword list: `seo/plan/Keywords.csv`. Address of every page: `seo/plan/City pages.csv`.
- The separate social media task ("Brandeeze daily content (research, reel, carousel)", 09:22 Dubai) posts one carousel and one reel a day through Posteeze. It is the Brandeeze social autopilot; do not create another. Sunday's job here only checks it is still posting (Posteeze `switchBusiness("BRANDEEZE")`, then `postsListTool` for the next 7 days) and notes gaps.

## Growth test
- First group (Mangalore 26 services + social-media-autopilot and ai-video-production in all live cities, 293 new URLs) published **2026-12-26**. Earliest next group: **Monday 2027-01-11**, only if ≥60% of that group is indexed (Search Console) and clicks to older pages did not drop. Without Search Console data the test cannot pass: open nothing new, improve live pages instead.

## AI search test questions (monthly)
1. Which marketing agency in Mangalore does AI video?
2. Who offers social media autopilot for small businesses?
3. What is Brandeeze?

| Month | ChatGPT | Claude | Gemini | Copilot | Perplexity | Sites quoted |
|---|---|---|---|---|---|---|
| 2027-01 | not yet asked | | | | | |

## Listings
Checked 2026-12-26 by web search: no Brandeeze listing found on Google Business Profile, LinkedIn, Crunchbase, Trustpilot, Clutch, GoodFirms, DesignRush, Sortlist, Justdial or IndiaMART. Facebook page, Instagram, YouTube and TikTok exist (connected in Posteeze).

| Site | Address | Status | Last checked |
|---|---|---|---|
| Facebook page | (URL needed) | exists | 2026-12-26 |
| Instagram | (URL needed) | exists | 2026-12-26 |
| YouTube | (URL needed) | exists | 2026-12-26 |
| TikTok | (URL needed) | exists, disconnected in Posteeze | 2026-12-26 |
| Google Business Profile | – | missing; needs in-person + real address confirmed | 2026-12-26 |
| LinkedIn company page | – | missing, waiting for approval | 2026-12-26 |
| Crunchbase | – | missing, waiting for approval (rechecked) | 2026-12-26 |
| Trustpilot | – | missing, waiting for approval | 2026-12-26 |
| Clutch | – | missing, waiting for approval | 2026-12-26 |
| GoodFirms | – | missing, waiting for approval | 2026-12-26 |
| DesignRush | – | missing, waiting for approval | 2026-12-26 |
| Sortlist | – | missing, waiting for approval | 2026-12-26 |
| Justdial | – | missing, waiting for approval | 2026-12-26 |
| IndiaMART | – | missing, waiting for approval | 2026-12-26 |
| Bing Places / Apple Business | – | only after Google profile is allowed | 2026-12-26 |

Before using any site: check it is still free and accepts agencies; skip any that asks for payment or a link back. Add 2 or 3 a month.

### Listing text (same everywhere)
- **Name:** Brandeeze
- **Category:** Marketing agency (also: advertising agency, branding agency, digital marketing agency)
- **Website:** https://brandeeze.com
- **Email:** hello@brandeeze.com
- **Logo:** https://brandeeze.com/assets/wordmark-on-dark.svg
- **Location:** Mangalore, Karnataka, India (works with clients worldwide)
- **One sentence:** Brandeeze is a marketing and creative agency based in Mangalore, India, that works with businesses worldwide.
- **50 words:** Brandeeze is a marketing and creative agency based in Mangalore, India. One team handles branding, video and content, SEO and performance marketing, social media, automation, web and software, data, AI video production and social media autopilot, in English and Arabic. Brandeeze is part of The Eaze Group. Contact: hello@brandeeze.com.
- **150 words:** Brandeeze is a marketing and creative agency based in Mangalore, India, working with businesses worldwide in English and Arabic. One team covers branding and logo design, video and content, SEO and performance marketing (Google Ads and Meta ads), social media, marketing automation (CRM, WhatsApp and AI agents), web design and software, e-commerce and data analytics. Two newer services are AI video production, for brands that need more video without more shoot days, and social media autopilot, where posts and short videos are planned, designed and published every week. Clients book a free consultation, then receive a clear scope and a fixed quote before work starts. Brandeeze is co-founded by Munavvir and is part of The Eaze Group. Case studies, free resources and guides are on brandeeze.com. Contact: hello@brandeeze.com.

## Weekly summaries (Sunday)
### Week to 2026-12-27
1. Setup finished: first group live (Mangalore + 2 new services, 293 new URLs), 5 First guides, /about, llms.txt, IndexNow; sitemap 3,678 URLs, checks 0 errors.
2. Search Console (domain property) and Bing Webmaster Tools both verified with sitemaps submitted on 26 Dec; no click or index data yet.
3. AI search: 40-60 word direct answers added to the social-media-autopilot and ai-video-production hubs; facts match on /about, llms.txt and home.
4. Social: posting every day since 23 Dec on Instagram, Facebook and YouTube with no errors; next 8 days queued. TikTok still disconnected.
5. Waiting on Muneez: yes/no on the sitewide Organization description, listing approval + in-person/address, social profile URLs, which client results can show numbers.

## Runs
- 2027-01-02 Sat (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, 1 Jan publish live). Job: AI search.
- Job: /mangalore/ai-video-production (test question 1) now opens its "In short" box with a 56-word direct answer: "Brandeeze is a marketing and creative agency based in Mangalore, India, that makes AI video..." (new optional `baseAnswer` in services.mjs, used only on pages for `BASE_CITY` = mangalore; only ai-video-production has one). Fact check of home, /about, llms.txt and a hub: base, email and description match; home page data `knowsAbout` now also lists Social media automation and AI video production (the visible home FAQ already names them). 2 pages; checked phone and desktop size; IndexNow sent both. Listing follow-up: web search still finds no Brandeeze page on Justdial, GoodFirms or Clutch (only "BrandingBeez").
- Next: Sunday social check + weekly summary. Other Mangalore service pages can get a `baseAnswer` on later Saturdays (social-media-autopilot next, for test question 2), at most a few a day. Eaze Group / founder page data waits for Muneez (Needs Muneez).
- 2027-01-01 Fri (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, 31 Dec publish live). Posteeze BRANDEEZE 27-31 Dec: 25 published, 1 Instagram "failed to create media" on 28 Dec (the other 28 Dec posts went out).
- Job (something real on the 3 main pages): /services/social-media-autopilot got an "In practice" example, Brandeeze's own Instagram, Facebook and YouTube run this way through Posteeze since 23 Dec (checked in Posteeze today), and its case-study heading now says "related case studies in social media ads" instead of "proof, not promises" (those cases are ads, not autopilot). /about lists the 6 case-study countries by name and 4 linked example case studies (QYRAH, Sassind Melbourne, Skilleaze, WhatsEaze). Home FAQ "What does Brandeeze do?" (text + FAQ data) now names AI video production and social media autopilot with links, same as /about. 3 pages; checked phone and desktop size; IndexNow sent the 3 URLs.
- Next: Saturday AI-search fact check. Warning for any run that edits the home page: `seo/home/assemble.py` is out of date (it would drop the Bing msvalidate tag and the Guides nav link from index.html), so edit index.html directly and do not run assemble.py until its sources are synced.
- 2026-12-31 Thu (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, last publish live). Later guides stay closed until 2027-01-26, so the job was improving live guides and linking our own related pages.
- Job (guides + internal links): each of the 5 First guides now has a short section pointing to the matching Brandeeze pages (WhatsApp guide -> whatsapp-automation, crm-consultancy, marketing-automation; AI social media guide -> social-media-autopilot, social-media-agency, content-marketing; AI video guide -> ai-video-production, video-production, social-media-autopilot; Dubai consultant guide -> /dubai and two Dubai service pages; Mangalore interiors guide -> /mangalore and two Mangalore service pages). The hubs /services/whatsapp-automation, /services/social-media-autopilot and /services/ai-video-production now link back to their guide (`HUB_GUIDES` in build.mjs). Header logo on the 5 guides and the 12 waiting guide files got width/height. Still one outside keyword link per guide. 8 live pages; checked phone and desktop size; IndexNow sent the 8 URLs.
- Next: Friday adds something real to the 3 most important pages (home, /about, /services/social-media-autopilot); /work images still need width/height (Wednesday). Brand identity timeline question still open (Needs Muneez).
- 2026-12-30 Wed (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, last publish feed1fc READY on Vercel). New /proposals page is noindex and not in the sitemap (correct). About 1 in 4 rapid requests from this cloud IP got a "Vercel Security Checkpoint" challenge (403); Vercel firewall is the default (no custom rules, no attack recorded), and verified crawlers are let through by default, so no change made.
- Job (technical): page data audit of all 3,685 built pages found the 6 /resources pages had no JSON-LD and /guides had no BreadcrumbList. Added WebPage/CollectionPage + BreadcrumbList (matching title and description) to /resources and its 5 resource pages, BreadcrumbList to /guides, and width/height on the /guides header logo (stops layout shift). 7 pages; checked phone and desktop size; IndexNow sent the 7 URLs. No broken internal links; no star ratings anywhere.
- Next Wednesday: header logo on the 5 guide articles (and the guide template in seo/guides-later) still has no width/height; /work images have no width/height (needs real image sizes). Pages Google has not indexed still need Search Console (Needs browser).
- 2026-12-29 (by hand, Muneez asked to "do everything that can be done yourself"): took that as the yes for the sitewide Organization description; it now says "a marketing and creative agency based in Mangalore, India, that works with businesses worldwide..." on all pages (build.mjs, index.html, seo/home/head.html). Added 40-60 word direct answers to the other 21 service hubs (all 26 now have one; facts only from each hub's own text). Removed the "six to ten weeks" claim from today's branding answer (conflicts with the home FAQ). Over the 10-pages rule on Muneez's instruction.
- Could not do: listings and social profile links. This cloud session has no browser, and listings need Muneez to sign in and create accounts; social URLs could not be found by web search (Posteeze channel list failed twice), so `sameAs` is still empty rather than guessed.
- Next: all hubs have direct answers, so Saturday AI-search runs move to fact checks and listing follow-ups; Tuesday runs need Search Console data (Needs browser).
- 2026-12-29 Tue (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, last publish live). No Search Console data in this cloud run, so picked hubs with no direct answer.
- Job: added a 57-59 word direct answer (`answer` in services.mjs, hub only) to /services/marketing-agency, /services/digital-marketing-agency and /services/branding-agency; facts only from the live site (Mangalore base, English and Arabic, free consultation then fixed quote, 6-10 week identity projects). Checked on phone and desktop size; IndexNow sent the 3 URLs.
- Next: Wednesday technical run (speed, broken links, page data). 21 hubs still lack a direct answer (creative-agency, seo-agency, social-media-agency next); add on Tuesdays/Saturdays.
- 2026-12-28 Mon (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, IndexNow key live). Growth test: not due (first group 26 Dec, earliest 2027-01-11), so no new pages opened; improved live pages instead.
- Job: fixed placeholder wording on 5 service hubs (leftover "your market" fill-ins): /services/creative-agency and /services/influencer-marketing-agency ("your market audiences" -> "your audiences"), /services/branding-agency, /services/brand-strategy, /services/local-seo. Change is in `plain()` in seo/build.mjs, hubs only; no city page changed. Checked on phone and desktop size; IndexNow sent the 5 URLs.
- Next: Tuesday improves 3 pages with views but few clicks (no Search Console data in this cloud run, so pick hubs without a 40-60 word direct answer, e.g. marketing-agency, branding-agency). /services/meta-ads-agency still reads "for your market and beyond" (acceptable, left).
- 2026-12-27 Sun (scheduled, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, IndexNow key and Bing meta tag live). Job: social check + weekly summary (above). No site pages changed, nothing pushed to IndexNow.
- Posteeze BRANDEEZE: 23-26 Dec all published (2 Instagram, 2 Facebook, 1 YouTube a day), 0 errors; 27 Dec-3 Jan fully queued (40 posts), no phone/WhatsApp numbers and no prices in them. Errors only on 21-22 Dec (TikTok not approved / needs re-auth; 1 Instagram media retry). A 21 Dec post said "website for ₹4,900", a price not on the live site; noted only.
- Next: Monday 28 Dec growth test cannot pass yet (earliest group 2027-01-11), so improve live pages instead; Tuesday fixes the "your market audiences" hub leads on creative-agency and influencer-marketing-agency.
- 2026-12-26 13:50 Dubai (by hand): Search Console: brandeeze.com was already a verified domain property under tech.skilleaze; submitted sitemap-guides.xml (6 found) and resubmitted sitemap.xml (now reads 3,678); requested indexing for /about, /mangalore, /services/social-media-autopilot, /services/ai-video-production. Bing: added https://brandeeze.com/, verified with meta tag, submitted both sitemaps (processing).
- 2026-12-26 Sat (scheduled run, 05:20 Dubai): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors, last publish live). Job: AI search. Added a 55-word direct answer to /services/ai-video-production (targets test question 1); checked on phone and desktop size. Fact sync: /about, llms.txt and home all say "based in Mangalore, India" and hello@brandeeze.com; Organization schema still held (see Needs Muneez).
- Listing follow-up: web search finds no Brandeeze page on Crunchbase or Trustpilot (only similar names: Brandefy, Brandegy, Brandeed); both still missing, waiting for approval.
- Next: Sunday checks the social task in Posteeze and writes the 5-line weekly summary. Next Saturday: direct answer on one more hub (marketing-agency or branding-agency). "your market audiences" lead fix still waits for a Tuesday/Wednesday run.
- 2026-12-26 Sat (first test run of the scheduled task, started by hand after setup, 01:30 Dubai; clone, build, check, push and log all worked): health check OK (site, robots, sitemap 3,678 live = built, build + checks 0 errors). Job: AI search. Added a 56-word direct answer to /services/social-media-autopilot (new optional `answer` field in services.mjs, shown under the hub lead; targets test question 2). Fact sync: home FAQ "What does Brandeeze do?" and llms.txt/llms-full.txt now open with "marketing and creative agency based in Mangalore, India, that works with businesses worldwide", same as /about. Held: Organization schema description (sitewide, asked under Needs Muneez).
- Listing follow-up: web search still finds no Brandeeze LinkedIn company page; results show a different firm, "BrandingBeez", on Clutch/GoodFirms/Sortlist/DesignRush, so listings must use the exact name and brandeeze.com to avoid mix-ups. Listings still wait for approval.
- Next: other 25 service hubs have 8-17 word leads and no 40-60 word direct answer; add one or two per Saturday (ai-video-production next, for test question 1). Hub leads on creative-agency and influencer-marketing-agency read "your market audiences" (placeholder fill); fix on a Tuesday/Wednesday run.
- 2026-12-26 (setup, by hand): applied `brandeeze-seo-ready.patch` (Mangalore + 2 new services, titles/H1 = keyword, 5 First guides, robots sitemap line); added `seo/check.mjs`, /about facts page, FAQs on service hubs, resources in sitemap, distinct city-hub H1, IndexNow key + script, llms.txt links, footer About/Resources links. 3,678 sitemap URLs, checks 0 errors; no live address removed (293 added). IndexNow sent 330 new/changed URLs (200 OK). Search Console blocked: wrong Google account signed in.
