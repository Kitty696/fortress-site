# Fortress Finances website

The website for fortressfinances.com: 45 static pages, no framework and no build step on the host.

## What is in here

| Path | What it is |
| --- | --- |
| `site/` | The published website. Cloudflare serves this folder as it is. |
| `content.py` | The words: lending pages, questions, process steps, values. |
| `more.py` | The words for the specialist lending pages, location pages and guides, their search titles and headings (`HEADINGS`), the short answers on each guide (`IN_SHORT`), and the photo descriptions. |
| `build.py` | The page templates and the business details (phone, email, address, licence numbers, Calendly link). |
| `calcs.py` | The calculators: questions, results, assumptions, search titles (`CALC_TITLES`) and the notes under each result (`EXPLAIN`). |
| `wrangler.jsonc` | Cloudflare's settings for the site. |
| `src/site.css`, `src/site.js` | Styling and behaviour. |
| `src/assets/`, `src/fonts/` | Logos, brand elements and the three brand typefaces. |

## Cloudflare settings

The site runs on Cloudflare (Workers & Pages, project `fortress-site`), connected to this repository. `wrangler.jsonc` tells Cloudflare to publish the `site` folder and to show `site/404.html` for an address that does not exist. It also lists the two addresses the site answers on, `fortressfinances.com` and `www.fortressfinances.com`. No build command is needed.

Every push to `main` republishes the site, usually within a minute.

`site/_redirects` sends addresses from the previous website (for example `/services/refinancing` and `/team`) to the matching page here. The list is `REDIRECTS` in `build.py`.

## Changing something

1. Edit `content.py` (copy), the block of business details at the top of `build.py`, or the files in `src/`.
2. Run `python3 build.py --site` to rebuild `site/`.
3. Commit and push.

`python3 build.py` on its own writes a preview copy to `dist/`, with links ending in `.html` so it opens from a folder.

## Calculators

The site has ten calculators, each on its own page, listed on `/calculators`.

- `calcs.py` sets what each calculator asks, what it shows, and the assumptions printed under it.
- `src/calc.js` does the arithmetic. The figures that change over time are at the top of that file, each with its source: the transfer duty tables for each state, the income tax rates, and the 3 point lending buffer.
- **Review those figures each July.** New South Wales indexes its duty thresholds every 1 July, and tax rates and other states' duty rates change with budgets. After a change, update the figures, update `DUTY_CHECKED` in `calcs.py`, and run `python3 build.py --site`.
- The ACT is not calculated. It sets separate owner-occupier and investor rates and revises them each July, so the page points people to the ACT Revenue Office.
- The equity and repayment calculators are older and live in `build.py` and `src/site.js`.

## Specialist pages, locations and guides

These live in `more.py`. Several state government thresholds, scheme caps and dates, each with its official source linked at the foot of the page.

- **Review them each July and after each federal or state budget.** Update the figures, then `CHECKED` in `more.py` and `UPDATED` in `build.py` (the date given to search engines), and rebuild.
- The SMSF pages follow the borrowing rules that apply from 10 August 2026: new arrangements to buy real property are limited to business real property.
- Photographs are in `src/assets/photo/`, 640, 900 and 1200 pixels wide. They were generated for the brand and do not show real places or clients.

## Link previews

When a page is shared (Messages, WhatsApp, LinkedIn, Facebook, X, Slack), the card shows that page's title, description and a 1200 x 630 image from `src/assets/og/`. The main pages each have their own image; the legal pages use the home one.

- The wording on each image is the `CARDS` list in `build.py`. After changing it, run `python3 build.py --cards` (needs Chrome and Playwright) and then `python3 build.py --site`.
- The images are addressed at fortressfinances.com, so they only appear once the domain points at this site. Apps keep old previews for a while; LinkedIn's Post Inspector and Facebook's Sharing Debugger refresh them on request.
- The browser-tab icon is `src/assets/favicon.svg`, with `src/favicon.ico` and `favicon-96.png` as fallbacks and `apple-touch-icon.png` for phone home screens.

## Motion

The motion rules are at the end of `src/site.css` and in `src/site.js`: sections rise into place once, the lending phrase on the home page runs through once, and guides show reading progress. All of it is off for visitors whose device asks for less motion, and every page reads normally without scripts. Keep new effects to `transform` and `opacity`, and never hide anything on the first screen.

The CSS and script addresses carry a version (`?v=`) that changes when those files change, so browsers can keep them for a year.

## Third-party services

- **Enquiry form** posts to Web3Forms (`FORM_KEY` in `build.py`).
- **Booking** embeds the Calendly event set in `BOOK` in `build.py`.
- `site/_headers` sets the security headers, including the content security policy that allows those two services. A new embed or script from another host has to be added there.

## Before launch

- Confirm with Vault that Credit Representative 570448 covers Fortress Finances Brokerage Pty Ltd.
- Have the lending, location and guide pages, Privacy Policy and Website terms reviewed by compliance.
- The lender panel figure and AFCA member number are left out until they are confirmed.
- Send a test enquiry and make a test booking on the live address.
