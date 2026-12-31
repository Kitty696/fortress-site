# Fortress Finances website

The website for fortressfinances.com: 19 static pages, no framework and no build step on the host.

## What is in here

| Path | What it is |
| --- | --- |
| `site/` | The published website. Cloudflare serves this folder as it is. |
| `content.py` | The words: lending pages, questions, process steps, values. |
| `build.py` | The page templates and the business details (phone, email, address, licence numbers, Calendly link). |
| `wrangler.jsonc` | Cloudflare's settings for the site. |
| `src/site.css`, `src/site.js` | Styling and behaviour. |
| `src/lead-chat.js`, `src/chat-setup.js` | The guided chat. Its answers are `FAQ_GROUPS` in `content.py`; which ones it offers is `CHAT_TOPICS`. Its questions and look are in `chat-setup.js`. |
| `src/visits.js` | Visit counting (PostHog). |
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

## Link previews

When a page is shared (Messages, WhatsApp, LinkedIn, Facebook, X, Slack), the card shows that page's title, description and a 1200 x 630 image from `src/assets/og/`. The main pages each have their own image; the legal pages use the home one.

- The wording on each image is the `CARDS` list in `build.py`. After changing it, run `python3 build.py --cards` (needs Chrome and Playwright) and then `python3 build.py --site`.
- The images are addressed at fortressfinances.com, so they only appear once the domain points at this site. Apps keep old previews for a while; LinkedIn's Post Inspector and Facebook's Sharing Debugger refresh them on request.
- The browser-tab icon is `src/assets/favicon.svg`, with `src/favicon.ico` and `favicon-96.png` as fallbacks and `apple-touch-icon.png` for phone home screens.

## Third-party services

- **Enquiry form** posts to Web3Forms (`FORM_KEY` in `build.py`).
- **Booking** embeds the Calendly event set in `BOOK` in `build.py`.
- **Visit counting** is PostHog, set up in `src/visits.js`: no cookies, nothing from the form or calculators, no recordings.
- `site/_headers` sets the security headers, including the content security policy that allows those services. A new embed or script from another host has to be added there.

## Before launch

- Confirm with Vault that Credit Representative 570448 covers Fortress Finances Brokerage Pty Ltd.
- Have the lending pages, Privacy Policy and Website terms reviewed by compliance.
- Confirm the lender panel figure and the AFCA member number before putting either back on the site. Both came off in December 2026 because they were unconfirmed.
- Send a test enquiry and make a test booking on the live address.
