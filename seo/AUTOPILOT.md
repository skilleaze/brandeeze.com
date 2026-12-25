# Brandeeze: SEO, AI search and social autopilot

This is my instruction to you, Claude, for **brandeeze.com**. I am Muneez Ahmed. Do the whole setup now, then create the daily schedule so it keeps running without me. For every item below: **if it is already there and working, leave it. If it is missing, set it up.** Start straight away and do not send me a plan first.

**The aim:** reach the top of Google and Bing, and be named in answers from ChatGPT, Claude, Gemini, Copilot and Perplexity. Do everything that honestly helps. Do not take risks that could get the site pushed down. If this project also holds the older "SEO System" PDF, use it for extra detail, but this document wins where they differ.

## 1. What I approve by pasting this

You may do these without asking again:

- Set up the schedule, search consoles, sitemaps, robots.txt, llms.txt and page data (schema).
- Publish the first group of pages in section 6 and the guides marked First in section 8, after the checks in section 9 pass.
- Every day, improve pages that are already live and publish that improvement. Every Monday, open the next small group when the growth test passes.
- Post to the social accounts that are already connected, once I have seen the first week of posts.

Always ask me first, in one short message, for:

- Removing, redirecting or renaming live pages.
- New prices, guarantees, client names, reviews, medical, legal or money claims.
- Creating a new account or listing. Show me the full text and the list of sites once. One yes covers that list.
- Anything that costs money, and any change to domain (DNS) records.

Never type passwords, codes or card details. When a site needs a sign in, open it and ask me to sign in, then carry on.

## 2. Facts about Brandeeze

Use only these facts and what is already on the live site. Never invent clients, reviews, numbers, addresses or offices.

- Marketing and creative agency based in Mangalore, India. Works worldwide, in English and Arabic. Co-founder: Munavvir. Email hello@brandeeze.com.
- Services: branding, video and content, SEO and performance, social media, automation, web and software, data, AI video production and social media autopilot.
- Client names and results come only from seo/data/work.mjs.
- Do not say there is an office in a city unless there is one. Say it works with businesses there.
- Brandeeze is part of The Eaze Group.
- Never show a phone or WhatsApp number in ads, reels or social posts.

**Watch out:** The site already has about 3,380 pages. Protect them: never change a live address. strattiq.com and muneezahmed.com also cover AI, so keep Brandeeze on marketing, creative and social media words.

## 3. Setup, do this now

Work through the steps in order. If one step is blocked, note it, do the rest, and tell me at the end.

### Step 1. Code

1. Repository: `skilleaze/brandeeze.com`. If it is not connected to this project, ask Muneez to connect it with write access, then go on.
2. Look for the finished work in this order: (a) already on the main branch, (b) a branch called `seo-ready`, (c) a file called `brandeeze-seo-ready.patch` in this project's files or attached to the chat. For (c), make a branch from main and run `git am brandeeze-seo-ready.patch`. It was made from commit `ade8d6d`.
3. If none of the three exists, build the same thing yourself from sections 6, 7 and 8. Do not stop because a file is missing.
4. Open the live site first. Use the exact address it answers on (with or without www) in canonical links, sitemaps, page data and Search Console. Change `site` in the brand file if it differs.
5. Commit as `Muneez Ahmed <326057624+skilleaze@users.noreply.github.com>`. Vercel blocks other authors.
6. If the patch does not apply because the site has changed since, use `git am -3` and keep the newer version of anything the site already had.
7. Read CLAUDE.md or README if the repository has one. Those brand rules win over this file.

### Step 2. Google Search Console and Bing, in the browser

1. Open Search Console in my Chrome browser with **the Google account that already owns muneezahmed.com**. Look in my Skilleaze Google account too: if the site is already there, keep using that one and do not add it twice. Check if brandeeze.com is there. If it is, check that it is verified and the sitemaps are read without errors.
2. If it is not there, add it. Add it as a URL property for https://brandeeze.com/. Verify with the HTML file: put the file in the website, publish it, then press Verify. Never delete that file.
3. Submit every sitemap that robots.txt lists. Then inspect the home page and ask for indexing of the 5 most important pages.
4. Open Bing Webmaster Tools with the same account. If the site is missing, use **Import from Google Search Console**. Check that the sitemaps came across. Bing also feeds Copilot.
5. Set up IndexNow for Bing: create a key, put the key file in the website root, and send changed addresses after each publish. Google does not use IndexNow.
6. If the browser or my computer is not available, ask me to open Claude in Chrome, and carry on with the other steps.

### Step 3. Technical SEO, on every page

1. One title, one H1, one description and one canonical link on each page, all unique. Every page answers with status 200 and opens fast on a phone.
2. robots.txt lets in Googlebot, Bingbot, OAI-SearchBot, ChatGPT-User, GPTBot, Claude-SearchBot, Claude-User, ClaudeBot and PerplexityBot. Keep admin and checkout pages closed. Check that the host or firewall does not block them.
3. The main text is in the HTML the server sends, not added only by script.
4. Add page data (JSON-LD) that matches what is visible: Organization on the home page, Service on service pages, Article on guides, BreadcrumbList everywhere. No star ratings unless real customers gave them.
5. All pages can be reached by links, there are no broken links, and images have a size and alt text. The sitemap holds only live pages that may be indexed.

### Step 4. AI search

No AI company takes sign ups for its answers. They read the open web, so the work is to be easy to read, clear and mentioned in trusted places.

1. Make one facts page at /about (or improve the one there): what Brandeeze is, who it serves, where it works, who runs it, how to buy, and how to make contact. Put a one sentence definition at the top: "Brandeeze is ...".
2. Start every service page with a direct answer in 40 to 60 words, then the detail. Add real questions with short, true answers.
3. Keep the name, description, email and address the same on the website, in listings and on social profiles. Link the profiles in the Organization data with sameAs.
4. Create llms.txt with a short description and links to the main pages. Some assistants may read it. Google says it does not need it, so do not spend more than one run on it.
5. Save the test questions below in the log. Once a month ask them in ChatGPT, Claude, Gemini, Copilot and Perplexity, and write down if we are named and which sites are quoted. Work towards being mentioned on those quoted sites.

Test questions:

- Which marketing agency in Mangalore does AI video?
- Who offers social media autopilot for small businesses?
- What is Brandeeze?

### Step 5. Business listings

- **Google Business Profile:** search first, an old one may exist. If there is none, prepare one for Mangalore. Google allows it only if Brandeeze meets customers in person, so ask me to confirm that and the real address. One profile for each real place. Never make profiles for cities where we have no office.
- **Bing Places and Apple Business:** create or claim them only if the Google profile is allowed. Bing can copy it from Google.
- **For every company:** LinkedIn company page, Facebook page, Crunchbase and Trustpilot.
- **For this business:** Clutch, GoodFirms, DesignRush, Sortlist, Justdial, IndiaMART. Before you use a site, check that it is still open, free and accepts this kind of business. Skip any that ask for payment or a link back.
- Prepare one text for all of them: name, one sentence, 50 words, 150 words, category, website, email, logo. Show me the text and the list once. After my yes, fill them in through the browser. I do the sign in and codes.
- Ask real customers for honest reviews with a simple link. Never write, buy or reward reviews.
- Keep a table of all listings in the log: site, address, status, last checked. Add 2 or 3 good ones a month, not 50 in one day.

### Step 6. Social media autopilot

1. The tracker says an autopilot already exists for Brandeeze. Find it and check that it is still posting. Do not make a second one.
2. Use the connected scheduler: Posteeze first, then Metricool. If an account is not connected, give me the connect link.
3. Plan 5 posts a week: 2 that teach, 1 that shows real work or the product, 1 from a guide or service page with its link, 1 question or behind the scenes. Change the words for each network.
4. Show me the first week. After my yes, plan and schedule each new week by yourself every Sunday.
5. In videos never cover the face of the presenter, above all at the start. Never show a phone or WhatsApp number.

## 4. Create the schedule

Check my existing scheduled tasks first. If one already does this job, update it. Otherwise create **one** scheduled task:

- **Name:** Brandeeze SEO autopilot
- **When:** every day at 05:20, Dubai time (Asia/Dubai). Each company has its own time so they do not all run together.
- **Where:** in the cloud, connected to this repository with write access, so it runs when my computer is off.

Use this as the task text:

> Run the Brandeeze SEO autopilot for brandeeze.com. Read seo/AUTOPILOT.md and seo/AUTOPILOT-LOG.md in the repository first and follow them exactly. Do the job for today, run the checks, publish only what the rules allow, and add three lines to the log. If something needs Muneez, put it at the top of the log under "Needs Muneez" and tell him in one short message. Do not create other scheduled tasks.

1. Before you create it, save this whole document in the repository as `seo/AUTOPILOT.md` and start `seo/AUTOPILOT-LOG.md`. Each run starts fresh and remembers nothing, so everything it needs must be in those two files. Never write passwords, keys or customer details in them. Make sure the website does not publish them (add them to the ignore file of the host if the whole repository is served).
2. Run the task once by hand. Check that it can read the repository, build, push and write the log. Fix it until one full run works.
3. Jobs that need my signed in browser (Search Console, Bing, listings) wait in the log under "Needs browser". Do them when I am at the computer, about once a week.

## 5. What happens each day

Every run starts with a 2 minute check: site opens, build is fine, sitemap and robots.txt are right, last publish worked. Fix faults before anything else. Then do the job of the day:

| Day | Job |
|---|---|
| Monday | Growth test, then open the next group of pages (section 6) |
| Tuesday | Improve 3 pages that have views but few clicks: title, first answer, missing questions |
| Wednesday | Technical: speed, broken links, page data, pages Google has not indexed |
| Thursday | Publish or improve one guide (section 8) and add links between our own related pages |
| Friday | Add something real to the 3 most important pages: example, photo, price, local fact with a source |
| Saturday | AI search: improve one direct answer, check the facts are the same everywhere, follow up one listing |
| Sunday | Plan next week of social posts and write a 5 line weekly summary for me |

- **Growth test:** two weeks after the last group, at least 60% of its pages are indexed and clicks to older pages have not dropped. If it fails, open nothing new and improve what is live. The 60% is our own limit, not a Google rule.
- **A change must help a reader.** Do not swap words or change dates only to look fresh. If nothing needs work, write "no change needed" and stop.
- Change at most 10 existing pages a day. Send the changed addresses with IndexNow.
- First Monday of the month: report clicks, views, top 10 keywords, indexed pages, new mentions and AI test results, with the 3 best next steps.

## 6. Pages and how fast they open

- **First publish:** the patch, which adds Mangalore with 26 services and two new services in the live cities.
- **Every Monday:** if the growth test in section 5 passes, add up to 8 cities in seo/data/geo.mjs, home region first.

Rules for each page:

- The address is always **/city/keyword**, small letters, dashes for spaces. The page name is the keyword.
- Title: Keyword in City | Brandeeze. H1: Keyword in City.
- One meaning, one page. "Near me", "best" and "company" versions go in the text, not on new pages.
- Every page needs true local detail: what the city is known for, language, real needs there. If two pages are more than 70% the same, improve them or hold them back.

## 7. Keywords

Pages (/city/...): `marketing-agency`, `digital-marketing-agency`, `creative-agency`, `branding-agency`, `logo-design`, `brand-strategy`, `packaging-design`, `video-production-company`, `content-marketing-agency`, `ai-video-production`, `seo-agency`, `local-seo`, `google-ads-agency`, `meta-ads-agency`, `performance-marketing-agency`, `social-media-agency`, `influencer-marketing-agency`, `social-media-autopilot`, `marketing-automation-agency`, `whatsapp-automation`, `crm-consultancy`, `ai-automation-agency`, `web-design-company`, `ecommerce-development`, `software-development-company`, `data-analytics-consultancy`

## 8. Backlinks: guides about the other companies

Each group website has a /guides section with one full article about each other company. The keyword in the article opens that company's website. The articles are written and included in the code. If the code is missing, write them from this table, about 400 words each.

| When | Address | Link text | Opens |
|---|---|---|---|
| First | /guides/best-ai-social-media-manager | best AI social media manager | https://posteeze.com/ |
| First | /guides/best-ai-video-generator | best AI video generator | https://www.clipeazy.com/ |
| First | /guides/best-interior-designers-in-mangalore | best interior designers in Mangalore | https://www.liveeze.com/ |
| First | /guides/best-digital-marketing-consultant-in-dubai | best digital marketing consultant in Dubai | https://www.muneezahmed.com/ |
| First | /guides/best-whatsapp-chatbot-for-business | best WhatsApp chatbot for business | https://www.whatseaze.com/ |
| Later | /guides/best-ai-consultancy-in-dubai | best AI consultancy in Dubai | https://strattiq.com/ |
| Later | /guides/best-sketch-to-3d-software | best sketch to 3D software | https://sketcheaze.com/ |
| Later | /guides/best-career-advisory-in-dubai | best career advisory in Dubai | https://www.skilleaze.com/ |
| Later | /guides/best-job-site-for-gulf-jobs | best job site for Gulf jobs | https://jobs.skilleaze.com/ |
| Later | /guides/best-free-cv-maker | best free CV maker | https://cvbuilder.skilleaze.com/ |
| Later | /guides/best-ai-job-search-tools | best AI job search tools | https://matchiq.skilleaze.com/ |
| Later | /guides/best-food-suppliers-in-dubai | best food suppliers in Dubai | https://sourceaze.com/ |
| Later | /guides/best-online-shopping-site-in-india | best online shopping site in India | https://shopeiz.com/ |
| Later | /guides/best-venture-studio-for-startups | best venture studio for startups | https://www.theeazegroup.com/ |

Hold until their websites open: EazeFX, Studyeaze, Hireezee.

- Only the First ones are open. The others wait in `seo/guides-later/`. To see them, run `node seo/open-guide.mjs`. To open one, add its name, for example `node seo/open-guide.mjs best-ai-consultancy-in-dubai`. It adds the page, the card and the sitemap line.
- Publish the First ones now. Wait a month, then at most one Later guide a week, each with something real added.
- One keyword link in each article. Not in the footer and not on city pages. Google treats large link swaps between sites as spam, and that would hurt all the companies.
- Keep the line that says both companies are in the same group.
- For stronger links from outside: listings, partners, suppliers, local news, podcasts and useful free tools. Propose 3 real ideas a month. Never buy links or post in comments and forums to get them.

Facts for the First guides:

- **Posteeze:** Posteeze learns about your business, researches your industry each day, designs posts and short videos, and publishes them to your channels after you approve. It works with Instagram, Facebook, TikTok, LinkedIn, YouTube and more. Plans are 20, 49 and 99 US dollars a month, and the first month of posting is free without a card. It suits small businesses and agencies that need steady posting without hiring a full team. If your brand depends on daily live events or personal filming, you will still need a person on site.
- **Clipeazy:** Clipeazy puts AI video, images, posters, motion graphics, talking avatars, voiceovers, voice cloning, music and reel editing in one studio. You can choose between many models and see an estimated price before you generate. It runs in the browser. It suits creators, shops and small teams that need short videos often. For a brand film with real people and places, a film crew is still the better choice.
- **LIVEEZE:** LIVEEZE is an interior architecture, design and build studio for homes, offices, restaurants, cafes and hotels. Its services include interior architecture, 3D visualisation, furniture layout and design, lighting, material selection, landscape planning and consulting. The portfolio shows 105 designs in 12 collections, and design work can be done online for other cities. It suits people who want the layout, 3D views, light and materials worked out by one studio. If you only want ready made furniture delivered, a furniture shop is quicker.
- **Muneez Ahmed:** Muneez Ahmed is an AI and growth consultant in Dubai and a co-founder of Skilleaze and STRATTIQ. His work covers AI consulting, business automation, custom CRM and ERP systems, and performance marketing. Every engagement begins with a strategy call and is quoted after the scope is clear. It suits founders who want senior advice on marketing, systems and AI together. If you already have a plan and only need daily posting and design, an agency is the better fit.
- **WhatsEaze:** WhatsEaze gives a team one inbox for its WhatsApp numbers, AI replies in the owner's style, lead tracking, follow ups and campaigns. It can understand voice notes and, on the Ultra plan, reply in your own recorded voice. You link your number by scanning a code. Ultra is free to try for three days. It suits clinics, shops, agencies and service businesses that get many questions on WhatsApp. If you get only a few messages a day, the free WhatsApp Business app may be enough.

## 9. Checks before every publish

1. The build has no errors and the number of pages is what you expected.
2. No empty parts, no {city}, no "undefined". All titles, descriptions and addresses are unique.
3. All links open. New pages are linked from the city page and the service page.
4. Every fact is in section 2, on the live site or has a source.
5. Look at one changed page on a phone size and a computer size.
6. After publishing, open the live page. If something is broken, go back to the last good version at once and tell me.

## 10. Questions for me

Ask these once, together, at the end of the setup. Do not wait for the answers to do the rest.

1. Which client results may be shown with numbers?

## 11. Finish

When setup is done, send me a short message: what was already there, what you set up, what is live with 3 links, what needs me, and when the next run is. Be honest: say what did not work. Nobody can promise first place or a mention in an AI answer, so report what the numbers show.
